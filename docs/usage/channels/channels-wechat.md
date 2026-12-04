# WeChat Official Account Setup

Copanion's WeChat adapter receives Official Account messages through an HTTP
webhook and sends replies through the WeChat API.

## Requirements

- A WeChat Official Account with developer access.
- A public HTTPS endpoint that can forward to the configured Copanion webhook.
- `wechatpy` for outbound API calls. Signature verification and message parsing
  have local fallbacks, but sending requires the SDK client.

## Configuration

Set the corresponding values in `.env` using `.env.example` as the canonical
key reference:

```env
WECHAT_ENABLED=true
WECHAT_APP_ID=wx...
WECHAT_APP_SECRET=...
WECHAT_TOKEN=...
WECHAT_ENCODING_AES_KEY=...
WECHAT_WEBHOOK_HOST=127.0.0.1
WECHAT_WEBHOOK_PORT=3001
WECHAT_WEBHOOK_PATH=/wechat/callback
```

Configure access policy and allowlists for the deployment rather than leaving a
private assistant open to arbitrary senders.

## Register the Callback

In the WeChat Official Account developer console, set the callback URL to the
public HTTPS route that forwards to:

```text
http://<copanion-host>:3001/wechat/callback
```

Use the same token and encoding AES key in WeChat and Copanion. WeChat first
sends a verification request; successful signature/decryption handling confirms
the route.

## Launch

Channels start with the API process when enabled:

```bash
python -m copanion.main --api
```

Expected logs include channel registration and the bound webhook address.

## Behavior

- Incoming XML messages are normalized into the shared channel event model.
- Session isolation and access policy are handled by `ChannelManager`.
- Long responses are chunked to the configured WeChat text limit.
- Files are uploaded through the channel adapter when supported; backend
  `/download` URLs are not assumed to be publicly reachable by WeChat users.

## Troubleshooting

- Verification failure: check token, timestamp/nonce forwarding, and AES key.
- Receive works but send fails: install `wechatpy` and verify app credentials.
- No callback: verify public HTTPS forwarding, host/port, and firewall rules.
- Duplicate messages: ensure the endpoint responds within WeChat's retry window.

See [Channels Overview](channels.md) and
[Development Conventions](../../design/conventions.md).
