import hashlib,json,pathlib,collections,sys
import pysd
from pysd.translators.vensim.vensim_file import VensimFile
from pysd.translators.xmile.xmile_file import XmileFile
from xml.etree import ElementTree as ET
from matcher import analyze,pack,norm
root=pathlib.Path(__file__).parent
out=root/'evidence';out.mkdir(exist_ok=True)
def write(name,obj):(out/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def key(x):return tuple(norm(s) for s in x[:3])
def execute(items,batch):
    rows=[]
    for item in items:
        row={k:v for k,v in item.items() if k!='reference'};rows.append(row)
        row['suite']='ingestion' if item['id'] in ('D07','S02','S04') else ('technical' if item['category']=='technical_control' else 'published')
        p=pathlib.Path(item['source'])/item['path'];data=p.read_bytes()
        sha=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        assert sha==item['blob'],(p,sha,item['blob'])
        row['sha256']=hashlib.sha256(data).hexdigest()
        dest=out/'originals'/item['source']/item['path'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
        try:
            front=VensimFile(p) if p.suffix.lower()=='.mdl' else XmileFile(p)
            front.parse();am=front.get_abstract_model();row['frontend']='ok';write(item['id']+'_amr.json',pack(am))
        except Exception as e:row.setdefault('frontend','abort');row['error']=str(e)[:400];continue
        if p.suffix.lower()!='.mdl':
            try:xml=ET.parse(p).getroot()
            except ET.ParseError as e:row['matcher']='blocked_invalid_xml';row['error']=str(e);continue
            tags=[n.tag.rsplit('}',1)[-1] for n in xml.iter()]
            if tags.count('model')>1 or 'module' in tags:row['matcher']='blocked_modules';continue
        try:
            r=analyze(am);row['matcher']='ok';write(item['id']+'_result.json',r)
            row['native']=dict(collections.Counter(n['kind'] for n in r['native']))
            row['balances']=len(r['balances']);row['indexed_balances']=sum(bool(b['indices']) for b in r['balances'])
            row['abstentions']=r['abstentions'];row['drain_status']=dict(collections.Counter(x['status'] for x in r['drains_all']))
            row['matches']=r['matches']
            for label in ('P01','local_drain'):
                ref=item['reference'][label]
                if ref is None or row['suite']=='ingestion':continue
                exp={key(x) for x in ref};actual={key(x['roles']) for x in r['matches'] if x['pattern']==label and not x['indices']}
                row[label]={'expected':len(exp),'tp':len(exp&actual),'fp':len(actual-exp),'fn':len(exp-actual),'missing':[list(x) for x in sorted(exp-actual)],'unexpected':[list(x) for x in sorted(actual-exp)]}
            if 'native_expected' in item:row['native_control_pass']=row['native']==item['native_expected']
        except Exception as e:row['matcher']='abort';row['error']=str(e)[:400]
    summary={'batch':batch,'pysd':pysd.__version__,'matcher_sha256':hashlib.sha256((root/'matcher.py').read_bytes()).hexdigest(),'rows':rows}
    for suite in ('published','technical','ingestion'):
        ss=[r for r in rows if r['suite']==suite]
        a={'files':len(ss),'frontend_ok':sum(r.get('frontend')=='ok' for r in ss),'matcher_ok':sum(r.get('matcher')=='ok' for r in ss)}
        for label in ('P01','local_drain'):
            sc=[r[label] for r in ss if label in r]
            a[label]={k:sum(x[k] for x in sc) for k in ('expected','tp','fp','fn')}
            ids={r['id'] for r in ss}
            a[label]['pipeline_expected']=sum(len(x['reference'][label] or []) for x in items if x['id'] in ids)
        summary[suite]=a
    write(batch+'_summary.json',summary);print('SUMMARY '+json.dumps(summary,ensure_ascii=False),flush=True)
execute(json.loads((root/'regression.json').read_text()),'regression')
execute(json.loads((root/'transfer.json').read_text()),'transfer')
