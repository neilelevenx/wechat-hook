<p><img src="docs/assets/wxbridge-avatar.png" width="72" height="72" alt="WXBridge · WeChat / Weixin HTTP API"></p>

# WXBridge · WeChat Native Hook

**[中文](#中文) | [English](#english)**

Windows 微信原生 HTTP API / 消息 Webhook · Native WeChat / Weixin API for Windows

[![Platform: Windows x64](https://img.shields.io/badge/Platform-Windows_x64-0078D4)](docs/INSTALLER.md)
[![WeChat: 4.2.1.11](https://img.shields.io/badge/WeChat-4.2.1.11-07C160)](docs/INSTALLER.md)
[![API: HTTP + Webhook](https://img.shields.io/badge/API-HTTP_%2B_Webhook-2563EB)](docs/API.md)
[![Trial: 7 days](https://img.shields.io/badge/Trial-7_days-59636E)](https://wx.increns.cn)

[官网与试用 / Website](https://wx.increns.cn) · [API 文档](docs/API.md) · [安装 / Setup](docs/USAGE.md) · [Postman](docs/postman_collection.json) · [Telegram](https://t.me/WechatNativeHook)

<a id="中文"></a>

## 中文

[**中文**](#中文) | [English](#english)

Windows 微信原生 HTTP API 与消息 Webhook。支持视频号、公众号、朋友圈、联系人和群消息接入，适配 **WeChat / Weixin 4.2.1.11 x64**。运行 DLL 无需 Frida、Python 或 Node。

面向**微信机器人、客服工具、CRM 集成、群消息通知和内容查询**：通过一个 HTTP 服务接入已登录微信的消息、联系人、群、视频号、公众号和朋友圈。调用端可使用 Python、JavaScript / TypeScript、Go、Java、C# 等支持 HTTP 的语言；AI 回复与业务编排由调用方实现。

本仓库提供产品文档、脱敏响应和回调示例；原生实现及账号专属授权 DLL 单独分发。本项目为第三方接入工具，并非腾讯或微信官方 API。

[快速开始](#快速开始) · [功能概览](#功能概览) · [接口总览](#接口总览) · [消息回调](#消息回调) · [已知限制](#可用范围) · [常见问题](#常见问题) · [English quick start](#en-quick-start)

### 功能概览

| 接入方向 | 当前能力 |
|---|---|
| 微信消息 API / 机器人接入 | 文本与本地图片发送、私聊和群聊本机历史分页、消息 Webhook |
| 联系人与群查询 | 联系人、群和本机成员快照；准确手机号 / 微信号搜索与好友申请 |
| 视频号 / Channels / Finder | 视频、作者和直播搜索；作者作品、关注流、评论与回复分页 |
| 视频号商品信息 | 视频挂载商品链接、作者橱窗 / 店铺入口 |
| 公众号 / Official Accounts | 订阅列表、文章列表、正文、精选评论与回复 |
| 朋友圈 / Moments / SNS | 当前账号可见动态、评论及分页 |
| 图片与 HTTP 下载 | 支持格式的 DAT 图片解码、解码文件下载、HEAD / Range |

适配版本为 **Windows 微信 4.2.1.11 x64**。消息转发、原图格式等具体边界见[可用范围](#可用范围)；完整实测记录见 [STATUS](docs/STATUS.md)。


## ⚠️ 调用频率与账号风控（使用前必读）

> [!CAUTION]
> **低频调用也可能触发微信限制或安全验证。以下是本项目实测记录与保守建议，不是微信官方额度，也不是“防封”保证。**
> **出现 HTTP 429、原生 `ret=-24`、“操作过于频繁”或账号安全验证提示时，立即停止该账号的后续业务调用。按客户端提示处理，确认恢复后再人工决定是否继续；不要自动重试、换目标或换接口继续尝试。**

**2026-12-15 实测频率：** 单个账号、全局单并发，共 31 次在线 HTTP 请求；每次请求完成后，到下一次请求发起至少间隔 **90.002 秒**，并关闭额外异步关联读取。文字、图片各向文件传输助手发送 1 次，好友申请仅提交 1 次。本轮未观察到 429、原生 `-24` 或安全验证提示。**未验证连续添加好友、批量发送消息或发表评论的安全频率。**

| 场景 | 建议频率与调用方式 |
|---|---|
| 在线内容读取、搜索、翻页、评论及回复读取 | **同一账号并发为 1；上次请求完成后至少等待 120 秒。** 所有调用方、接口和分页共用一个队列，不要分别限速后再并发调用。 |
| 发送消息、好友申请、发表评论 | 仅按真实需求单次提交，也纳入上述队列；不做批量发送、循环添加或失败后自动重发。同一目标不要重复申请。**120 秒不是连续添加或连续发评论的安全频率。** |
| 本地快照、健康检查、消息记录查询 | 按需读取；必须轮询时，建议间隔 **至少 10 秒**。优先接收消息回调，避免高频拉取全部联系人、群或历史记录。 |

一次 HTTP 调用可能触发上下文初始化或多个原生请求，额外异步关联读取也会增加实际请求量。首次接入建议在 `/contexts/activate` 请求中设置 `behavior.enabled=false`。**限频需要由调用方实现，回调自动回复也必须纳入同一账号的队列；不要假定 DLL 或示例代码已经内置上述限速。**

## 致谢与社区

感谢 [LINUX DO](https://linux.do) 社区，WXBridge 在此首发与交流。

[QQ 交流群：扫码加入 wechat-hook](#qq-交流群)

[官网与七天试用](https://wx.increns.cn) · [接口文档](docs/API.md) · [安装教程](docs/USAGE.md) · [Telegram 交流群](https://t.me/WechatNativeHook)

## 接口总览

**31 个 HTTP 接口，分为 7 类。** 下表列出每个接口的用途、返回内容与分页方式，点击路径查看参数及 curl / Python requests 示例。

[视频号 · 7](#视频号) · [公众号 · 4](#公众号) · [朋友圈 · 2](#朋友圈) · [消息 · 6](#消息) · [群 · 2](#群) · [搜索与添加好友 · 3](#搜索与添加好友) · [账号与诊断 · 7](#账号与诊断)

内容接口在请求时自动创建所需原生对象；公众号评论必要时由程序加载文章 WebView。正常登录授权账号后即可调用，也可用 `/contexts/activate` 提前检查。

### 视频号

| 方法 | 接口 | 用途与返回数据 | 分页 |
|---|---|---|---|
| POST | [`/channels/search`](docs/API.md#search) | 按关键词搜索视频、账号、直播；返回结果卡片、docID、searchID、offset | `page` |
| POST | [`/channels/accounts/profile`](docs/API.md#profile) | 作者资料与作品列表，包含作品 ID、描述及媒体信息 | `last_buffer` |
| POST | [`/channels/following/videos`](docs/API.md#following) | 当前账号已关注视频号的视频流、作者及作品信息 | `last_buffer` / `session_buffer` |
| POST | [`/channels/live`](docs/API.md#live) | 推荐直播列表、主播资料、可读取的直播播放地址 | `last_buffer` / `session_buffer` |
| POST | [`/channels/videos/comments`](docs/API.md#video-comments) | 视频一级评论与楼中楼回复；返回作者、正文、评论 ID 和回复关系 | `last_buffer` |
| POST | [`/channels/videos/products`](docs/API.md#products) | 指定视频挂载的商品名称、跳转链接及关联作品 ID | — |
| POST | [`/channels/accounts/showcase-entry`](docs/API.md#showcase) | 作者主页的橱窗、店铺或商品入口信息 | —；仅入口 |

### 公众号

| 方法 | 接口 | 用途与返回数据 | 分页 |
|---|---|---|---|
| GET | [`/official-accounts`](docs/API.md#official-accounts) | 当前账号本地订阅的公众号 username、昵称、别名及头像 | `offset` / `limit` |
| POST | [`/official-accounts/articles`](docs/API.md#articles) | 指定公众号实时文章列表，包含标题、链接及摘要 | 原生 `offset` |
| POST | [`/official-accounts/articles/detail`](docs/API.md#article-detail) | 按文章链接获取正文、标题、作者、发布时间及评论元数据 | 支持多个 URL |
| POST | [`/official-accounts/articles/comments`](docs/API.md#article-comments) | 文章精选评论及指定评论的回复，包含作者、正文与评论 ID | `offset` / `buffer` |

### 朋友圈

| 方法 | 接口 | 用途与返回数据 | 分页 |
|---|---|---|---|
| POST | [`/moments`](docs/API.md#moments) | 联系人可见动态、原始 XML、发布时间、点赞与评论计数 | `max_id` |
| POST | [`/moments/comments`](docs/API.md#moments-comments) | 指定动态的评论、回复关系及时间，标明原生返回数量与完整性 | `after_comment_id` |

### 消息

| 方法 | 接口 | 用途与返回数据 | 分页 / 状态 |
|---|---|---|---|
| GET | [`/messages/recent`](docs/API.md#recent) | 私聊、群聊、文件传输助手的持久记录；正文、发送者、方向、状态；图片 DAT 路径、视频元数据 | `before_local_id` 翻历史；`after_local_id` 读新增 |
| POST | [`/SendTextMsg`](docs/API.md#send-text) | 向联系人、群或文件传输助手发送文本 | 返回提交结果；可读消息记录核对 |
| POST | [`/SendImgMsg`](docs/API.md#send-image) | 发送 Windows 本地图片文件 | 返回提交结果；可读消息记录核对 |
| POST | [`/Decode_Pic`](docs/API.md#decode) | 将当前账号可解码的 DAT 保存为图片，返回文件路径、类型及下载地址 | PNG / JPEG / GIF / BMP / WebP；WXGF 暂不支持 |
| GET | [`/media/files/{file_id}`](docs/API.md#media-download) | 下载已成功解码的图片二进制 | 支持 `HEAD` / `Range` |
| POST | [`/ForwardXMLMsg`](docs/API.md#forward-xml) | 预留 XML 消息转发入口 | **未适配，HTTP 501** |

消息接收同时支持 **Webhook**，在 `wx.ini` 中配置 `callback_url` 即可。文本、图片及视频消息保留原始内容；视频类型 43/62 解析时长、大小及可取得的尺寸信息。持久记录按账号、会话和消息 ID 合并回调与数据库记录。

### 群

| 方法 | 接口 | 用途与返回数据 | 范围 |
|---|---|---|---|
| GET | [`/groups`](docs/API.md#groups) | 群 ID、群名称及联系人字段 | 当前账号本地已知群 |
| GET | [`/groups/{chatroom_id}/members`](docs/API.md#members) | 成员 username、昵称、备注及群主信息 | 本机已有成员快照 |

### 搜索与添加好友

| 方法 | 接口 | 用途与返回数据 | 分页 / 参数 |
|---|---|---|---|
| GET | [`/contacts`](docs/API.md#contacts) | 本地联系人、备注、别名、头像、关系标志；支持好友筛选与关键词过滤 | `offset` / `limit` |
| POST | [`/contacts/search`](docs/API.md#contact-search) | 按准确手机号或微信号在线查询，返回联系人资料及短期 `search_result_id` | `search_type=phone` 或 `wechat_id` |
| POST | [`/contacts/friend-requests`](docs/API.md#friend-requests) | 使用搜索结果发送一次好友申请，可填写申请语句和备注 | `message` / `remark`；重复 409，限流 429 |

好友申请提交成功不表示对方已通过；可结合后续消息回调与联系人状态确认。搜索和添加应按需调用，遇限流按返回信息处理。

### 账号与诊断

| 方法 | 接口 | 用途与返回数据 | 访问说明 |
|---|---|---|---|
| GET | [`/health`](docs/API.md#health) | 服务状态、授权有效期、账号就绪状态及可用时的运行诊断 | `GET` / `HEAD` 免 token |
| GET | [`/account`](docs/API.md#account) | 当前实际登录账号的 wxid、别名、昵称和快照信息 | 需 token 与有效授权 |
| POST | [`/GetSelfProfile`](docs/API.md#self-profile) | 兼容的本人资料查询入口，返回当前账号基本身份 | 需 token 与有效授权 |
| POST | [`/contexts/activate`](docs/API.md#context-activate) | 生成或激活请求环境，实际读取核对就绪状态，配置概率性异步只读行为 | 业务接口已自动处理缺失对象 |
| GET | [`/native/db-status`](docs/API.md#db-status) | 联系人、群成员及消息库的观察计数、回填状态与错误诊断 | 诊断数据 |
| POST | [`/native/channel-selftest`](docs/API.md#selftest) | 原生 JSON 往返、回调执行与销毁自检 | 不替代真实业务验证 |
| GET | [`/events`](docs/API.md#events) | 最近原生调用的请求、响应及错误诊断事件，凭据脱敏 | 最多 100 条；非聊天消息队列 |

## 可用范围

- 消息历史来自本机已有数据库及后续持久记录；不补拉尚未同步到本机的云端历史。首次回填未完成时返回 `503/message_history_initializing`。
- 内容和评论以当前微信账号权限及原生返回为准；未发布动态或没有评论时，列表可能为空。
- 视频消息已支持记录与元数据解析，**视频文件下载尚未实现**。
- 图片支持 PNG、JPEG、GIF、BMP、WebP；**WXGF 原图转码暂不支持，返回 422**。如明确选择 JPEG 缩略图，下载结果仅为缩略图。
- **XML 转发暂不可用，返回 501**；橱窗接口只提供入口信息，不提供完整商品库存或 SKU。

[查看 2026-12-06 逐项实测范围](docs/STATUS.md) · [查看全部参数与错误码](docs/API.md)

## 快速开始

1. 安装 [Windows 微信 4.2.1.11 x64](https://wx.increns.cn/downloads/WeChatWin_4.2.1.11.exe?v=16110060)，[核对版本与 SHA256](docs/INSTALLER.md)。
2. 在 [官网](https://wx.increns.cn) 使用真实登录 wxid 生成账号专属 DLL。固定试用七天，同一 wxid 可重复编译，沿用首次起止时间。
3. 退出微信，将版本目录中的原厂 `mmmojo_64.dll` 备份为 `mmmojo_64.original.dll`，再放入下载的代理 DLL。
4. 在同目录放置 [wx.ini](wx.ini)，设置自己的随机 token、端口和回调地址。
5. 启动微信并登录授权账号，按需允许 Windows 防火墙专用网络入站。

```ini
[wx]
port=30001
token=REPLACE_WITH_YOUR_OWN_RANDOM_TOKEN
callback_url=https://your-server.example/wechat/events
```

业务接口请使用运行微信电脑的 IP；官网用于试用编译与文档查阅。`GET/HEAD /health`、`/docs` 及其静态文档免 token；业务接口需 Bearer token，并继续校验实际账号和授权时间。

```sh
BASE_URL="http://WINDOWS_IP:30001"
TOKEN="从自己的 wx.ini 读取"
curl -sS "$BASE_URL/health"
curl -sS "$BASE_URL/messages/recent?conversation=filehelper&limit=20" \
  -H "Authorization: Bearer $TOKEN"
```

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

`before_local_id` 用于向前翻历史，`after_local_id` 用于读取新增消息，两者互斥。收到消息时保存回调记录，微信本地数据库补入已有历史和本人发送记录，按账号、会话和消息 ID 合并。记录保存在当前账号目录的 `wxbridge-history/messages.sqlite3`；不会从云端补拉未同步到本机的历史。

## 消息回调

在 `wx.ini` 配置 `callback_url` 后重启微信。接收端返回 2xx 确认，按 `event_id` 幂等处理；失败最多尝试三次。Webhook 投递队列位于内存，有限重试，不保证必达，也不重放历史；持久消息记录可以另用历史接口读取。本人发送的消息通过本地数据库进入记录，不投递本人发送的 Webhook。

[回调字段、图片 DAT 路径与视频属性](docs/配置与消息回调.md) · [回调协议](docs/CALLBACKS.md)

### Python 回调测试

文件都在仓库根目录：[callback_server.py](callback_server.py) · [wx.ini](wx.ini) · [requirements.txt](requirements.txt)。服务代码只有一个文件，无第三方依赖，无需 `config.ini` 或数据库。

1. 编辑根目录 `wx.ini`，填写与微信客户端一致的 `token`。默认微信接口端口为30001，回调地址为 `http://127.0.0.1:8088/wechat/events`。
2. 将同样的 `port`、`token`、`callback_url` 配置写入 Windows 微信版本目录的 `wx.ini`，重启微信使回调配置生效。
3. 在仓库根目录启动（Python 3.10+）：

```sh
python callback_server.py
```

收到普通消息后回复“你好”：私聊回复原联系人，群消息回复原群；本人消息和系统通知不回复。`requirements.txt` 仅说明使用标准库，无需安装额外包。

跨机运行时，将 `callback_server.py` 顶部 `WECHAT_HOST` 改为微信电脑IP；`callback_url` 改为回调服务电脑IP，端口保持8088，并确保双方网络可达。同机默认配置无需改IP。

仅用于本机或可信内网回调测试。同一次运行中最多保留1024条事件标识，窗口清空或重启后不保留去重；发送失败不自动重试，接口 `ret=0` 不代表对方已收件。本地验证：`python -m unittest test_callback_server -v`。

## 常见问题

**需要安装 Python、Node 或 Frida 吗？** 原生 DLL 运行不需要。选择 Python 调用示例或回调测试服务时，调用端才需要 Python。

**可以接入 AI 微信机器人吗？** 可以通过 HTTP 和消息 Webhook 对接自己的模型与业务服务。模型、会话管理和全局限频队列由调用方实现，本项目不内置大模型服务。

**支持其他微信版本、macOS 或 Linux 吗？** 当前原生 DLL 仅适配 Windows 微信 4.2.1.11 x64。其他系统可作为 HTTP 调用端，微信客户端仍运行在 Windows；其他版本需要另行适配。

**转发和视频下载能用吗？** XML 转发当前返回 501，视频文件下载未实现；视频消息可保存记录并解析元数据。WXGF 原图转码暂不支持，解码后的缩略图仍然只是缩略图。

**试用和正式授权如何计费？** 每个 wxid 固定七天试用，重复编译沿用原有效期；正式授权为 299 元 / 账号 / 365 天。功能不可用时按未使用天数退款，详见[购买与退款](docs/PURCHASE.md)。

**相关检索词：** 微信 API、微信 Hook、微信机器人、微信消息回调、微信聊天记录接口、微信群消息、视频号 API、公众号文章接口、朋友圈接口、Windows 微信自动化、WeChat API、Weixin API、HTTP API、Webhook。

## 文档导航

| 文档 | 内容 |
|---|---|
| [API 参考](docs/API.md) | 31 个接口、七类功能、参数、返回数据、curl / requests |
| [安装与使用](docs/USAGE.md) | 查找 wxid、部署、局域网访问、换机和排障 |
| [消息回调](docs/配置与消息回调.md) | 配置、字段、重试、图片与视频、持久记录 |
| [授权与七天试用](docs/AUTHORIZATION.md) | 账号授权、重复编译、串行队列与固定有效期 |
| [实测状态](docs/STATUS.md) | 最新实际验证范围及未实现功能 |
| [响应格式示例](docs/raw-responses/README.md) | 公开脱敏响应，非当前在线账号数据 |
| [Postman 集合](docs/postman_collection.json) | 导入后填写服务地址、token 与实际资源参数 |
| [购买与退款](docs/PURCHASE.md) | 299 元 / 账号 / 365 天，功能不可用按未用天数退款 |
| [微信安装包校验](docs/INSTALLER.md) | 适配版本、下载及 SHA256 |

正式授权、续期及退款联系 [Telegram 群管理员](https://t.me/WechatNativeHook)，建议先完成七天试用。

<a href="https://t.me/WechatNativeHook"><img src="docs/assets/telegram-group-qr-square.png" width="200" alt="Telegram 交流群二维码"></a>

### QQ 交流群

使用 QQ 扫描下方二维码加入 **wechat-hook** 群聊，点击图片可查看原图。

<a href="docs/assets/qq-group-qr.jpg"><img src="docs/assets/qq-group-qr.jpg" width="260" alt="wechat-hook QQ 群聊二维码"></a>

本仓库发布产品文档与脱敏格式示例，源码、账号专属 DLL、授权数据库、凭据和私有消息记录不在发布范围内。

---

<a id="english"></a>

## English

[中文](#中文) | **English**

**WXBridge is a native Windows WeChat / Weixin HTTP API and message Webhook bridge.** Connect chatbots, customer service tools and existing applications to a logged-in WeChat desktop account. The native `mmmojo_64.dll` exposes messaging, contacts, groups, Channels, Official Accounts and Moments through a single HTTP service.

**Supported client: WeChat / Weixin 4.2.1.11 x64 on Windows.** The DLL runs without Frida, Python or Node.js. Applications can call the API from Python, JavaScript / TypeScript, Go, Java, C# or any language with an HTTP client. The optional Python callback example runs separately from the DLL.

[Website & 7-day trial](https://wx.increns.cn) · [API reference](docs/API.md) · [Installation](docs/USAGE.md) · [Postman collection](docs/postman_collection.json) · [Telegram](https://t.me/WechatNativeHook)

[Quick start](#en-quick-start) · [Capabilities](#en-capabilities) · [API routes](#en-api-routes) · [Webhooks](#en-webhooks) · [Limitations](#en-limitations) · [FAQ](#en-faq)

Detailed linked API documents are currently in Chinese; this English section covers setup, routes, operating limits and support.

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
| Moments / SNS | Read visible posts and comments with pagination |
| Image handling | Decode supported DAT images and download decoded files over HTTP with `HEAD` / `Range` |

Use the HTTP API as a backend for a **WeChat chatbot**, customer service workflow, CRM integration, group-message notification tool or a dashboard for content visible to your account. AI chatbot logic runs in your own application: WXBridge supplies messages and API calls, and does not bundle an LLM service or a dedicated SDK for every language.

<a id="en-api-routes"></a>

### API routes

**31 documented routes across seven categories**, including the reserved XML forwarding route that currently returns HTTP 501. Follow each link for parameters, pagination and curl / Python examples.

| Category | Method and route | Data / pagination |
|---|---|---|
| Channels | [POST `/channels/search`](docs/API.md#search) | Video, creator and live search; `page` |
| Channels | [POST `/channels/accounts/profile`](docs/API.md#profile) | Creator profile and posts; `last_buffer` |
| Channels | [POST `/channels/following/videos`](docs/API.md#following) | Following feed; `last_buffer` / `session_buffer` |
| Channels | [POST `/channels/live`](docs/API.md#live) | Recommended live streams; `last_buffer` / `session_buffer` |
| Channels | [POST `/channels/videos/comments`](docs/API.md#video-comments) | Comments and replies; `last_buffer` |
| Channels | [POST `/channels/videos/products`](docs/API.md#products) | Product links attached to a video |
| Channels | [POST `/channels/accounts/showcase-entry`](docs/API.md#showcase) | Creator showcase / shop entry points |
| Official Accounts | [GET `/official-accounts`](docs/API.md#official-accounts) | Local subscriptions; `offset` / `limit` |
| Official Accounts | [POST `/official-accounts/articles`](docs/API.md#articles) | Article lists; native `offset` |
| Official Accounts | [POST `/official-accounts/articles/detail`](docs/API.md#article-detail) | Article body and metadata |
| Official Accounts | [POST `/official-accounts/articles/comments`](docs/API.md#article-comments) | Selected comments and replies; `offset` / `buffer` |
| Moments | [POST `/moments`](docs/API.md#moments) | Visible posts, XML and counts; `max_id` |
| Moments | [POST `/moments/comments`](docs/API.md#moments-comments) | Comments and reply relations; `after_comment_id` |
| Messages | [GET `/messages/recent`](docs/API.md#recent) | Local chat records; `before_local_id` or `after_local_id` |
| Messages | [POST `/SendTextMsg`](docs/API.md#send-text) | Submit a text message |
| Messages | [POST `/SendImgMsg`](docs/API.md#send-image) | Submit a local Windows image |
| Messages | [POST `/Decode_Pic`](docs/API.md#decode) | Decode a supported account-local DAT image |
| Messages | [GET `/media/files/{file_id}`](docs/API.md#media-download) | Download a decoded image; `HEAD` / `Range` |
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
- **XML forwarding returns HTTP 501. WXGF original-image conversion returns 422 and is not supported. Video-file download is not implemented.** Video metadata is available; a decoded JPEG thumbnail remains a thumbnail.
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
| [API reference](docs/API.md) | All 31 published routes, parameters, errors and curl / Python examples |
| [Installation and usage](docs/USAGE.md) | Deployment, wxid, LAN access and troubleshooting |
| [Callback guide](docs/配置与消息回调.md) | Configuration, fields, retries, images and video metadata |
| [Verification status](docs/STATUS.md) | Tested scope and unavailable features |
| [Redacted responses](docs/raw-responses/README.md) | Public format examples rather than live account data |
| [Postman collection](docs/postman_collection.json) | Import and supply your own base URL, token and resource IDs |
| [License and trial](docs/AUTHORIZATION.md) | Account binding, validity and rebuild rules |
| [Purchase and refunds](docs/PURCHASE.md) | Pricing and support |

Thanks to the [LINUX DO](https://linux.do) community, where WXBridge was first introduced. Join [Telegram](https://t.me/WechatNativeHook) for trial, licensing and support, or scan the [QQ group QR code](docs/assets/qq-group-qr.jpg) to join **wechat-hook**.

**Related terms:** WeChat API, Weixin API, WeChat Hook, Windows WeChat automation, WeChat bot, message Webhook, chat history API, WeChat Channels / Finder, Official Accounts, Moments / SNS, HTTP API, Python integration.

[返回中文 / Back to Chinese](#中文)
