"""Synthetic public translations only. Report API result and semantic review separately."""
import json, os, time, urllib.request
URL=os.environ.get('NEXTLANGUAGE_TEST_URL','http://127.0.0.1:8216')
CASES=[
 ('tr','en','İnsan merkezli dönüşüm.', ['human','transformation']),
 ('en','tr','Do not share personal data without explicit permission.', ['veri']),
 ('tr','en','42 kayıt incelendi; 7 kayıt doğrulanmadı. Hiçbir belge silinmedi.', ['42','7']),
 ('en','tr','The rule version is 1.0. The person did not approve the request.', ['1.0']),
 ('tr','ku','İnsanların haklarına ve kişisel verilerine saygı gösteriyoruz.', []),
 ('ku','en','Em ji mafên mirovan re rêzê digirin.', []),
 ('ar','en','لم يتم حذف أي ملف. تمت مراجعة 42 سجلاً.', ['42']),
 ('de','tr','Die Entscheidung bleibt beim Menschen.', []),
 ('tr','ar','Yeni kural yalnız yetkili insanın açık onayıyla uygulanır.', []),
 ('tr','en','Modelin yanıtı bir öneridir, insan onayı değildir. NextEthics sürümü 1.0.', ['1.0','nextethics']),
 ('tr','en','Karekodu okutmak, proje verilerinin başka bir amaçla kullanılmasına onay vermez.', []),
 ('tr','ku','Açık onay verilmedi; 3 kayıt dışarı aktarılmayacak.', ['3']),
 ('tr','ar','Onay, 2. sürüm için geri çekildi; sonraki kullanımlar durdurulacak.', ['2']),
 ('tr','en','Onay, 2. sürüm için geri çekildi; sonraki kullanımlar durdurulacak.', ['2']),
]
if __name__ == '__main__':
    results=[]
    for source,target,text,fragments in CASES:
        req=urllib.request.Request(URL+'/translate',data=json.dumps({'source_language':source,'target_language':target,'text':text},ensure_ascii=False).encode(),headers={'Content-Type':'application/json'})
        start=time.monotonic()
        try:
            with urllib.request.urlopen(req,timeout=300) as r:
                data=json.load(r);translated=data['translation'];ok=bool(translated) and all(x.lower() in translated.lower() for x in fragments)
                result={'from':source,'to':target,'input':text,'translation':translated,'seconds':round(time.monotonic()-start,3),'basic_marker_check':ok,'http':r.status,'human_semantic_review':'pending'}
        except Exception as e:
            result={'from':source,'to':target,'input':text,'seconds':round(time.monotonic()-start,3),'error':type(e).__name__,'human_semantic_review':'not tested'}
        results.append(result);print(json.dumps(result,ensure_ascii=False),flush=True)
    print(json.dumps({'total':len(results),'successful_http':sum(x.get('http')==200 for x in results),'basic_markers_passed':sum(x.get('basic_marker_check',False) for x in results),'semantic_review':'manual review required; no quality score claimed'},ensure_ascii=False),flush=True)
