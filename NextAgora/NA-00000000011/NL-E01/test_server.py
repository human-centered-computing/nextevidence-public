import contextlib
import io
import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import HTTPServer
from server import RequestError, handler_for

class Fake:
    model_id = 'synthetic-protocol-test'
    def translate(self, source_language, target_language, text):
        if source_language not in ('tr','en','ku') or target_language not in ('tr','en','ku'):
            raise RequestError('unsupported_language_code')
        return 'Human-centered transformation' if target_language == 'en' else text

class APITest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.http = HTTPServer(('127.0.0.1',0),handler_for(Fake()))
        cls.thread=threading.Thread(target=cls.http.serve_forever,daemon=True);cls.thread.start()
        cls.url='http://127.0.0.1:'+str(cls.http.server_port)
    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown();cls.http.server_close();cls.thread.join()
    def invoke(self, payload, path='/translate', ctype='application/json'):
        req=urllib.request.Request(self.url+path,data=json.dumps(payload,ensure_ascii=False).encode(),headers={'Content-Type':ctype})
        try:
            with urllib.request.urlopen(req) as r: return r.status,json.load(r)
        except urllib.error.HTTPError as e: return e.code,json.load(e)
    def test_translation_contract(self):
        self.assertEqual(self.invoke({'source_language':'tr','target_language':'en','text':'İnsan merkezli dönüşüm'}),(200,{'translation':'Human-centered transformation'}))
    def test_missing_field(self):
        self.assertEqual(self.invoke({'source_language':'tr','text':'sample'})[0],422)
    def test_unknown_field(self):
        self.assertEqual(self.invoke({'source_language':'tr','target_language':'en','text':'sample','save':True})[0],422)
    def test_unknown_language(self):
        self.assertEqual(self.invoke({'source_language':'tr','target_language':'xx','text':'sample'})[0],422)
    def test_wrong_path(self):
        self.assertEqual(self.invoke({},'/store')[0],404)
    def test_content_type(self):
        self.assertEqual(self.invoke({},ctype='text/plain')[0],415)
    def test_no_request_logs(self):
        with contextlib.redirect_stderr(io.StringIO()) as logs:
            self.invoke({'source_language':'tr','target_language':'en','text':'SYNTHETIC SECRET TEST'})
        self.assertEqual(logs.getvalue(),'')

if __name__=='__main__': unittest.main()
