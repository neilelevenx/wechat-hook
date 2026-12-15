"""WXBridge 回调测试：读取同目录 wx.ini，收到普通消息后回复“你好”。"""
import configparser
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

WECHAT_HOST = '127.0.0.1'  # 跨机运行时改为Windows微信电脑的IP。


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def create_server(api_url, token, address=('0.0.0.0', 8088)):
    seen = set()  # 仅防止本次运行期间的回调重投；不落库。

    def reply(conversation):
        request = urllib.request.Request(api_url + '/SendTextMsg',
            json.dumps({'wxidorgid': conversation, 'msg': '你好'}, ensure_ascii=False).encode(),
            {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json; charset=utf-8'})
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
            with opener.open(request, timeout=5) as response:
                result = json.loads(response.read(65536))
            print('回复接口结果：', result, flush=True)
        except urllib.error.HTTPError as exc:
            print('回复失败，HTTP', exc.code, '；未自动重试', flush=True)
            exc.close()
        except (OSError, ValueError):
            print('回复结果未知，请核对消息记录；未自动重试', flush=True)

    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(3)

        def respond(self, code, status):
            body = json.dumps({'status': status}).encode()
            self.send_response(code)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            if self.path != '/wechat/events':
                self.respond(404, 'not_found')
                return
            try:
                size = int(self.headers.get('Content-Length', '0'))
                if not 0 < size <= 65536 or self.headers.get('Transfer-Encoding'):
                    raise ValueError('invalid body size')
                event = json.loads(self.rfile.read(size))
                if not isinstance(event, dict):
                    raise ValueError('object required')
                if (event.get('event') != 'message.received'
                        or event.get('sender') == event.get('account_wxid')):
                    self.respond(200, 'ignored')
                    return
                account, event_id, conversation = (event.get(k) for k in ('account_wxid', 'event_id', 'conversation'))
                if not all(isinstance(v, str) and 0 < len(v) <= 1024 and '\0' not in v
                           for v in (account, event_id, conversation)):
                    raise ValueError('missing event fields')
                key = (account, event_id)
                if key not in seen:
                    if len(seen) >= 1024:
                        seen.clear()
                    seen.add(key)
                    threading.Thread(target=reply, args=(conversation,), daemon=True).start()
                self.respond(200, 'ok')
            except (ValueError, UnicodeError):
                self.respond(400, 'invalid_event')

        def log_message(self, *_):
            pass

    return HTTPServer(address, Handler)


if __name__ == '__main__':
    ini = configparser.ConfigParser(interpolation=None)
    ini.read(Path(__file__).with_name('wx.ini'), encoding='utf-8-sig')
    token = ini.get('wx', 'token', fallback='').strip()
    if not token or 'REPLACE' in token:
        raise SystemExit('请先在同目录 wx.ini 填写与微信客户端一致的 token')
    port = ini.getint('wx', 'port', fallback=30001)
    with create_server(f'http://{WECHAT_HOST}:{port}', token) as server:
        print('回调监听 0.0.0.0:8088，路径 /wechat/events', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
