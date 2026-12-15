"""WXBridge 回调自动回复示例。Python 3.10+，仅使用标准库。"""
import argparse
from contextlib import closing
import configparser
import json
import logging
import sqlite3
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


def load_config(path):
    ini = configparser.ConfigParser(interpolation=None)
    if not ini.read(path, encoding='utf-8-sig'):
        raise ValueError('找不到配置文件，请先复制 config.ini.example 为 config.ini')
    c = dict(ini['callback'])
    c['port'] = int(c['port'])
    c['base_url'] = c['base_url'].rstrip('/')
    url = urlsplit(c['base_url'])
    if url.scheme not in ('http', 'https') or not url.hostname or url.username or url.password or url.query or url.fragment:
        raise ValueError('base_url 必须是微信电脑的 HTTP/HTTPS 地址')
    for key in ('token', 'account_wxid', 'callback_key'):
        if not c[key] or 'REPLACE' in c[key]:
            raise ValueError(f'请填写 {key}')
    if not all(ch.isalnum() or ch in '-_' for ch in c['callback_key']):
        raise ValueError('callback_key 仅使用字母、数字、下划线和连字符')
    c['database'] = str(Path(path).resolve().parent / c['database'])
    return c


def create_server(c):
    Path(c['database']).parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(c['database'])) as db, db:
        db.execute('''CREATE TABLE IF NOT EXISTS events (
            account TEXT NOT NULL, event_id TEXT NOT NULL, conversation TEXT NOT NULL,
            state TEXT NOT NULL, error TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (account, event_id))''')
        # 上次进程可能已发送，但未写回结果；重启后不盲目补发。
        db.execute("UPDATE events SET state='unknown' WHERE state='sending'")

    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(3)

        def respond(self, code, status):
            body = json.dumps({'status': status}).encode()
            self.send_response(code)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            self.respond(200 if self.path == '/health' else 404,
                         'ok' if self.path == '/health' else 'not_found')

        def do_POST(self):
            if self.path != '/wechat/events/' + c['callback_key']:
                self.respond(404, 'not_found')
                return
            try:
                size = int(self.headers.get('Content-Length', '0'))
                if not 0 < size <= 65536 or self.headers.get('Transfer-Encoding'):
                    self.respond(400, 'invalid_body_size')
                    return
                event = json.loads(self.rfile.read(size))
                if not isinstance(event, dict):
                    raise ValueError('object required')
                if (event.get('event') != 'message.received'
                        or event.get('account_wxid') != c['account_wxid']
                        or event.get('sender') == c['account_wxid']):
                    self.respond(200, 'ignored')
                    return
                event_id, conversation, sender = (event.get(k) for k in ('event_id', 'conversation', 'sender'))
                if not all(isinstance(v, str) and 0 < len(v) <= 1024 and '\0' not in v
                           for v in (event_id, conversation, sender)):
                    raise ValueError('missing event fields')
                with closing(sqlite3.connect(c['database'])) as db, db:
                    inserted = db.execute('''INSERT OR IGNORE INTO events
                        (account,event_id,conversation,state) VALUES (?,?,?,'queued')''',
                        (c['account_wxid'], event_id, conversation)).rowcount
                self.respond(200, 'queued' if inserted else 'duplicate')
            except (ValueError, UnicodeError):
                self.respond(400, 'invalid_event')
            except sqlite3.Error:
                self.respond(503, 'storage_unavailable')

        def log_message(self, *_):
            pass  # callback_key 在URL里，不记录带密钥的访问路径。

    return ThreadingHTTPServer((c['host'], c['port']), Handler)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def reply_one(c):
    with closing(sqlite3.connect(c['database'])) as db, db:
        db.execute('BEGIN IMMEDIATE')
        row = db.execute("SELECT event_id,conversation FROM events WHERE account=? AND state='queued' ORDER BY rowid LIMIT 1",
                         (c['account_wxid'],)).fetchone()
        if row is None:
            return False
        event_id, conversation = row
        db.execute("UPDATE events SET state='sending' WHERE account=? AND event_id=?",
                   (c['account_wxid'], event_id))
    request = urllib.request.Request(c['base_url'] + '/SendTextMsg',
        data=json.dumps({'wxidorgid': conversation, 'msg': '你好'}, ensure_ascii=False).encode(),
        headers={'Authorization': 'Bearer ' + c['token'], 'Content-Type': 'application/json; charset=utf-8'})
    state, error = 'unknown', ''
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
        with opener.open(request, timeout=5) as response:
            result = json.loads(response.read(65536))
        if isinstance(result, dict) and result.get('ret') == 0:
            state = 'submitted'
        else:
            state, error = 'failed', 'API未返回ret=0'
    except urllib.error.HTTPError as exc:
        state, error = 'failed', f'HTTP {exc.code}'
        exc.close()
    except (OSError, ValueError):
        error = '发送结果未知，请核对消息记录，未自动重试'
    with closing(sqlite3.connect(c['database'])) as db, db:
        db.execute('UPDATE events SET state=?,error=? WHERE account=? AND event_id=?',
                   (state, error, c['account_wxid'], event_id))
    logging.info('reply_state=%s %s', state, error)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', default='config.ini')
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s')
    c = load_config(args.config)
    server = create_server(c)
    stop = threading.Event()

    def worker():
        while not stop.is_set():
            try:
                worked = reply_one(c)
            except sqlite3.Error:
                logging.error('回调数据库访问失败，暂停处理')
                worked = False
            if not worked:
                stop.wait(0.25)

    thread = threading.Thread(target=worker, daemon=True)
    thread.start()
    logging.info('回调监听 %s:%s；GET /health 检查服务', c['host'], server.server_port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        server.server_close()
        thread.join(timeout=6)


if __name__ == '__main__':
    main()
