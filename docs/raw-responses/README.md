# 响应示例

以下是历史实测返回的脱敏格式示例，不是当前在线账号的数据。字段说明和可用范围以最新 API 文档及实测状态为准。示例中的账号、URL、游标和文件标识需要替换为实际调用结果。`manifest.json` 只索引 20 个接口 HTTP 响应样本；其中 `files[].file` 是相对本目录的路径。其余样本是补充的回调、诊断或兼容名称示例，不计入这 20 项。

| 文件 | 对应接口 / 类型 | 说明 |
|---|---|---|
| [Decode_Pic.json](Decode_Pic.json) | `POST /Decode_Pic` | 图片 `.dat` 解码响应（HTTP 200） |
| [ForwardXMLMsg.json](ForwardXMLMsg.json) | `POST /ForwardXMLMsg` | XML 转发未适配错误响应（HTTP 501） |
| [GetSelfProfile.json](GetSelfProfile.json) | `POST /GetSelfProfile` | 当前登录账号个人资料响应 |
| [SendImgMsg.json](SendImgMsg.json) | `POST /SendImgMsg` | 发送本地图片响应 |
| [SendTextMsg.json](SendTextMsg.json) | `POST /SendTextMsg` | 发送文本消息响应 |
| [account.json](account.json) | `GET /account` | 当前登录账号身份信息响应 |
| [author-profile-response.json](author-profile-response.json) | `POST /channels/accounts/profile` | 视频号作者主页与作品列表响应（同接口样本） |
| [channels-accounts-profile.json](channels-accounts-profile.json) | `POST /channels/accounts/profile` | 视频号作者主页与作品列表响应 |
| [channels-accounts-showcase-entry.json](channels-accounts-showcase-entry.json) | `POST /channels/accounts/showcase-entry` | 视频号作者橱窗入口信息响应 |
| [channels-search.json](channels-search.json) | `POST /channels/search` | 视频号关键词搜索（账号类型）响应 |
| [channels-videos-products.json](channels-videos-products.json) | `POST /channels/videos/products` | 指定视频号作品挂载商品响应 |
| [contacts.json](contacts.json) | `GET /contacts` | 当前账号本地联系人/好友列表响应 |
| [context-activation-response.json](context-activation-response.json) | `POST /contexts/activate` | 内容上下文预热与异步只读配置响应 |
| [delivery.json](delivery.json) | 消息回调投递记录 | 群消息 Webhook 重试与投递验收结果 |
| [events.json](events.json) | `GET /events` | 原生 H5 诊断观察事件列表响应 |
| [group-members.json](group-members.json) | `GET /groups/{chatroom_id}/members` | 指定群成员列表响应 |
| [group-message.json](group-message.json) | 消息回调事件 | 群聊收到新消息的 Webhook POST 负载（`message.received`） |
| [groups.json](groups.json) | `GET /groups` | 当前账号本地已知群列表响应 |
| [health.json](health.json) | `GET /health` | 服务进程、授权、缓存与回调诊断状态响应 |
| [manifest.json](manifest.json) | 样本清单 | 20 个接口脱敏 HTTP 响应的请求、状态码、文件大小与 SHA-256 索引；文件路径相对本目录 |
| [messages-recent.json](messages-recent.json) | `GET /messages/recent` | 指定会话最近消息记录查询响应 |
| [native-channel-selftest.json](native-channel-selftest.json) | `POST /native/channel-selftest` | 原生 JSON 通道与回调自检响应 |
| [native-db-status.json](native-db-status.json) | `GET /native/db-status` | 原生数据库快照、账号代次与错误计数响应 |
| [official-accounts-articles.json](official-accounts-articles.json) | `POST /official-accounts/articles` | 指定公众号实时文章列表响应 |
| [official-accounts.json](official-accounts.json) | `GET /official-accounts` | 当前账号本地订阅公众号列表响应 |
| [video-products-response.json](video-products-response.json) | `POST /channels/videos/products` | 指定视频号作品挂载商品响应（同接口样本） |

[返回 API 文档](../API.md)
