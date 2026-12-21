<p><img src="docs/assets/wxbridge-avatar.png" width="72" height="72" alt="WXBridge · WeChat / Weixin HTTP API"></p>

# WXBridge · WeChat Native Hook

[简体中文](README.md) | **English**

Native WeChat / Weixin HTTP API and message Webhooks for Windows.

[![Platform: Windows x64](https://img.shields.io/badge/Platform-Windows_x64-0078D4)](docs/INSTALLER.md)
[![WeChat: 4.2.1.11](https://img.shields.io/badge/WeChat-4.2.1.11-07C160)](docs/INSTALLER.md)
[![API: HTTP + Webhook](https://img.shields.io/badge/API-HTTP_%2B_Webhook-2563EB)](docs/API.md)
[![Trial: 7 days](https://img.shields.io/badge/Trial-7_days-59636E)](https://wx.increns.cn)

**WXBridge is a native Windows WeChat / Weixin HTTP API and message Webhook bridge.** Connect chatbots, customer service tools and existing applications to a logged-in WeChat desktop account. The native `mmmojo_64.dll` exposes messaging, contacts, groups, Channels, Official Accounts and Moments through a single HTTP service.

**Supported client: WeChat / Weixin 4.2.1.11 x64 on Windows.** The DLL runs without Frida, Python or Node.js. Applications can call the API from Python, JavaScript / TypeScript, Go, Java, C# or any language with an HTTP client. The optional Python callback example runs separately from the DLL.

[Website & 7-day trial](https://wx.increns.cn) · [API reference](docs/API.md) · [Installation](docs/USAGE.md) · [Postman collection](docs/postman_collection.json) · [Telegram](https://t.me/WechatNativeHook)

[Quick start](#en-quick-start) · [Multiple accounts](#en-multi-instance) · [Group bot](#en-bots) · [Capabilities](#en-capabilities) · [API routes](#en-api-routes) · [Webhooks](#en-webhooks) · [Limitations](#en-limitations) · [FAQ](#en-faq)

Detailed linked API documents are currently in Chinese; this English section covers setup, routes, operating limits and support.

<a id="en-multi-instance"></a>

## Running two WeChat accounts on one machine (separate folders, separate `wx.ini`, separate ports)

Each account needs **its own installation folder, its own `wx.ini`, its own port and its own token**. Never point two accounts at one installation folder. Full walkthrough: [installation guide](docs/USAGE.md).

```text
D:\wechat\                    first copy: Weixin.exe + 4.2.1.11\wx.ini (port=30001)
D:\wechat2\                   second copy: Weixin.exe + 4.2.1.11\wx.ini (port=30010)
```

```powershell
# Exit WeChat first, then copy the whole folder - not just Weixin.exe
Copy-Item 'D:\wechat' 'D:\wechat2' -Recurse -Force
New-NetFirewallRule -DisplayName 'WXBridge 30010' -Direction Inbound -Action Allow -Protocol TCP -LocalPort 30010 -Profile Private
Start-Process 'D:\wechat\Weixin.exe'
Start-Process 'D:\wechat2\Weixin.exe'
```

| Requirement | Detail |
|---|---|
| Ports must differ | One `30001`, the other `30010`; the second instance cannot bind a port already in use |
| `wx.ini` location | The `4.2.1.11` version subfolder next to the proxy DLL, not beside `Weixin.exe` |
| Separate tokens | Different token per folder, so auth and logs stay independent |
| One DLL per account | Each folder carries the DLL built for its own wxid; mixing them fails the licence check |
| Own original SDK backup | Back up each folder original `mmmojo_64.dll` as `mmmojo_64.original.dll` |
| Verify | Each port `/account` returns its own wxid; a cross token request returns `401` |

Copying the installation folder is **not** full isolation: both instances still share some global configuration, plugins and the update cache of the same Windows user.

<a id="en-bots"></a>

## Group-chat bot: send a wxid, get the 7-day DLL

One bot serves both QQ and Telegram groups. A group member sends `wxid_xxx`, the bot queues a seven-day trial build and replies with the download link for that account DLL. Configure channels and bindings under the group-bot tab in the admin console.

| Platform | Webhook URL | Verification |
|---|---|---|
| Telegram | `https://wx.increns.cn/api/v1/bots/telegram/<channel>` | `X-Telegram-Bot-Api-Secret-Token` compared with the channel secret |
| QQ | `https://wx.increns.cn/api/v1/bots/qq/<channel>` | HMAC-SHA256 signature header (leave the secret empty to disable) |

```text
member: wxid_ab1cd2ef3g4h
bot   : accepted · wxid_ab1cd2ef3g4h
        state: building
        send /status when it finishes to get the download link

member: /status
bot   : ready · wxid_ab1cd2ef3g4h
        download: https://wx.increns.cn/api/v1/bots/jobs/<job>/download
        expires: 2026-12-28 12:00 (fixed 7 days, rebuilds do not extend it)
```

- The same fixed seven-day window and single serial build queue as the website apply; an expired wxid is refused instead of restarted.
- By default a chat can only request the wxid **bound to it** in the admin console, so nobody can pull a build for an arbitrary account. A channel may opt into public wxid requests.
- Invalid input is explained instead of silently failing: directory suffixes (`_2260`), nicknames, phone numbers, `gh_` official accounts, group ids and WeChat aliases each get a specific message.
- Download links need no token, but they only expose jobs accepted through that bot; unknown jobs return 404 and unfinished jobs return 409.

<a id="en-quick-start"></a>

### Quick start

1. Install the supported [WeChat 4.2.1.11 x64 client](https://wx.increns.cn/downloads/WeChatWin_4.2.1.11.exe?v=16110060). Check the version and SHA256 in the [installer guide](docs/INSTALLER.md).
2. Request an account-specific DLL at [wx.increns.cn](https://wx.increns.cn) using the actual login **wxid**, rather than a display name or WeChat alias. The fixed trial lasts seven days; rebuilding for the same wxid retains the original trial window.
3. Exit WeChat. In its version directory, back up the original `mmmojo_64.dll` as `mmmojo_64.original.dll`, then place the downloaded proxy DLL there.
4. Create `wx.ini` beside the DLL. Choose your own random token and set the callback URL if needed:

```ini
[wx]
port=30001
token=REPLACE_WITH_YOUR_OWN_RANDOM_TOKEN
callback_url=https://your-server.example/wechat/events
```

5. Start WeChat, log in to the licensed account and allow the configured port on the Windows private network when prompted. Use the IP of the Windows computer as the API host.

Check service health first, then query a local conversation. Commands below use a Bash-compatible shell; replace the address and token.

```sh
BASE_URL="http://WINDOWS_IP:30001"
TOKEN="YOUR_RANDOM_TOKEN_FROM_WX_INI"

curl -sS "$BASE_URL/health"
curl -sS "$BASE_URL/messages/recent?conversation=filehelper&limit=20" \
  -H "Authorization: Bearer $TOKEN"
```

Python example (`pip install requests`; set `WXBRIDGE_BASE_URL` and `WXBRIDGE_TOKEN` in your environment):

```python
import os
import requests

response = requests.get(
    f"{os.environ['WXBRIDGE_BASE_URL']}/messages/recent",
    headers={"Authorization": f"Bearer {os.environ['WXBRIDGE_TOKEN']}"},
    params={"conversation": "filehelper", "limit": 20},
    timeout=30,
)
response.raise_for_status()
print(response.json())
```

`GET/HEAD /health` and the read-only `/docs` pages are public. Business requests require a Bearer token plus a valid account/time license. The website provides downloads and documentation; business requests go to your Windows computer. A token does not encrypt plain HTTP; use HTTPS when providing remote access.

<a id="en-capabilities"></a>

### Capabilities and integration use cases

| Capability | Available integration |
|---|---|
| WeChat messaging API | Send text and local images; read local private/group chat history with cursor pagination |
| Message Webhooks | Receive new inbound messages; process text, image metadata and video metadata in your application |
| Contacts and groups | Query contacts, groups and local member snapshots; exact phone / WeChat ID search and friend-request submission |
| WeChat Channels / Finder | Search videos, creators and live streams; paginate creator posts, following feeds and comments |
| Channels product information | Retrieve attached product links and creator showcase entry points |
| Official Accounts | List subscriptions; retrieve articles, article bodies, selected comments and replies |
| Moments / SNS | Visible posts/comments; images, ordinary Moments videos and covers |
| Image handling | Decode supported DAT images and download decoded files over HTTP with `HEAD` / `Range` |

Use the HTTP API as a backend for a **WeChat chatbot**, customer service workflow, CRM integration, group-message notification tool or a dashboard for content visible to your account. AI chatbot logic runs in your own application: WXBridge supplies messages and API calls, and does not bundle an LLM service or a dedicated SDK for every language.

<a id="en-api-routes"></a>

### API routes

**34 documented routes across seven categories**, including the reserved XML forwarding route that currently returns HTTP 501. Follow each link for parameters, pagination and curl / Python examples.

| Category | Method and route | Data / pagination |
|---|---|---|
| Channels | [POST `/channels/search`](docs/API.md#search) | Video, creator and live search; `page` |
| Channels | [POST `/channels/accounts/profile`](docs/API.md#profile) | Creator profile and posts; `last_buffer` |
| Channels | [POST `/channels/following/videos`](docs/API.md#following) | Following feed; `last_buffer` / `session_buffer` |
| Channels | [POST `/channels/live`](docs/API.md#live) | Recommended live streams; `last_buffer` / `session_buffer` |
| Channels | [POST `/channels/videos/comments`](docs/API.md#video-comments) | Comments and replies; `last_buffer` |
| Channels | [POST `/channels/videos/comments/create`](docs/API.md#video-comment-create) | Submit comment/reply; persistent request_id deduplication |
| Channels | [POST `/channels/videos/products`](docs/API.md#products) | Product links attached to a video |
| Channels | [POST `/channels/accounts/showcase-entry`](docs/API.md#showcase) | Creator showcase / shop entry points |
| Official Accounts | [GET `/official-accounts`](docs/API.md#official-accounts) | Local subscriptions; `offset` / `limit` |
| Official Accounts | [POST `/official-accounts/articles`](docs/API.md#articles) | Article lists; native `offset` |
| Official Accounts | [POST `/official-accounts/articles/detail`](docs/API.md#article-detail) | Article body and metadata |
| Official Accounts | [POST `/official-accounts/articles/comments`](docs/API.md#article-comments) | Selected comments and replies; `offset` / `buffer` |
| Moments | [POST `/moments`](docs/API.md#moments) | Visible posts, XML and counts; `max_id` |
| Moments | [POST `/moments/media/download`](docs/API.md#moments-media) | Images, ordinary videos and covers; returned media_id and variants |
| Moments | [POST `/moments/images/download`](docs/API.md#moments-images) | Compatibility alias of unified media downloader |
| Moments | [POST `/moments/comments`](docs/API.md#moments-comments) | Comments and reply relations; `after_comment_id` |
| Messages | [GET `/messages/recent`](docs/API.md#recent) | Local chat records; `before_local_id` or `after_local_id` |
| Messages | [POST `/SendTextMsg`](docs/API.md#send-text) | Submit a text message |
| Messages | [POST `/SendImgMsg`](docs/API.md#send-image) | Submit a local Windows image |
| Messages | [POST `/Decode_Pic`](docs/API.md#decode) | Decode a supported account-local DAT image |
| Messages | [GET `/media/files/{file_id}`](docs/API.md#media-download) | Download an image or Moments video; `HEAD` / `Range` |
| Messages | [POST `/ForwardXMLMsg`](docs/API.md#forward-xml) | **Not adapted; HTTP 501** |
| Groups | [GET `/groups`](docs/API.md#groups) | Locally known groups |
| Groups | [GET `/groups/{chatroom_id}/members`](docs/API.md#members) | Local group-member snapshots |
| Contacts | [GET `/contacts`](docs/API.md#contacts) | Contacts and filters; `offset` / `limit` |
| Contacts | [POST `/contacts/search`](docs/API.md#contact-search) | Exact phone / WeChat ID lookup |
| Contacts | [POST `/contacts/friend-requests`](docs/API.md#friend-requests) | Submit a request using a search result |
| Account & diagnostics | [GET `/health`](docs/API.md#health) | Public service / license status |
| Account & diagnostics | [GET `/account`](docs/API.md#account) | Actual logged-in account |
| Account & diagnostics | [POST `/GetSelfProfile`](docs/API.md#self-profile) | Compatible self-profile endpoint |
| Account & diagnostics | [POST `/contexts/activate`](docs/API.md#context-activate) | Initialize and verify request contexts |
| Account & diagnostics | [GET `/native/db-status`](docs/API.md#db-status) | Local database and backfill diagnostics |
| Account & diagnostics | [POST `/native/channel-selftest`](docs/API.md#selftest) | Native-object / JSON self-test |
| Account & diagnostics | [GET `/events`](docs/API.md#events) | Recent diagnostics; not a chat-message queue |

<a id="en-call-frequency"></a>

### Call frequency and account restrictions

> [!CAUTION]
> Even low-frequency calls can trigger account restrictions or security verification. These observations and conservative recommendations are not official WeChat quotas or an account-safety guarantee. Stop business calls for the account if you encounter HTTP 429, native `ret=-24`, a frequency warning or security verification. Follow the client instructions; do not automatically retry or switch targets or endpoints to continue.

**Observed on 2026-12-15:** one account, one global in-flight request, 31 online HTTP requests, with at least **90.002 seconds from each completion to the next request** and additional asynchronous related reads disabled. One text and one image were sent to File Transfer Assistant, and one friend request was submitted. No 429, native `-24` or security-verification prompt was observed in that run. Repeated friend requests, bulk messaging and comment-posting rates were not validated.

| Request type | Recommended calling pattern |
|---|---|
| Online content, search and pagination | One shared queue per account; concurrency 1; wait at least **120 seconds after completion** before the next request |
| Messages, friend requests and comment submissions | Submit once for an actual need through the same queue. Do not batch, repeat targets or resend automatically. A 120-second delay is not a validated safe rate for repeated writes |
| Local snapshots, health and message-history queries | Read on demand; if polling is necessary, use an interval of at least **10 seconds** and prefer Webhooks for new messages |

One HTTP call may generate several native requests. For initial integration, set `behavior.enabled=false` if calling `/contexts/activate`. **The caller must implement rate control**, including automatic Webhook replies; the DLL and example callback server do not implement the recommended shared queue.

<a id="en-webhooks"></a>

### Message Webhooks and Python callback example

Set `callback_url` in `wx.ini`, then restart WeChat. Return HTTP 2xx to acknowledge delivery and deduplicate by `event_id`. Delivery uses an in-memory queue with at most three attempts; it does not guarantee delivery or replay history. Outbound messages are recorded through the local database, and do not generate inbound-message Webhooks.

Read [callback configuration and image/video fields](docs/配置与消息回调.md) and the [Webhook protocol](docs/CALLBACKS.md).

The repository includes a single-file, standard-library [Python callback server](callback_server.py). It reads the root [wx.ini](wx.ini), listens on port 8088 at `/wechat/events`, and replies **“你好”** to normal inbound messages in the same private chat or group. It ignores self-sent messages and system notifications.

1. Set the same token in the repository's `wx.ini` and the Windows client directory's `wx.ini`.
2. For the same computer, use `callback_url=http://127.0.0.1:8088/wechat/events`, then restart WeChat.
3. Run with Python 3.10+ from the repository root:

```sh
python callback_server.py
```

For separate computers, change `WECHAT_HOST` in the script to the WeChat computer's IP, set `callback_url` to the callback computer's IP, and ensure both ports are reachable. Use this example only on localhost or a trusted LAN. It retains up to 1,024 deduplication IDs during a run, clears them when the window fills, does not persist them across restarts, and does not automatically retry sends. It has no shared rate limiter; use controlled test messages.

<a id="en-limitations"></a>

### Compatibility and known limitations

- The supported native DLL target is **Windows WeChat / Weixin 4.2.1.11 x64**. Other versions require adaptation; the WeChat runtime remains on Windows even when callers use another operating system.
- History comes from the current account's local database and subsequent persistent records. It does not fetch cloud history that has not synchronized locally. Initial backfill may return `503/message_history_initializing`.
- `before_local_id` pages backward and `after_local_id` reads newer records; they are mutually exclusive. Records are merged by account, conversation and message ID in the account-local `wxbridge-history/messages.sqlite3`.
- Access to content follows the logged-in account's permissions and native responses. A successful HTTP status or an empty list does not prove that every feature is available.
- **XML forwarding returns HTTP 501. WXGF original-image conversion returns 422 and is not supported. Ordinary Moments video and cover download is supported; chat video-file download remains unavailable.** Video metadata is available; a decoded JPEG thumbnail remains a thumbnail.
- Supported decoded image formats include PNG, JPEG, GIF, BMP and WebP. Showcase routes return entry-point information, not a full product inventory or SKU catalog.
- Friend-request submission does not mean the recipient accepted it. Use contact state and subsequent messages to confirm.
- Read the [dated verification results](docs/STATUS.md) for the exact tested scope. Previously tested behavior does not imply a fresh live verification today.

<a id="en-faq"></a>

### FAQ

**Does the DLL require Python or Frida?** The distributed native DLL does not. Python is needed only if you choose to run the Python caller or callback example.

**Can I connect an AI chatbot or an existing backend?** Yes, through HTTP and inbound-message Webhooks. Your application supplies the model, conversation state, business logic and account-level request queue.

**Is XML forwarding supported?** The reserved route returns HTTP 501. Use the documented text/image routes where appropriate; do not infer forwarding support from the route name.

**Is this repository the complete hook source code?** It publishes product documentation, redacted response examples and callback examples. The native implementation and account-specific licensed DLLs are distributed separately. This is a third-party integration and is not an official Tencent / WeChat API.

**How does licensing work?** A fixed **seven-day trial per wxid**, followed by **CNY 299 per account for 365 days**. Rebuilds retain the original trial window. For unavailable functionality, refunds are based on unused days; contact the administrator. See [licensing](docs/AUTHORIZATION.md) and [purchase / refunds](docs/PURCHASE.md).

### Documentation and community

| Resource | Contents |
|---|---|
| [API reference](docs/API.md) | All 34 published routes, parameters, errors and curl / Python examples |
| [Installation and usage](docs/USAGE.md) | Deployment, wxid, LAN access and troubleshooting |
| [Callback guide](docs/配置与消息回调.md) | Configuration, fields, retries, images and video metadata |
| [Verification status](docs/STATUS.md) | Tested scope and unavailable features |
| [Redacted responses](docs/raw-responses/README.md) | Public format examples rather than live account data |
| [Postman collection](docs/postman_collection.json) | Import and supply your own base URL, token and resource IDs |
| [License and trial](docs/AUTHORIZATION.md) | Account binding, validity and rebuild rules |
| [Purchase and refunds](docs/PURCHASE.md) | Pricing and support |

Thanks to the [LINUX DO](https://linux.do) community, where WXBridge was first introduced. Join [Telegram](https://t.me/WechatNativeHook) for trial, licensing and support, or scan the [QQ group QR code](docs/assets/qq-group-qr.jpg) to join **wechat-hook**.

**Related terms:** WeChat API, Weixin API, WeChat Hook, Windows WeChat automation, WeChat bot, message Webhook, chat history API, WeChat Channels / Finder, Official Accounts, Moments / SNS, HTTP API, Python integration.

[简体中文](README.md)

### Moments media downloads

After login and license validation, call the list API directly; no manual Moments page or context activation is required. Read media_id, download_api and variants from the returned media object, then GET the prepared download_url with the same Bearer token. IDs expire after 15 minutes and belong to the current process/account. See the [parameter mapping](docs/API.md#moments-media) and [runnable HTTP caller](docs/examples/download_moments_media.py).
