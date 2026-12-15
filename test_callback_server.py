"""本地模拟回调测试，不连接微信：python -m unittest test_callback_server -v"""
import importlib
import json
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


class CallbackTest(unittest.TestCase):
    def test_receive_and_reply_without_config_file_or_database(self):
        self.assertTrue(Path(__file__).with_name('callback_server.py').exists(), '根目录单文件示例尚未实现')
        app = importlib.import_module('callback_server')
        sent = []

        class API(BaseHTTPRequestHandler):
            def do_POST(self):
                sent.append((self.path, self.headers.get('Authorization'),
                             json.loads(self.rfile.read(int(self.headers['Content-Length'])))))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"ret":0}')

            def log_message(self, *_):
                pass

        api = HTTPServer(('127.0.0.1', 0), API)
        server = app.create_server(f'http://127.0.0.1:{api.server_port}', 'test-token', ('127.0.0.1', 0))
        for s in (api, server):
            threading.Thread(target=s.serve_forever, daemon=True).start()
            self.addCleanup(s.server_close)
            self.addCleanup(s.shutdown)
        url = f'http://127.0.0.1:{server.server_port}/wechat/events'

        def post(data):
            req = urllib.request.Request(url, json.dumps(data).encode(), {'Content-Type': 'application/json'})
            try:
                r = urllib.request.urlopen(req, timeout=2)
            except urllib.error.HTTPError as exc:
                r = exc
            with r:
                return r.status

        event = {'event': 'message.received', 'event_id': '1', 'account_wxid': 'wxid_self',
                 'conversation': 'wxid_friend', 'sender': 'wxid_friend', 'message_type': 1, 'content': '测试'}
        self.assertEqual(post(event), 200)
        self.assertEqual(post(event), 200)
        self.assertEqual(post({**event, 'event_id': '2', 'conversation': '123@chatroom', 'is_group': True}), 200)
        self.assertEqual(post({**event, 'event_id': '3', 'sender': 'wxid_self'}), 200)
        self.assertEqual(post({**event, 'event_id': '4', 'event': 'notification.received'}), 200)
        self.assertEqual(post([]), 400)
        deadline = time.monotonic() + 3
        while len(sent) < 2 and time.monotonic() < deadline:
            time.sleep(.02)
        self.assertCountEqual(sent, [('/SendTextMsg', 'Bearer test-token', {'wxidorgid': 'wxid_friend', 'msg': '你好'}),
                                ('/SendTextMsg', 'Bearer test-token', {'wxidorgid': '123@chatroom', 'msg': '你好'})])


if __name__ == '__main__':
    unittest.main()
