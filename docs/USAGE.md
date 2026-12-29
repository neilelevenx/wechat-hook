# 安装与使用教程

当前适配 Windows x64、WeChat / Weixin **4.2.1.11 x64**，使用原生 `mmmojo_64.dll`。运行无需安装额外语言环境。

## 下载匹配版本

下载[官方安装器留存副本](https://wx.increns.cn/downloads/WeChatWin_4.2.1.11.exe?v=16110060)，核对[SHA256与腾讯数字签名](https://wx.increns.cn/#guide)。官网显示4.2.1，实际安装模块为4.2.1.11。未来版本不能只通过改名兼容。

升级前退出全部微信，备份原客户端和自己的数据目录；不要在运行期间复制正在写入的数据库。按安装向导完成后，在实际安装目录找到 `Weixin.exe` 和 `4.2.1.11` 子目录。

## 找到自己的 wxid

wxid是实际登录账号内部ID，不是昵称或微信号别名。

1. 登录自己的微信，在文件资源管理器地址栏输入 `%USERPROFILE%\xwechat_files`。
2. 默认位置通常为 `C:\Users\你的Windows用户名\xwechat_files`；找到本人账号文件夹，例如 `wxid_xxxxxxxxxxxxxx_2260`。
3. 去掉末尾目录后缀 `_2260`，填写 `wxid_xxxxxxxxxxxxxx`。不要选择 All Users。
4. 若修改过数据位置，在微信“设置 → 文件管理”打开实际目录。

产品站支持粘贴文件夹名称或完整路径辅助提取，浏览器不会扫描C盘；提交前由本人确认账号。

## 生成七天测试 DLL

在[产品站](https://wx.increns.cn)提交真实wxid，编译完成后下载 `mmmojo_64.dll`。

- 固定7天，即604800秒，从首次实际开始编译时连续计算，不从首次下载或登录计算。
- 同一wxid有效期内可多次编译，已有任务时复用；首次开始编译后固定七天，重编、失败重试、换机和服务重启均不延期。多人任务串行排队，排队本身不开始新账号的计时。
- 保存任务号；浏览器只保存最近一次任务，清理浏览器数据可能丢失记录。

## 部署新版代理 DLL

下面 `D:\weixin` 是示例，以实际 `Weixin.exe` 所在目录为准。

1. 从托盘退出微信，确认该安装目录所有微信进程已经退出。
2. 打开 `D:\weixin\4.2.1.11`，找到**原厂** `mmmojo_64.dll`。
3. **首次部署时**，复制原厂SDK为同目录 `mmmojo_64.original.dll`。原厂SDK SHA256应为 `5e8b77a0c7c151b7f8c4e847de9f873de5da4f0e14ed03718bf68daa9b01d106`。已存在备份时先核对，不要用代理DLL覆盖原厂备份。
4. 将下载的代理 `mmmojo_64.dll` 覆盖版本子目录同名文件，将自己的 `wx.ini` 放在旁边。不要放在System32；新版不要在Weixin.exe旁放旧version.dll。
5. 启动微信，正常登录授权绑定的账号。

```text
D:\weixin\
  Weixin.exe                         官方原文件
  4.2.1.11\
    Weixin.dll                       官方原文件
    mmmojo_64.dll                     下载的代理DLL
    mmmojo_64.original.dll            本机原厂SDK备份（必需）
    wx.ini                           自己的配置与token
```

只分发一份自定义业务DLL。原厂SDK来自匹配安装包，升级或重装微信可能覆盖代理，需重新核对版本和SDK后部署。
## 保持 4.2.1.11 不被自动升级

当前代理 DLL 只适配 4.2.1.11。微信的自动升级会替换 `Weixin.exe` 和版本子目录，让代理 DLL 与新客户端不匹配，因此需要同时处理两件事。DLL 版本自带第一层，第二层要做一次即可。

**DLL 自带的启动窗口拦截。** 客户端启动后 5 分钟内，代理 DLL 每秒检查一次是否有 `WeixinUpdate.exe` 运行，发现即结束该进程；没有该进程时每 2 秒检查一次，5 分钟到点线程自行退出，之后不再有后台开销。它只阻止升级程序执行替换，不阻止客户端自己解压已经下载好的安装包。

**手动清掉已下载的升级内容。** 先退出全部微信，再处理下面的位置：

```text
%APPDATA%\Tencent\xwechat\update\          已下载的安装包与补丁（例如 update\download\4.2.1.57）
%APPDATA%\Tencent\xwechat\uh\uh.dat        升级记录，客户端据此继续安装
%APPDATA%\Tencent\xwechat\xplugin\plugins\  WeixinUpdateNew、UpdateNotify 等插件目录
<安装目录>\4.2.1.57\                        升级时新建的新版本子目录
```

把这些目录或文件移到备份位置，然后重新启动微信。这样客户端不再有可安装的升级包，也不会再读旧升级记录。清理后先用 `Weixin.exe` 的文件版本确认仍为 4.2.1.11，再部署代理 DLL 并核对 `/health` 的 `wechat_version`。

自动升级是客户端自身行为，腾讯调整升级逻辑后上述位置可能变化；升级提示也可能仍然出现。部署后建议定期检查 `Weixin.exe` 的实际版本，版本变化时重新核对 DLL 适配与授权。


回退时退出全部微信，将本机 `mmmojo_64.original.dll` 恢复为 `mmmojo_64.dll`；保留个人配置备份。不要把新版聊天数据库直接交给旧客户端打开。

## 配置 token、端口、回调

可从产品站[下载随机token配置](https://wx.increns.cn/downloads/wx.ini)，保存到**代理DLL旁**：

```ini
[wx]
port=30001
token=REPLACE_WITH_YOUR_OWN_RANDOM_TOKEN
callback_url=
```

自行生成时请替换示例token。没有配置文件时默认监听 `0.0.0.0:30001`、回调关闭；缺失/空token时业务请求401。GET/HEAD `/docs`及静态文档公开，可直接浏览。

回调示例 `callback_url=https://your-server/wechat/events`。修改后退出全部微信并重新启动，不支持热重载。token用于业务HTTP调用，不会自动作为回调凭据。详见[回调协议](配置与消息回调.md)。

## 一台机器运行多个微信（复制目录 + 独立 wx.ini + 不同端口）

同一台 Windows 电脑可以同时运行两个微信账号，每个账号有**自己的安装目录、自己的 `wx.ini`、自己的端口和 token**，两个实例互不影响。

### 1. 复制一份完整安装目录

假设现用微信在 `D:\wechat`，复制成第二份：

```powershell
# 复制前先退出微信，确认该目录没有 Weixin.exe 进程
Copy-Item 'D:\wechat' 'D:\wechat2' -Recurse -Force
```

目录结构会变成两份互相独立的微信：

```text
D:\wechat\                     第一份（原实例）
  Weixin.exe
  4.2.1.11\
    Weixin.dll
    mmmojo_64.dll             账号 A 的授权代理 DLL
    mmmojo_64.original.dll    本机原厂 SDK 备份
    wx.ini                    port=30001
D:\wechat2\                    第二份（新实例）
  Weixin.exe
  4.2.1.11\
    Weixin.dll
    mmmojo_64.dll             账号 B 的授权代理 DLL（另一个 wxid 编译）
    mmmojo_64.original.dll    本机原厂 SDK 备份
    wx.ini                    port=30010
```

> 微信 4.x 的配置实际读取**代理 DLL 所在目录**下的 `wx.ini`，即 `4.2.1.11` 子目录；放在 `Weixin.exe` 旁边的根级 `wx.ini` 不生效。

### 2. 两个目录写不同的 wx.ini

**端口不能相同**，否则第二个实例启动后监听失败。示例：第一个 `30001`，第二个 `30010`。

| 文件 | port | token | callback_url |
|---|---|---|---|
| `D:\wechat\4.2.1.11\wx.ini` | `30001` | 账号 A 自己的随机 token | 需要回调时填写 |
| `D:\wechat2\4.2.1.11\wx.ini` | `30010` | 账号 B 自己的随机 token | 需要回调时填写 |

```ini
; D:\wechat\4.2.1.11\wx.ini
[wx]
port=30001
token=<账号 A 的随机 token>
callback_url=http://127.0.0.1:8088/wechat/events
```

```ini
; D:\wechat2\4.2.1.11\wx.ini
[wx]
port=30010
token=<账号 B 的另一个随机 token>
callback_url=http://127.0.0.1:8088/wechat/events
```

两个文件的 token 应当不同：如果共用一个 token，任一账号的 token 泄露会同时影响两个实例，日志里也无法区分调用来源。

### 3. 各自目录启动各自的 Weixin.exe

```powershell
Start-Process 'D:\wechat\Weixin.exe'
Start-Process 'D:\wechat2\Weixin.exe'
```

- 不要只复制 `Weixin.exe` 到别的目录；必须整目录复制，微信会按进程所在目录加载 `4.2.1.11` 下的模块。
- 第二个实例第一次启动时，Windows Defender 防火墙会为 `D:\wechat2\Weixin.exe` 单独弹一次提示，选择**专用网络**并允许。
- 两个实例分别扫码登录**不同**的微信账号。

### 4. 按账号编译并安装各自的 DLL

代理 DLL 绑定登录账号的 wxid，**不能两个目录用同一份**：

1. 用账号 A 的 wxid 编译，放到 `D:\wechat\4.2.1.11\mmmojo_64.dll`。
2. 用账号 B 的 wxid 编译，放到 `D:\wechat2\4.2.1.11\mmmojo_64.dll`。
3. 每个目录首次部署都要先把**该目录的原厂** `mmmojo_64.dll` 备份为 `mmmojo_64.original.dll`。

把账号 A 的 DLL 放到账号 B 的目录，结果是被授权校验拒绝（业务接口返回授权错误），不是“也能用”。

### 5. 防火墙放行两个端口

```powershell
New-NetFirewallRule -DisplayName 'WXBridge DLL HTTP 30001' -Direction Inbound -Action Allow -Protocol TCP -LocalPort 30001 -Profile Private
New-NetFirewallRule -DisplayName 'WXBridge DLL HTTP 30010' -Direction Inbound -Action Allow -Protocol TCP -LocalPort 30010 -Profile Private
Get-NetTCPConnection -LocalPort 30001,30010 -State Listen | Select-Object LocalPort,OwningProcess
```

监听应该出现两行，且 `OwningProcess` 是两个不同的 Weixin 进程 PID。

### 6. 验证两个实例互不串号

```sh
curl -sS http://WINDOWS_IP:30001/account -H "Authorization: Bearer 账号A的token"
curl -sS http://WINDOWS_IP:30010/account -H "Authorization: Bearer 账号B的token"
# 交叉验证：用 A 的 token 请求 30010 应当返回 401
curl -sS -o /dev/null -w '%{http_code}\n' http://WINDOWS_IP:30010/account -H "Authorization: Bearer 账号A的token"
```

各自返回自己的 `wxid`，交叉请求返回 `401`，才算端口与账号都独立。

### 7. 已知边界

- 消息历史按账号分别存放在各自的数据目录（`xwechat_files\<wxid>_<后缀>\wxbridge-history\messages.sqlite3`），不会混在一起。
- **复制安装目录不等于完全隔离**：两个实例仍共享同一个 Windows 用户下的部分全局配置、插件与自动更新缓存。
- 微信自动更新可能把其中一个目录升级到新版本，导致该目录的代理 DLL 版本不匹配，需要重新核对版本后部署。
- 停止或升级其中一个实例时，先只结束该目录的 `Weixin.exe` 进程，另一个实例不受影响。
- 该配置已在 Windows 上实测：两个实例分别 `30001`/`30009`、不同账号、不同 token，并行调用各自返回自己的 wxid，交叉 token 请求均为 401。

## 局域网访问与首次验证

`0.0.0.0`是监听地址，远程调用使用运行微信机器的实际IP。允许Windows防火墙专用网络端口入站，例如管理员PowerShell：

```powershell
New-NetFirewallRule -DisplayName 'WXBridge DLL HTTP 30001' `
  -Direction Inbound -Action Allow -Protocol TCP -LocalPort 30001 -Profile Private
Get-NetTCPConnection -LocalPort 30001 -State Listen
```

```sh
BASE_URL="http://WINDOWS_IP:30001"
TOKEN="从自己的wx.ini读取token"
curl -sS "$BASE_URL/health"
curl -sS "$BASE_URL/account" -H "Authorization: Bearer $TOKEN"
curl -sS "$BASE_URL/docs" -o /tmp/wxbridge-docs.html
```

核对 `wechat_version=4.2.1.11`、`proxy_module=mmmojo_64.dll`、`backend=native-dll`、`frida_required=false`、`license.authorized=true`。正确token下health可显示授权失效原因与剩余时间；失效时不返回业务数据。文档免授权，与业务数据访问分别判断。公网传输使用HTTPS反向代理，Bearer token不加密明文HTTP。

## 公众号与页面上下文

先 `GET /official-accounts?keyword=名称`，将记录的 `username` 原样传入 `POST /official-accounts/articles`，不要传昵称。列表只包括本人本地订阅记录。

登录并通过账号授权后，可直接调用视频号、公众号和朋友圈接口；DLL缺少请求对象时自动创建，公众号评论首次需要会话时自动加载文章WebView，不需要人工打开内容页面。也可使用 POST /contexts/activate 提前初始化、逐项检查 ready，并配置相关异步只读行为。接口不会生成好友搜索凭据或绕过访问权限。

列表和评论按实际返回游标翻页，不能写死页数。H5/朋友圈对象没有固定TTL，进程或账号变化后自动重建；上游Cookie/令牌过期仍可能导致失败。搜索分页链10分钟未访问过期，好友search_result_id自查询起10分钟过期。/health.contexts仅列出缓存键，不能代替实际读取验证。

相关异步读取默认约1/3概率，随机延迟500..2000ms，冷却30秒、最多一个在途任务；不是每三次恰好一次。只读作者资料、文章详情/评论或朋友圈后页，不执行消息发送、联系人搜索/添加、关注、点赞或评论写入。通过 /contexts/activate 的 behavior.enabled=false 可关闭。

会话消息会自动回填到独立持久库；回填完成后，客户端空闲时也能读取。首次回填未完成可能返回503/message_history_initializing，不代表没有消息。橱窗仅入口，XML转发仍501。逐接口参数、curl和requests见[API](API.md)。

## 换机与授权

目标机器安装相同Windows x64微信版本，先保留**该机器原厂SDK**，再复制同一份授权代理DLL和自己的wx.ini到版本子目录，登录同一被授权wxid。账号不匹配/未登录/过期时拒绝业务调用和回调。

DLL不绑定硬件，换机不延长有效期；内容请求对象在新进程自动重建。不要复制别人的聊天数据库、配置token或登录凭据。

正式授权299元/账号/365天，联系[群管理员](https://t.me/WechatNativeHook)。功能不可用时，按未使用天数退款，联系管理员处理，无需页面填写申请。

## 排障

| 现象 | 检查 |
|---|---|
| 连接拒绝 | 是否退出后重新启动；代理是否放在4.2.1.11版本子目录；原SDK备份是否存在；实际端口与防火墙 |
| 401 | wx.ini是否在代理旁；token配置、Bearer头是否匹配；修改后是否重启 |
| 403 | 正确token访问health，检查账号/授权时间/完整性/系统时间 |
| 503 | 原生服务、文章会话或本地快照尚未就绪；检查原生错误与 /contexts/activate 的逐项结果；消息首次回填未完成时返回 message_history_initializing |
| 501 | XML未适配，当前不能调用成功 |
| 缺少原SDK或版本不符 | 恢复匹配官方安装包，核对哈希；不要混入其他版本SDK |

网站域名提供介绍、编译及下载；业务API位于运行微信电脑的IP和配置端口，两者不是同一服务。

## 朋友圈图片、视频与封面下载

登录已授权微信后直接调用列表，DLL自动准备请求环境；无需手动打开朋友圈或调用预热接口。依次从列表取得media_id、download_api、variants，再准备媒体并GET返回的download_url。参数映射、有效期与错误码见[API参考](API.md#moments-media)。

可运行[Python调用示例](examples/download_moments_media.py)，支持按返回游标查找媒体，以及下载字节数、类型与SHA-256核验。脚本默认最多检查 5 页；未找到时可用 `--max-pages N` 提高上限，范围仍限于接口返回的可见列表。仅调用HTTP接口，不包含Hook实现。

Windows PowerShell（在仓库根目录执行）：
```powershell
python -m pip install requests
$env:WXBRIDGE_BASE_URL = "http://WINDOWS_IP:30001"
$env:WXBRIDGE_TOKEN = "YOUR_TOKEN"
python .\docs\examples\download_moments_media.py --username CONTACT_USERNAME --type video --variant original --output moment.mp4
# 封面：variant改为thumb，output改为cover.jpg
```

Bash/zsh（同样在仓库根目录执行）：
```sh
python -m pip install requests
export WXBRIDGE_BASE_URL="http://WINDOWS_IP:30001"
export WXBRIDGE_TOKEN="YOUR_TOKEN"
python docs/examples/download_moments_media.py --username CONTACT_USERNAME --type video --variant original --output moment.mp4
# 封面：variant改为thumb，output改为cover.jpg
```

username为联系人实际username，不使用微信号alias或昵称。media_id限当前进程/账号15分钟，过期、重启、切号或淘汰后重取列表。不从XML或md5猜ID。示例只保存到调用方的新文件，不覆盖已有文件。视频保留原编码，不转码。
