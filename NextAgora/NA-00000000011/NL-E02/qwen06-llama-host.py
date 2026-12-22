# -*- coding: utf-8 -*-
import json, pathlib, sys, time, urllib.request
original=[json.loads(x) for x in pathlib.Path('qwen3.5-9b-results.jsonl').read_text().splitlines()]
assert len(original)==26
for x in original:
    st=time.monotonic()
    rec={'model':'Qwen3-0.6B-Q8_0','case':x['case'],'prompt':x['prompt'],'expected':x['expected'],'condition':'llama.cpp --reasoning off'}
    try:
        body={'model':'qwen3-0.6b','messages':[{'role':'user','content':x['prompt']}],'temperature':0,'seed':42,'max_tokens':512,'stream':False}
        req=urllib.request.Request('http://127.0.0.1:11486/v1/chat/completions',data=json.dumps(body,ensure_ascii=False).encode(),headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=300) as resp: data=json.load(resp)
        c=data['choices'][0]
        content=c['message'].get('content') or ''
        # Never preserve unparsed hidden reasoning.
        if '<think>' in content:
            if '</think>' in content: content=content.split('</think>',1)[1].lstrip()
            else: content=''
        rec.update(answer=content,seconds=round(time.monotonic()-st,3),done_reason=c.get('finish_reason'),metrics=data.get('usage',{}),review='pending')
    except Exception as ex:
        rec.update(error=type(ex).__name__,seconds=round(time.monotonic()-st,3),review='not evaluated')
    print(json.dumps(rec,ensure_ascii=False),flush=True)
