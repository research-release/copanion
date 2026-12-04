"""WeChat Official Account XML message → InboundMessage normalizer.

WeChat Official Account sends events to the webhook as XML.  This module
parses the raw XML using the stdlib ``xml.etree.ElementTree`` parser and
converts it into the channel-agnostic :class:`InboundMessage`.
"""

from __future__ import annotations

import uuid
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Optional

from loguru import logger

from copanion.channels.types import (
    ChannelType,
    ChatType,
    InboundMessage,
    MessageType,
    Sender,
)


def normalize_wechat_xml(xml_text: str) -> Optional[InboundMessage]:
    """Parse a WeChat Official Account XML message into an :class:`InboundMessage`.

    Args:
        xml_text: The decrypted (or plain) XML body from the callback.

    Returns:
        An :class:`InboundMessage`, or ``None`` if the event should be ignored
        (e.g. unsupported message type, system event).
    """
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as e:
        logger.warning(f"WeChat XML parse error: {e}")
        return None

    msg_type = _text(root, "MsgType")
    if not msg_type:
        logger.debug("WeChat event with no MsgType — ignoring")
        return None

    # Ignore non-message events (e.g. subscribe, click, location_select)
    if msg_type == "event":
        event_type = _text(root, "Event")
        logger.debug(f"WeChat event type '{event_type}' — ignoring")
        return None

    # Common fields
    from_user = _text(root, "FromUserName") or ""
    to_user = _text(root, "ToUserName") or ""
    msg_id = _text(root, "MsgId") or str(uuid.uuid4())
    create_time = _text(root, "CreateTime")

    timestamp = datetime.now()
    if create_time:
        try:
            timestamp = datetime.fromtimestamp(int(create_time))
        except (ValueError, OSError):
            pass

    # Determine chat type
    # Official Account: always 1:1 (group not supported).
    chat_type = ChatType.DIRECT
    chat_id = from_user  # sender is the chat

    sender = Sender(
        id=from_user,
        name="",  # Resolved later via API
        channel=ChannelType.WECHAT,
    )

    # Parse by message type
    if msg_type == "text":
        text = _text(root, "Content") or ""
        return InboundMessage(
            id=msg_id,
            channel=ChannelType.WECHAT,
            chat_type=chat_type,
            chat_id=chat_id,
            sender=sender,
            message_type=MessageType.TEXT,
            text=text.strip(),
            mentions_bot=False,
            timestamp=timestamp,
            raw=_to_dict(root),
        )

    if msg_type == "image":
        pic_url = _text(root, "PicUrl") or ""
        media_id = _text(root, "MediaId") or ""
        return InboundMessage(
            id=msg_id,
            channel=ChannelType.WECHAT,
            chat_type=chat_type,
            chat_id=chat_id,
            sender=sender,
            message_type=MessageType.IMAGE,
            image_url=pic_url,
            mentions_bot=False,
            timestamp=timestamp,
            raw=_to_dict(root),
        )

    if msg_type in ("file", "video", "voice"):
        media_id = _text(root, "MediaId") or ""
        return InboundMessage(
            id=msg_id,
            channel=ChannelType.WECHAT,
            chat_type=chat_type,
            chat_id=chat_id,
            sender=sender,
            message_type=MessageType.FILE,
            mentions_bot=False,
            timestamp=timestamp,
            raw=_to_dict(root),
        )

    logger.debug(f"Unsupported WeChat message type '{msg_type}' — ignoring")
    return None


# ── Helpers ────────────────────────────────────────────────────────────


def _text(element: ET.Element, tag: str) -> Optional[str]:
    """Get text content of a child element, or ``None``."""
    child = element.find(tag)
    return child.text if child is not None else None


def _to_dict(element: ET.Element) -> dict:
    """Convert an XML element to a flat dict (single-level children only)."""
    result = {}
    for child in element:
        result[child.tag] = child.text or ""
    return result
