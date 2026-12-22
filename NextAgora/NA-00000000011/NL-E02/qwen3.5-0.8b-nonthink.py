"""Separate controlled follow-up; never modifies original NL-E02 files."""
import json,pathlib,time,urllib.request,shutil
root=pathlib.Path(__file__).resolve().parent
original=[json.loads(line) for line in (root/'qwen3.5-9b-results.jsonl').read_text().splitlines()]
assert len(original)==26 and all(x['model']=='qwen3.5:9b' for x in original)
def call(path,body=None,timeout=900):
    req=urllib.request.Request('http://127.0.0.1:11485'+path,data=json.dumps(body,ensure_ascii=False).encode() if body else None,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=timeout) as r:return json.load(r)
tag=call('/api/tags')
target='qwen3.5:0.8b'
model=next(x for x in tag['models'] if x['name']==target)
assert model.get('digest') and model.get('size',0)>0
show=call('/api/show',{'model':target})
thinking=show.get('thinking')
meta={'model':model,'version':call('/api/version'),'thinking':thinking,'capabilities':show.get('capabilities'),'condition':'think false; rest identical to NL-E02 first pass','reference':'https://docs.ollama.com/capabilities/thinking','original_cases':len(original)}
(root/'qwen3.5-0.8b-nonthink-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print('metadata',json.dumps({'version':meta['version'],'thinking':thinking,'capabilities':meta['capabilities']}),flush=True)
if not isinstance(thinking,dict) or False not in thinking.get('values',[]):
    raise SystemExit('Model reports no explicit false option; no inference run.')
out=root/'qwen3.5-0.8b-nonthink-results.jsonl'
assert not out.exists()
for i,x in enumerate(original,1):
    if shutil.disk_usage(root).free<30*1024**3:
        print('Disk floor reached, stopped before',x['case'],flush=True);break
    st=time.monotonic()
    rec={k:x[k] for k in ('case','prompt','expected')}
    rec['model']=target
    rec['condition']='think=false'
    try:
        data=call('/api/chat',{'model':target,'messages':[{'role':'user','content':x['prompt']}],'think':False,'stream':False,'keep_alive':'5m','options':{'temperature':0,'seed':42,'num_ctx':2048,'num_predict':512,'num_thread':6}})
        msg=data.get('message',{})
        rec.update(answer=msg.get('content',''),seconds=round(time.monotonic()-st,3),done_reason=data.get('done_reason'),metrics={k:data.get(k) for k in ['total_duration','load_duration','prompt_eval_count','prompt_eval_duration','eval_count','eval_duration']},review='pending')
    except Exception as ex:
        rec.update(error=type(ex).__name__,seconds=round(time.monotonic()-st,3),review='not evaluated')
    with out.open('a') as f:f.write(json.dumps(rec,ensure_ascii=False)+'\n')
    print(x['case'],rec.get('done_reason','error'),rec['seconds'],'final_chars',len(rec.get('answer','')),flush=True)
call('/api/generate',{'model':target,'keep_alive':0})
