import base64,gzip,hashlib,json,pathlib,sys,importlib.util,dataclasses,collections,traceback,re,subprocess,math,numbers
import pysd
from pysd.translators.vensim.vensim_file import VensimFile
from pysd.translators.xmile.xmile_file import XmileFile
from xml.etree import ElementTree as ET
root=pathlib.Path(__file__).parent
out=root/'evidence';out.mkdir(exist_ok=True)
v03=gzip.decompress(base64.b64decode((root/'matcher_v03.py.gz.b64').read_text()))
assert hashlib.sha256(v03).hexdigest()=='e4c873978cff135523a0c68106b725b0ee17254fe0ef3988e3a50295b9b98f4c'
(out/'matcher_v03.py').write_bytes(v03)
spec=importlib.util.spec_from_file_location('matcher_v03',out/'matcher_v03.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def norm(s):return re.sub(r'\s+','_',s.strip().strip('"').lower())
def pack(x):
    if dataclasses.is_dataclass(x):return {'__class__':type(x).__name__,**{f.name:pack(getattr(x,f.name)) for f in dataclasses.fields(x)}}
    if isinstance(x,pathlib.Path):return str(x)
    if isinstance(x,dict):return {str(k):pack(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [pack(v) for v in x]
    if hasattr(x,'tolist'):return pack(x.tolist())
    if isinstance(x,float) and not math.isfinite(x):return str(x)
    if x is None or isinstance(x,(str,int,float,bool)):return x
    raise TypeError('unserialized AST field '+type(x).__name__)
def write(name,obj):(out/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def kind(x):return type(x).__name__
def project(am):
    if len(am.sections)!=1:raise ValueError('multiple_sections')
    sec=am.sections[0]
    if sec.subscripts:raise ValueError('subscript_ranges')
    elements=sec.elements
    names={norm(e.name):e.name.strip().strip('"') for e in elements}
    if len(names)!=len(elements):raise ValueError('ambiguous_names')
    def emit(a):
        if isinstance(a,numbers.Real) and not isinstance(a,bool):return str(a)
        k=kind(a)
        if k=='ReferenceStructure':
            if a.subscripts and a.subscripts.subscripts:raise ValueError('subscript_reference')
            return names.get(norm(a.reference),a.reference)
        if k=='ArithmeticStructure':
            args=list(map(emit,a.arguments)); ops=list(a.operators)
            if ops==['negative'] and len(args)==1:return '(-'+args[0]+')'
            if len(args)!=len(ops)+1 or any(o not in ['+','-','*','/','^'] for o in ops):raise ValueError('arithmetic_ops '+str(ops))
            result=args[0]
            for op,arg in zip(ops,args[1:]):result='('+result+op+arg+')'
            return result
        if k=='CallStructure':
            key=norm(a.function.reference)
            f={'step':'STEP','min':'MIN','max':'MAX'}.get(key,names.get(key,key))
            return f+'('+','.join(map(emit,a.arguments))+')'
        if k=='IntegStructure':
            if a.non_negative:raise ValueError('nonnegative_stock_semantics')
            return 'INTEG('+emit(a.flow)+','+emit(a.initial)+')'
        raise ValueError('unsupported_ast '+k)
    raw={};controls={}; errors=[]
    for e in elements:
        n=e.name.strip().strip('"'); unit=e.units or ''
        try:
            if len(e.components)!=1:raise ValueError('multiple_components')
            c=e.components[0]
            if any(c.subscripts):raise ValueError('subscript_component')
            a=c.ast
            if kind(a)=='LookupsStructure':
                # The old matcher only understands literal knots and no interpolation.
                if a.type not in ('interpolate','continuous'):raise ValueError('unsupported_lookup_type '+str(a.type))
                body='([(0,0)-(0,0)],'+','.join('('+str(x)+','+str(y)+')' for x,y in zip(a.x,a.y))+')'
                rec={'kind':'lookup','body':body,'units':unit}
            else:rec={'kind':'equation','body':emit(a),'units':unit}
            key=norm(n).upper().replace('_',' ')
            if key in m.CONTROL:controls[key]={'body':rec['body'],'units':unit}
            else:raw[n]=rec
        except Exception as e:errors.append({'element':n,'reason':str(e)})
    if errors:return None,errors
    return {'raw':raw,'controls':controls,'source':{}},[]
def astcounts(x,c):
    if isinstance(x,dict):
        if '__class__' in x:c[x['__class__']]+=1
        for v in x.values():astcounts(v,c)
    elif isinstance(x,list):
        for v in x:astcounts(v,c)
def key(t):return tuple(norm(x) for x in t[:3])
def scores(row,ref,matches):
    for label,pat in [('P01','P01'),('local_drain','P03')]:
        expected=ref[label]
        if expected is None:continue
        exp={key(x) for x in expected};actual={key(x['roles']) for x in matches if x['pattern']==pat}
        row[label]={'expected':len(exp),'tp':len(exp&actual),'fp':len(actual-exp),'fn':len(exp-actual),'missing':[list(x) for x in sorted(exp-actual)],'unexpected':[list(x) for x in sorted(actual-exp)]}
rows=[]
for item in json.loads((root/'corpus.json').read_text()):
    row={k:v for k,v in item.items() if k!='reference'};rows.append(row)
    p=pathlib.Path(item['source'])/item['path']; data=p.read_bytes()
    blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    assert blob==item['blob'],(p,blob,item['blob'])
    row['sha256']=hashlib.sha256(data).hexdigest()
    original=out/'originals'/item['source']/item['path'];original.parent.mkdir(parents=True,exist_ok=True);original.write_bytes(data)
    try:
        front=VensimFile(p) if p.suffix.lower()=='.mdl' else XmileFile(p)
        front.parse();am=front.get_abstract_model();row['frontend']='ok'
        ir=pack(am);write(item['id']+'_amr.json',ir);row['amr']='ok'
        c=collections.Counter();astcounts(ir,c);row['ast_types']=dict(c)
        row['sections']=len(am.sections);row['elements']=sum(len(s.elements) for s in am.sections)
    except Exception as e:
        row.setdefault('frontend','abort');row['error']=type(e).__name__+': '+str(e)[:400];continue
    if p.suffix.lower()!='.mdl':
        try:xml=ET.parse(p).getroot()
        except ET.ParseError as e:
            row['projection']='blocked_invalid_xml';row['xml_strict_error']=str(e);continue
        counts=collections.Counter(n.tag.rsplit('}',1)[-1] for n in xml.iter())
        row['xml_model_count']=counts['model'];row['xml_module_count']=counts['module']
        if counts['model']>1 or counts['module']>0:row['projection']='unsupported_module_semantics';continue
    try:inp,errs=project(am)
    except Exception as e:inp=None;errs=[{'reason':str(e)}]
    if inp is None:row['projection']='blocked';row['projection_errors']=errs;continue
    inp['source']={'path':item['path'],'blob_reported':blob};row['projection']='ok'
    write(item['id']+'_v03_input.json',inp)
    try:
        result=m.analyze(inp);row['matcher']='ok';write(item['id']+'_result.json',result);row['matches']=result['matches'];scores(row,item['reference'],result['matches'])
    except Exception as e:row['matcher']='abort';row['error']=type(e).__name__+': '+str(e)[:400]
summary={'pysd':pysd.__version__,'matcher_sha256':hashlib.sha256(v03).hexdigest(),'rows':rows}
for label in ['P01','local_drain']:
    sc=[r[label] for r in rows if label in r]
    summary[label+'_conditional']={k:sum(x[k] for x in sc) for k in ('expected','tp','fp','fn')}
    exp=sum(len(i['reference'][label]) for i in json.loads((root/'corpus.json').read_text()) if i['reference'][label] is not None)
    summary[label+'_pipeline_expected']=exp
write('summary.json',summary)
print(json.dumps(summary,ensure_ascii=False))
