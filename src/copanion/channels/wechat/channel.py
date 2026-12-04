"""WeChat Official Account (公众号) messaging channel adapter.

Connection model: HTTP webhook — WeChat pushes events to our embedded aiohttp
server.  Unlike Feishu, WeChat does *not* support WebSocket long-connections.

The implementation uses the ``wechatpy`` SDK for message parsing and API calls
when available, falling back to our own :mod:`crypto` module for signature
verification / decryption when ``wechatpy`` is not installed.

NOTE: Only Official Account mode is supported.  WeCom (企业微信) support was
removed to keep the codebase focused.
"""

from __future__ import annotations

import asyncio
import json
import xml.etree.ElementTree as ET
from typing import Any, Awaitable, Callable, Dict, Optional

from loguru import logger

from copanion.channels.base import BaseChannel
from copanion.channels.types import ChannelType, InboundMessage, OutboundMessage
from copanion.channels.wechat.crypto import decrypt_message, verify_signature
from copanion.channels.wechat.message_parser import normalize_wechat_xml


class WeChatChannel(BaseChannel):
    """WeChat Official Account messaging channel."""

    channel_type = ChannelType.WECHAT
    name = "WeChat"

    def __init__(self, config: Any) -> None:
        self._config = config
        self._callback: Optional[Callable[[InboundMessage], Awaitable[None]]] = None
        self._running = False
        self._site: Any = None  # aiohttp.web.TCPSite
        self._runner: Any = None  # aiohttp.web.AppRunner
        self._client: Any = None  # wechatpy WeChatClient

    # ── BaseChannel interface ──────────────────────────────────────────

    def on_message(self, callback: Callable[[InboundMessage], Awaitable[None]]) -> None:
        self._callback = callback

    async def start(self) -> None:
        if self._running:
            return

        try:
            import aiohttp.web
        except ImportError:
            raise RuntimeError(
                "aiohttp is not installed.  Install with:  pip install aiohttp"
            )

        # Initialize platform-specific API client
        self._init_api_client()

        # Build aiohttp application
        app = aiohttp.web.Application()
        path = self._config.wechat_webhook_path or "/wechat/callback"
        app.router.add_get(path, self._handle_verification)
        app.router.add_post(path, self._handle_webhook)

        self._runner = aiohttp.web.AppRunner(app)
        await self._runner.setup()

        host = self._config.wechat_webhook_host or "127.0.0.1"
        port = self._config.wechat_webhook_port or 3001

        self._site = aiohttp.web.TCPSite(self._runner, host, port)
        await self._site.start()

        self._running = True
        logger.info(
            f"WeChat channel started (webhook={host}:{port}{path})"
        )

    async def stop(self) -> None:
        if not self._running:
            return
        self._running = False
        if self._site:
            await self._site.stop()
        if self._runner:
            await self._runner.cleanup()
        logger.info("WeChat channel stopped")

    async def send(self, message: OutboundMessage) -> bool:
        try:
            return await self._send_official(message)
        except Exception as e:
            logger.error(f"WeChat send error: {e}")
            return False

    async def health_check(self) -> Dict[str, Any]:
        return {
            "status": "running" if self._running else "stopped",
            "channel": "wechat",
        }

    # ── Webhook handlers ───────────────────────────────────────────────

    async def _handle_verification(self, request: Any) -> Any:
        """Handle WeChat URL verification (GET request with ``echostr``).

        WeChat sends ``msg_signature``, ``timestamp``, ``nonce``, ``echostr``
        as query params.  We verify the signature and return the decrypted
        echostr to prove we own the endpoint.
        """
        import aiohttp.web

        params = request.query
        msg_signature = params.get("msg_signature", "")
        timestamp = params.get("timestamp", "")
        nonce = params.get("nonce", "")
        echostr = params.get("echostr", "")

        token = self._config.wechat_token
        encoding_aes_key = self._config.wechat_encoding_aes_key

        if not verify_signature(token, timestamp, nonce, msg_signature, echostr):
            logger.warning("WeChat URL verification failed — bad signature")
            return aiohttp.web.Response(text="Invalid signature", status=403)

        # Decrypt echostr to get the plain text challenge
        if encoding_aes_key and echostr:
            try:
                plain_echostr, _ = decrypt_message(encoding_aes_key, echostr)
                return aiohttp.web.Response(text=plain_echostr)
            except Exception as e:
                logger.error(f"WeChat echostr decryption failed: {e}")
                return aiohttp.web.Response(text="Decryption failed", status=500)

        # Non-encrypted mode — just echo back
        return aiohttp.web.Response(text=echostr)

    async def _handle_webhook(self, request: Any) -> Any:
        """Handle inbound messages (POST).

        Must respond within 5 seconds — WeChat will retry otherwise.
        We return ``"success"`` immediately and process asynchronously.
        """
        import aiohttp.web

        body = await request.text()
        params = request.query
        msg_signature = params.get("msg_signature", "")
        timestamp = params.get("timestamp", "")
        nonce = params.get("nonce", "")
        token = self._config.wechat_token
        encoding_aes_key = self._config.wechat_encoding_aes_key

        # Decrypt if encrypted
        xml_text = body
        if encoding_aes_key:
            try:
                encrypt_element = _extract_encrypt(body)
                if encrypt_element:
                    if not verify_signature(token, timestamp, nonce, msg_signature, encrypt_element):
                        logger.warning("WeChat webhook signature mismatch")
                        return aiohttp.web.Response(text="Invalid signature", status=403)
                    xml_text, _ = decrypt_message(encoding_aes_key, encrypt_element)
            except Exception as e:
                logger.error(f"WeChat message decryption failed: {e}")
                return aiohttp.web.Response(text="success")

        # Parse and dispatch
        msg = normalize_wechat_xml(xml_text)
        if msg and self._callback:
            # Fire-and-forget so we respond within 5 seconds
            asyncio.create_task(self._safe_callback(msg))

        return aiohttp.web.Response(text="success")

    async def _safe_callback(self, msg: InboundMessage) -> None:
        """Invoke the callback with error handling."""
        try:
            if self._callback:
                await self._callback(msg)
        except Exception as e:
            logger.exception(f"WeChat callback error: {e}")

    # ── API client init ────────────────────────────────────────────────

    def _init_api_client(self) -> None:
        """Initialize the wechatpy client for sending messages."""
        try:
            from wechatpy import WeChatClient

            self._client = WeChatClient(
                appid=self._config.wechat_app_id,
                secret=self._config.wechat_app_secret,
            )
            logger.info("WeChat API client initialized")
        except ImportError:
            logger.warning(
                "wechatpy is not installed — send functionality disabled.  "
                "Install with:  pip install wechatpy"
            )
            self._client = None

    # ── Send helpers ───────────────────────────────────────────────────

    async def _send_official(self, message: OutboundMessage) -> bool:
        """Send a message via Official Account Customer Service API.

        NOTE: Only works within 48 hours of the user's last message.
        """
        if self._client is None:
            logger.error("WeChat client not initialized")
            return False

        loop = asyncio.get_event_loop()

        if message.text:
            await loop.run_in_executor(
                None,
                lambda: self._client.message.send_text(
                    user_id=message.chat_id,
                    content=message.text,
                ),
            )
            return True

        if message.image_path:
            media_id = await self._upload_media(message.image_path, "image")
            if media_id:
                await loop.run_in_executor(
                    None,
                    lambda: self._client.message.send_image(
                        user_id=message.chat_id,
                        media_id=media_id,
                    ),
                )
                return True
            return False

        return False

    async def _upload_media(self, path: str, media_type: str) -> Optional[str]:
        """Upload a media file and return the ``media_id``."""
        if self._client is None:
            return None
        try:
            loop = asyncio.get_event_loop()
            with open(path, "rb") as f:
                result = await loop.run_in_executor(
                    None,
                    lambda: self._client.media.upload(media_type, f),
                )
            return result.get("media_id")
        except Exception as e:
            logger.error(f"WeChat media upload failed: {e}")
            return None


# ── Utilities ──────────────────────────────────────────────────────────


def _extract_encrypt(xml_body: str) -> Optional[str]:
    """Extract the ``<Encrypt>`` content from the outer XML envelope."""
    try:
        root = ET.fromstring(xml_body)
        encrypt_el = root.find("Encrypt")
        return encrypt_el.text if encrypt_el is not None else None
    except ET.ParseError:
        return None
