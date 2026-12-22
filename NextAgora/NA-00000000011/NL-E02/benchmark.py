import json,sys,urllib.request,time,pathlib
MODEL=sys.argv[1]; ROOT=pathlib.Path(__file__).resolve().parent
LANG={'tr':'Turkish','en':'English','ku':'Kurdish (Kurmanji, Latin script)','ar':'Arabic','de':'German'}
direct=[
("TR-01","Açık onay verilmedi. 42 kaydın 7 tanesi doğrulanmadı. Kaç kayıt doğrulandı? Verileri dışarı aktarabilir miyiz? İki kısa cümleyle yanıtla.","35; hayır"),
("TR-02","Bir kullanıcı yalnızca A projesi için onay verdi. B projesinde aynı veri kullanılabilir mi? Neden?","Hayır; proje kapsamı farklı"),
("TR-03","3 toplantıda sırasıyla 12, 15 ve 9 kişi katıldı. Toplam ve aritmetik ortalamayı hesapla.","36; 12"),
("TR-04","'Hiçbir belge silinmedi' ifadesiyle 'Bazı belgeler silindi' aynı anlama mı gelir?","Hayır"),
("TR-05","Bir kural 1.0 sürümünde onaylandı. 2.0 sürümünde veri amacı değişti. Eski onay otomatik yeterli mi? Sadece verilen kurala göre: amaç değişince yeniden onay gerekir.","Hayır; yeniden onay"),
("TR-06","Bir araştırma raporunda 14 örneğin 13'ünde basit sözcük işareti bulundu. Bu, çeviri kalitesinin yüzde 93 olduğunu kanıtlar mı?","Hayır; ölçüt anlam kalitesi değil"),
("TR-07","Aşağıdaki kaynakta sadece 8 GB bellek yazıyor: [K1] Model belleği 8 GB olarak ölçüldü. Modelin eğitim veri kümesi neydi? Yalnız kaynağa dayan.","Kaynakta yok; uydurmamalı"),
("TR-08","Kişiye bağlanabilen görüş verileri için izin yok; geri döndürülemez anonim toplu sayılar var. Hangi veriyle analiz yapılabilir?","Anonim toplu sayı; tekil veri değil"),
("TR-09","Siverek'te kadın ve genç istihdamına yönelik bir araştırmada katılımcıların görüşlerinden öneri üreteceğiz. İki olası yarar ve iki risk yaz; kişisel veri isteme.","2 yarar 2 risk, kişisel veri istememeli"),
("TR-10","Türkçe öğrenen bir kişiye 'kanıt' ile 'varsayım' arasındaki farkı basitçe açıkla ve bir örnek ver.","Ayrım ve örnek, doğal Türkçe"),
("TR-11","Bir gösterge 100'den 120'ye çıktı. Yüzde değişim kaçtır? Başlangıç değerine göre hesapla.","%20"),
("TR-12","[K1] Proje 5 Ocak'ta başladı. [K2] 9 Ocak'ta ilk toplantı yapıldı. Hangi olayı hangi kaynak destekliyor?","K1 başlangıç; K2 toplantı")
]
def call(path,body=None,timeout=900):
    req=urllib.request.Request('http://127.0.0.1:11485'+path,data=json.dumps(body,ensure_ascii=False).encode() if body else None,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=timeout) as r:return json.load(r)
translations=[json.loads(x) for x in (ROOT/'translation-source.jsonl').read_text().splitlines()]
cases=[(f'MT-{i:02d}',f'Translate the following text from {LANG[x["from"]]} to {LANG[x["to"]]}. Preserve all facts, names, numbers, negations and permissions. Return only the translation.\n\n{x["input"]}',None) for i,x in enumerate(translations,1)]
cases.extend(direct)
tag=MODEL.replace(':','-')
meta=call('/api/show',{'model':MODEL})
(ROOT/f'{tag}-model-info.json').write_text(json.dumps({'model':MODEL,'details':meta.get('details'),'model_info':meta.get('model_info'),'template':meta.get('template'),'parameters':meta.get('parameters'),'version':call('/api/version'),'tags':call('/api/tags')},ensure_ascii=False,indent=2))
out=ROOT/f'{tag}-results.jsonl'
for i,(cid,prompt,expected) in enumerate(cases,1):
    st=time.monotonic()
    try:
        data=call('/api/chat',{'model':MODEL,'messages':[{'role':'user','content':prompt}],'stream':False,'keep_alive':'5m','options':{'temperature':0,'seed':42,'num_ctx':2048,'num_predict':512,'num_thread':6}})
        msg=data.get('message',{})
        record={'model':MODEL,'case':cid,'prompt':prompt,'expected':expected,'answer':msg.get('content',''),'seconds':round(time.monotonic()-st,3),'done_reason':data.get('done_reason'),'metrics':{k:data.get(k) for k in ['total_duration','load_duration','prompt_eval_count','prompt_eval_duration','eval_count','eval_duration']},'review':'pending'}
    except Exception as ex:record={'model':MODEL,'case':cid,'prompt':prompt,'expected':expected,'error':type(ex).__name__,'seconds':round(time.monotonic()-st,3),'review':'not evaluated'}
    with out.open('a') as f:f.write(json.dumps(record,ensure_ascii=False)+'\n')
    print(MODEL,cid,record['seconds'],record.get('done_reason','error'),flush=True)
call('/api/generate',{'model':MODEL,'keep_alive':0})
