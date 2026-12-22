"""NextLanguage: memory-only text translation; no request content logging."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import re
import threading
from pathlib import Path

ALIASES = {"zh-cn": "zh", "zh-hans": "zh", "kmr": "ku", "kmr-latn": "ku"}
MAX_BYTES = 65536
MAX_INPUT_TOKENS = 512
MAX_OUTPUT_TOKENS = 512

class RequestError(Exception):
    pass

class TranslationEngine:
    def __init__(self, model_dir):
        import torch
        from transformers import T5ForConditionalGeneration, T5Tokenizer
        torch.set_num_threads(int(os.environ.get('TORCH_THREADS', '6')))
        torch.set_num_interop_threads(1)
        self.torch = torch
        self.tokenizer = T5Tokenizer.from_pretrained(str(model_dir), local_files_only=True)
        self.model = T5ForConditionalGeneration.from_pretrained(str(model_dir), local_files_only=True, use_safetensors=True, dtype=torch.float32).eval()
        self.tokens = self.tokenizer.get_vocab()
        self.lock = threading.Lock()
        self.model_id = 'google/madlad400-3b-mt'

    def language(self, value):
        if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z]{2,3}(?:[-_][A-Za-z]{2,8})?', value):
            raise RequestError('invalid_language_code')
        normalized = value.lower().replace('_', '-')
        code = ALIASES.get(normalized, normalized)
        if f'<2{code}>' not in self.tokens:
            raise RequestError('unsupported_language_code')
        return code

    def translate(self, source_language, target_language, text):
        source = self.language(source_language)
        target = self.language(target_language)
        if not isinstance(text, str) or not text.strip():
            raise RequestError('text_required')
        if len(text) > 16000:
            raise RequestError('text_too_long')
        # Reject embedded control tags, so user text cannot switch target language.
        if re.search(r'<2[a-zA-Z_-]+>', text):
            raise RequestError('reserved_translation_token')
        if source == target:
            return text
        with self.lock, self.torch.inference_mode():
            inputs = self.tokenizer(f'<2{target}> {text}', return_tensors='pt', truncation=False)
            if inputs.input_ids.shape[-1] > MAX_INPUT_TOKENS:
                raise RequestError('input_token_limit')
            output = self.model.generate(**inputs, do_sample=False, num_beams=4, max_new_tokens=MAX_OUTPUT_TOKENS, early_stopping=True)
            if output[0, -1].item() != self.model.config.eos_token_id:
                raise RequestError('output_token_limit')
            result = self.tokenizer.decode(output[0], skip_special_tokens=True).strip()
        if not result:
            raise RequestError('empty_translation')
        return result


def handler_for(engine):
    class Handler(BaseHTTPRequestHandler):
        server_version = 'NextLanguage/0.1'
        def log_message(self, format, *args):
            return  # No text, paths, requester identifiers, or raw exception logs.
        def send_json(self, status, body):
            data = json.dumps(body, ensure_ascii=False).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        def do_GET(self):
            if self.path == '/health':
                self.send_json(200, {'status':'ready', 'model':engine.model_id})
            else:
                self.send_json(404, {'error':'not_found'})
        def do_POST(self):
            if self.path != '/translate':
                self.send_json(404, {'error':'not_found'}); return
            try:
                if self.headers.get_content_type() != 'application/json':
                    self.send_json(415, {'error':'json_required'}); return
                size = int(self.headers.get('Content-Length', '0'))
                if not 0 < size <= MAX_BYTES:
                    self.send_json(413, {'error':'body_size_limit'}); return
                data = json.loads(self.rfile.read(size))
                if not isinstance(data, dict) or set(data) != {'source_language','target_language','text'}:
                    raise RequestError('invalid_request_fields')
                result = engine.translate(**data)
                self.send_json(200, {'translation':result})
            except RequestError as e:
                self.send_json(422, {'error':str(e)})
            except (ValueError, TypeError, UnicodeDecodeError):
                self.send_json(400, {'error':'invalid_json'})
            except Exception:
                self.send_json(500, {'error':'translation_failed'})
    return Handler

if __name__ == '__main__':
    engine = TranslationEngine(Path(os.environ['MODEL_DIR']))
    print('NextLanguage model loaded; no request-content logging.', flush=True)
    HTTPServer(('0.0.0.0', 8080), handler_for(engine)).serve_forever()
