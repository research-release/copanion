"""WeChat webhook signature verification and message encryption.

WeChat Official Account uses:
    - **Signature verification**: SHA-1 of sorted(token, timestamp, nonce, encrypt)
    - **Message encryption**: AES-256-CBC with PKCS#7 padding

This module provides a standalone implementation so we don't rely on
``wechatpy`` being installed solely for crypto.  If ``wechatpy`` *is*
installed, the channel adapter can use its higher-level helpers instead.
"""

from __future__ import annotations

import base64
import hashlib
import struct
import time
from typing import Tuple

from loguru import logger


def verify_signature(token: str, timestamp: str, nonce: str, signature: str, encrypt: str = "") -> bool:
    """Verify the WeChat callback signature.

    WeChat sends ``msg_signature = SHA1(sort(token, timestamp, nonce, encrypt))``.
    For the initial URL verification (GET), ``encrypt`` is empty.
    """
    parts = sorted([token, timestamp, nonce, encrypt])
    computed = hashlib.sha1("".join(parts).encode()).hexdigest()
    return computed == signature


def decrypt_message(encoding_aes_key: str, encrypted_xml: str) -> Tuple[str, str]:
    """Decrypt an AES-encrypted message body.

    Args:
        encoding_aes_key: The 43-char base64-encoded AES key from WeChat config.
        encrypted_xml: The base64-encoded encrypted content from ``<Encrypt>`` tag.

    Returns:
        A tuple of ``(xml_content, app_id)`` where ``xml_content`` is the
        decrypted plain-text XML and ``app_id`` is the originating app ID
        embedded in the payload.

    Raises:
        ValueError: If decryption or validation fails.
    """
    try:
        from Crypto.Cipher import AES
    except ImportError:
        raise RuntimeError(
            "pycryptodome is not installed.  Install with:  pip install pycryptodome"
        )

    # AES key is base64(43 chars) + "=" → 32 bytes
    aes_key = base64.b64decode(encoding_aes_key + "=")
    iv = aes_key[:16]

    cipher = AES.new(aes_key, AES.MODE_CBC, iv)
    decrypted = cipher.decrypt(base64.b64decode(encrypted_xml))

    # Remove PKCS#7 padding
    pad_len = decrypted[-1]
    if isinstance(pad_len, int):
        content = decrypted[:-pad_len]
    else:
        content = decrypted[:-ord(pad_len)]

    # Payload layout: 16 random bytes + 4-byte msg_length (big-endian) + msg + app_id
    msg_length = struct.unpack(">I", content[16:20])[0]
    xml_content = content[20:20 + msg_length].decode("utf-8")
    app_id = content[20 + msg_length:].decode("utf-8")

    return xml_content, app_id


def encrypt_message(
    encoding_aes_key: str,
    app_id: str,
    plain_text: str,
) -> str:
    """Encrypt a reply message body (used for encrypted-mode replies).

    Args:
        encoding_aes_key: The 43-char base64-encoded AES key.
        app_id: App ID (Official Account).
        plain_text: The plain-text XML reply to encrypt.

    Returns:
        Base64-encoded encrypted content.
    """
    try:
        from Crypto.Cipher import AES
    except ImportError:
        raise RuntimeError("pycryptodome is not installed")

    import os

    aes_key = base64.b64decode(encoding_aes_key + "=")
    iv = aes_key[:16]

    text_bytes = plain_text.encode("utf-8")
    app_id_bytes = app_id.encode("utf-8")
    random_bytes = os.urandom(16)
    msg_length = struct.pack(">I", len(text_bytes))

    payload = random_bytes + msg_length + text_bytes + app_id_bytes

    # PKCS#7 padding to 32-byte boundary
    block_size = 32
    pad_len = block_size - (len(payload) % block_size)
    payload += bytes([pad_len] * pad_len)

    cipher = AES.new(aes_key, AES.MODE_CBC, iv)
    encrypted = cipher.encrypt(payload)

    return base64.b64encode(encrypted).decode("utf-8")


def generate_reply_signature(token: str, timestamp: str, nonce: str, encrypt: str) -> str:
    """Generate the ``msg_signature`` for an encrypted reply."""
    parts = sorted([token, timestamp, nonce, encrypt])
    return hashlib.sha1("".join(parts).encode()).hexdigest()
