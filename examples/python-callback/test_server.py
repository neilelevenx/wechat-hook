"""本地 HTTP 集成测试；不会连接微信。python -m unittest -v"""
from contextlib import closing
import importlib
import json
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class CallbackTest(unittest.TestCase):
    def setUp(self):
        self.assertTrue(Path(__file__).with_name('server.py').exists(), '回调服务尚未实现')
        self.app = importlib.import_module('server')
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.sent = []
        self.api_status = 200
        test = self

        class API(BaseHTTPRequestHandler):
            def do_POST(self):
                test.sent.append((self.path, self.headers['Authorization'],
                                  json.loads(self.rfile.read(int(self.headers['Content-Length'])))))
                self.send_response(test.api_status)
                self.end_headers()
                self.wfile.write(b'{"ret":0,"retmsg":"success"}')

            def log_message(self, *_):
                pass

        self.api = ThreadingHTTPServer(('127.0.0.1', 0), API)
        self.config = {'host': '127.0.0.1', 'port': 0, 'callback_key': 'test-key',
                       'base_url': f'http://127.0.0.1:{self.api.server_port}',
                       'token': 'test-token', 'account_wxid': 'wxid_self',
                       'database': str(Path(self.temp.name) / 'events.sqlite3')}
        self.http = self.app.create_server(self.config)
        for server in (self.api, self.http):
            threading.Thread(target=server.serve_forever, daemon=True).start()
            self.addCleanup(server.server_close)
            self.addCleanup(server.shutdown)
        self.url = f'http://127.0.0.1:{self.http.server_port}'

    def post(self, event, path='/wechat/events/test-key'):
        req = urllib.request.Request(self.url + path, json.dumps(event).encode(),
                                     {'Content-Type': 'application/json'})
        try:
            response = urllib.request.urlopen(req, timeout=2)
        except urllib.error.HTTPError as exc:
            response = exc
        with response:
            return response.status, json.load(response)

    def event(self, **changes):
        result = {'schema': 1, 'event': 'message.received', 'event_id': 'msg-1',
                  'account_wxid': 'wxid_self', 'conversation': 'wxid_friend',
                  'sender': 'wxid_friend', 'receiver': 'wxid_self', 'is_group': False,
                  'message_type': 1, 'content': '测试', 'raw_content': '测试',
                  'native_id': '1234567890123456789', 'local_id': 1,
                  'created_at': 1797290000, 'source': 'native-message-db-batch'}
        result.update(changes)
        return result

    def test_persist_ack_reply_and_restart_deduplication(self):
        self.assertEqual(self.post(self.event())[0], 200)
        self.assertEqual(self.sent, [])  # 确认回调接收不依赖慢速发送接口。
        self.assertTrue(self.app.reply_one(self.config))
        self.assertEqual(self.sent, [('/SendTextMsg', 'Bearer test-token',
                                     {'wxidorgid': 'wxid_friend', 'msg': '你好'})])
        restarted = self.app.create_server(self.config)
        restarted.server_close()
        self.assertEqual(self.post(self.event())[1]['status'], 'duplicate')
        self.assertFalse(self.app.reply_one(self.config))
        self.assertEqual(len(self.sent), 1)

    def test_group_routing_and_skip_notifications_self_and_wrong_account(self):
        for changes in ({'event': 'notification.received'}, {'sender': 'wxid_self'},
                        {'account_wxid': 'wxid_other'}):
            self.assertEqual(self.post(self.event(**changes))[1]['status'], 'ignored')
        self.assertEqual(self.post(self.event(), '/wechat/events/wrong')[0], 404)
        self.assertEqual(self.post([])[0], 400)
        self.assertFalse(self.app.reply_one(self.config))
        self.post(self.event(is_group=True, conversation='123@chatroom', message_type=3))
        self.app.reply_one(self.config)
        self.assertEqual(self.sent[0][2], {'wxidorgid': '123@chatroom', 'msg': '你好'})

    def test_failed_or_interrupted_send_is_not_retried(self):
        self.api_status = 503
        self.post(self.event())
        self.app.reply_one(self.config)
        self.post(self.event())
        self.assertFalse(self.app.reply_one(self.config))
        self.assertEqual(len(self.sent), 1)
        self.post(self.event(event_id='interrupted'))
        with closing(sqlite3.connect(self.config['database'])) as db, db:
            db.execute("UPDATE events SET state='sending' WHERE event_id='interrupted'")
        restarted = self.app.create_server(self.config)
        restarted.server_close()
        self.assertFalse(self.app.reply_one(self.config))
        with closing(sqlite3.connect(self.config['database'])) as db, db:
            self.assertEqual(db.execute("SELECT state FROM events WHERE event_id='interrupted'").fetchone()[0], 'unknown')

    def test_documented_cli_starts_and_worker_replies(self):
        config = Path(self.temp.name) / 'config.ini'
        # 由操作系统分配端口，避免连接任何真实微信服务。
        config.write_text('[callback]\n' + '\n'.join(f'{k}={v}' for k, v in self.config.items()
                          if k != 'database') + '\ndatabase=cli.sqlite3\n', encoding='utf-8')
        process = subprocess.Popen([sys.executable, str(Path(__file__).with_name('server.py')),
                                    '--config', str(config)], stderr=subprocess.PIPE)
        def cleanup():
            process.terminate()
            process.communicate(timeout=8)
        self.addCleanup(cleanup)
        # 端口0分配的真实端口从服务启动日志取得，不扫描或访问外部地址。
        line = process.stderr.readline().decode()
        self.assertIn('127.0.0.1:', line)
        port = int(line.split('127.0.0.1:')[1].split('；')[0])
        self.url = f'http://127.0.0.1:{port}'
        self.assertEqual(self.post(self.event())[0], 200)
        deadline = time.monotonic() + 3
        while not self.sent and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertEqual(self.sent[0][2], {'wxidorgid': 'wxid_friend', 'msg': '你好'})


if __name__ == '__main__':
    unittest.main()
