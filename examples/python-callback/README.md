# Python 消息回调与自动回复

接收 WXBridge 的消息 Webhook，收到普通私聊或群消息后，通过 `POST /SendTextMsg` 向原会话回复 **你好**。文本、图片和视频等普通消息均可触发；系统通知、本人发送的消息及其他账号的回调不触发。

Python 3.10+，仅使用标准库，无第三方依赖。示例不需要 Frida，也不包含 DLL 或真实凭据。

## 文件

| 文件 | 用途 |
| --- | --- |
| `server.py` | 回调 HTTP 服务及后台回复线程 |
| `config.ini.example` | 回调服务配置模板 |
| `wx.ini.example` | Windows 微信目录的回调配置模板 |
| `requirements.txt` | 依赖说明，本示例无需第三方包 |
| `test_server.py` | 本地 HTTP 集成测试，不连接微信 |

## 启动

下载仓库后进入本目录：

```sh
cd examples/python-callback
python -m venv .venv
```

Windows PowerShell 激活环境：

```powershell
.\.venv\Scripts\Activate.ps1
Copy-Item config.ini.example config.ini
```

macOS / Linux：

```sh
source .venv/bin/activate
cp config.ini.example config.ini
```

如系统命令为 `python3`，将上述 `python` 替换为 `python3`。

生成一个随机回调 URL 密钥：

```sh
python -c "import secrets; print(secrets.token_hex(24))"
```

编辑 `config.ini`，填写：

- `base_url`：运行微信电脑的 API 地址，如 `http://192.168.1.19:30001`，不是官网地址。
- `token`：与微信版本目录内 `wx.ini` 的 token 一致。
- `account_wxid`：当前微信账号的 wxid，可从 `GET /account` 获取；换账号后须更新配置并重启服务。
- `callback_key`：刚生成的随机密钥。它与 API token 用途不同，不要公开。
- `host` / `port`：服务监听地址和端口。同机默认 `127.0.0.1:8088`；跨机接收时将 host 改为 `0.0.0.0`。

```sh
python -m pip install -r requirements.txt
python server.py --config config.ini
```

`requirements.txt` 仅有依赖说明，安装步骤不会安装任何第三方包。另开终端检查服务：

```sh
curl http://127.0.0.1:8088/health
```

正常返回 `{"status": "ok"}`，仅说明回调服务运行中。

## 配置微信回调

在 Windows 微信版本目录中、与 `mmmojo_64.dll` 同级的 `wx.ini` 配置：

```ini
[wx]
port=30001
token=与你的config.ini中token相同的值
callback_url=http://回调服务电脑的IP:8088/wechat/events/与你的callback_key相同的值
```

同机可使用 `127.0.0.1`；跨机必须使用微信电脑能访问的回调服务地址，不能填 `0.0.0.0`，并放行服务电脑的 TCP 8088 入站访问。回调服务也需要能访问微信电脑的 API 端口 30001。

保存后退出所有微信进程并重新启动，登录对应授权账号。让联系人发来一条消息：私聊回复该联系人，群聊回复原群，**不会给群成员另外发送私信**。这是自动回复，请在自己有权限使用的会话中启用；不要同时运行两个互相自动回复的机器人。

HTTP 地址适用于可信本机或内网；公网部署请通过反向代理配置 HTTPS，并保密回调 URL。DLL 不会给回调请求附加 API Bearer token，本示例通过 URL 中的独立随机密钥限制入口。

## 接收、去重与发送状态

回调校验后先写入本地 `events.sqlite3`，再返回 HTTP 200；后台单线程调用发送接口。响应 `queued` 表示事件已入库，`duplicate` 表示同账号相同 `event_id` 已收到，`ignored` 表示不符合回复条件。这些接收状态不代表消息已发出。

同一事件的 DLL 重试、服务重启后重新投递都不会再次发送回复。此处是**回调事件去重**，不会改动 WXBridge 发送接口；两条不同消息各自回复一次。

日志中的发送状态：

- `submitted`：发送接口返回 `ret=0`，仅表示提交成功，不表示对方已收到。实际记录可通过 `/messages/recent` 核对。
- `failed`：发送接口明确返回非成功结果或 HTTP 错误。
- `unknown`：网络异常、响应无法解析，或服务在发送途中退出；结果不确定。

发送失败或结果不确定时**不自动重试**，避免超时后重复发送；需自行核对日志及消息记录。收到回调200也不保证最终回复成功。数据库仅保存事件标识、账号、会话和状态，不保存收到的正文。

一个配置/数据库只运行一个服务进程。`config.ini`、数据库和虚拟环境已加入本目录 `.gitignore`；数据库会持续增长，可按自己的留存要求归档，删除记录后将失去相应历史去重能力。此示例未接入生产监控或多进程任务调度。

## 本地验证

```sh
python -m unittest -v
```

测试启动本地模拟 API 和真实回调 HTTP 服务，覆盖私聊/群回复目标、发送参数及鉴权、重启后事件去重、通知/本人/其他账号过滤，以及失败和发送中断后不重复发送。测试不会连接 Windows 微信或发送真实消息。

[完整回调字段与投递规则](../../docs/CALLBACKS.md) · [API 文档](../../docs/API.md)
