import dataclasses, math, numbers, re
import sympy as sp

def norm(s): return re.sub(r'\s+','_',s.strip().strip('"').lower())
def kind(x): return type(x).__name__
def pack(x):
    if dataclasses.is_dataclass(x): return {'__class__':kind(x),**{f.name:pack(getattr(x,f.name)) for f in dataclasses.fields(x)}}
    if isinstance(x,dict): return {str(k):pack(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [pack(v) for v in x]
    if hasattr(x,'tolist'): return pack(x.tolist())
    if isinstance(x,float) and not math.isfinite(x): return str(x)
    if x is None or isinstance(x,(str,int,float,bool)):return x
    return str(x)
def walk(x):
    yield x
    if dataclasses.is_dataclass(x):
        for f in dataclasses.fields(x):yield from walk(getattr(x,f.name))
    elif isinstance(x,(list,tuple)):
        for y in x:yield from walk(y)
def indices(ref):
    return tuple(norm(x) for x in ref.subscripts.subscripts) if ref.subscripts else ()
def refkey(a):
    if kind(a)!='ReferenceStructure':raise ValueError('not_named_flow')
    return norm(a.reference),indices(a)
def terms(a,sign=1):
    if kind(a)=='ReferenceStructure':return [(sign,*refkey(a))]
    if kind(a)=='ArithmeticStructure':
        ops=list(a.operators);args=list(a.arguments)
        if ops==['negative']:return terms(args[0],-sign)
        if len(args)==len(ops)+1 and all(o in ('+','-') for o in ops):
            return terms(args[0],sign)+[z for op,arg in zip(ops,args[1:]) for z in terms(arg,sign if op=='+' else -sign)]
    raise ValueError('balance_not_sum_of_named_flows')
def analyze(am):
    result={'balances':[],'matches':[],'drains_all':[],'native':[],'abstentions':[],'units':'not_verified','sections':len(am.sections)}
    if len(am.sections)!=1:
        result['abstentions'].append({'reason':'multi_section_not_resolved'});return result
    sec=am.sections[0]; elements={norm(e.name):e for e in sec.elements}
    if len(elements)!=len(sec.elements):raise ValueError('ambiguous_normalized_names')
    sym={k:sp.Symbol(k,real=True) for k in elements}; t=sp.Symbol('__time__',real=True)
    ast={k:e.components[0].ast for k,e in elements.items() if len(e.components)==1}
    state={k for k,a in ast.items() if kind(a)=='IntegStructure'}
    params={sym[k]:sp.Rational(str(a)) for k,a in ast.items() if isinstance(a,numbers.Real) and not isinstance(a,bool) and not any(elements[k].components[0].subscripts)}
    # Clock controls cannot be treated as physical constant parameters.
    for k in ('time','time_step','initial_time','final_time','saveper'):
        if k in sym:params.pop(sym[k],None)
    for k,e in elements.items():
        for c in e.components:
            for n in walk(c.ast):
                typ=kind(n)
                if typ in ('DelayStructure','DelayFixedStructure','SmoothStructure'):
                    result['native'].append({'element':e.name,'kind':typ,'semantics':{'DelayStructure':'exponential_material_delay','DelayFixedStructure':'fixed_delay','SmoothStructure':'information_smoothing'}[typ],'ast':pack(n),'status':'native_form_recognized_not_equivalence_verified'})
    def emit(a,stack,domains):
        typ=kind(a)
        if isinstance(a,numbers.Real) and not isinstance(a,bool):return sp.Rational(str(a))
        if typ=='ReferenceStructure':
            k=norm(a.reference)
            if indices(a):raise ValueError('indexed_symbolic_expansion_not_supported')
            if k=='time':return t
            if k not in sym:raise ValueError('unresolved_ref '+k)
            if k in state or sym[k] in params:return sym[k]
            if k in stack:raise ValueError('auxiliary_cycle '+k)
            if k not in ast:raise ValueError('multiple_components '+k)
            if any(elements[k].components[0].subscripts):raise ValueError('indexed_auxiliary '+k)
            return emit(ast[k],stack|{k},domains)
        if typ=='ArithmeticStructure':
            args=[emit(x,stack,domains) for x in a.arguments];ops=list(a.operators)
            if ops==['negative'] and len(args)==1:return -args[0]
            if len(args)!=len(ops)+1:raise ValueError('arithmetic_arity')
            if len(ops)>1 and '^' in ops:raise ValueError('power_association_not_verified')
            z=args[0]
            for op,b in zip(ops,args[1:]):
                if op=='+':z=z+b
                elif op=='-':z=z-b
                elif op=='*':z=z*b
                elif op=='/':
                    domains.append(('nonzero',b));z=z/b
                elif op=='^':
                    if b.is_integer is not True or b.is_nonnegative is not True:raise ValueError('power_domain_not_verified')
                    z=z**b
                else:raise ValueError('arithmetic '+op)
            return z
        if typ=='LogicStructure':
            args=[emit(x,stack,domains) for x in a.arguments];ops=[str(o).lower().strip(':') for o in a.operators]
            if ops==['not'] and len(args)==1:return sp.Not(args[0])
            if len(args)!=len(ops)+1:raise ValueError('logic_arity')
            if len(ops)>1 and any(o in ('=','<>','!=','>','<','>=','<=') for o in ops):raise ValueError('chained_comparison')
            z=args[0]
            for o,b in zip(ops,args[1:]):
                fn={'=':sp.Eq,'<>':sp.Ne,'!=':sp.Ne,'>':sp.Gt,'<':sp.Lt,'>=':sp.Ge,'<=':sp.Le,'and':sp.And,'or':sp.Or}.get(o)
                if fn is None:raise ValueError('logic '+o)
                z=fn(z,b)
            return z
        if typ=='CallStructure':
            f=norm(a.function.reference);args=[emit(x,stack,domains) for x in a.arguments]
            if f=='sqrt' and len(args)==1:
                domains.append(('nonnegative',args[0]));return sp.sqrt(args[0])
            if f in ('min','max','abs'):return {'min':sp.Min,'max':sp.Max,'abs':sp.Abs}[f](*args)
            if f=='if_then_else' and len(args)==3:
                # Branch domains recorded conservatively for both branches.
                return sp.Piecewise((args[1],args[0]),(args[2],True))
            # STEP, lookup, delay are not evaluated as static scalars.
            raise ValueError('non_static_or_unsupported_call '+f)
        raise ValueError('non_static_or_unsupported_ast '+typ)
    def drain(s,v):
        domains=[]
        try:
            if s not in sym or v not in ast:return {'status':'unknown','reason':'missing_definition'}
            if any(elements[v].components[0].subscripts):return {'status':'unknown','reason':'indexed_symbolic_expansion_not_supported'}
            z=emit(ast[v],{v},domains);x=sym[s]
            if z.has(sp.zoo,sp.nan,sp.oo,-sp.oo):return {'status':'unknown','reason':'nonfinite_expression'}
            # Derivative candidate avoids introducing a division by stock.
            k=sp.simplify(sp.diff(z,x))
            residual=sp.simplify(z-k*x)
            proof={'coefficient':str(k),'residual':str(residual),'domain':[{'predicate':p,'expression':str(q)} for p,q in domains]}
            if residual!=0:
                # Nonzero symbolic expression is not automatically a certified inequality.
                return {'status':'not_verified','reason':'nonzero_or_unresolved_residual',**proof}
            if k.free_symbols-set(params):return {'status':'not_constant','reason':'coefficient_depends_on_dynamic_or_unresolved_symbols',**proof}
            for p,q in domains:
                value=sp.simplify(q.subs(params))
                if p=='nonzero' and value.is_zero is not False:return {'status':'unknown','reason':'denominator_domain_not_certified_at_nominal_parameters',**proof}
                if p=='nonnegative' and value.is_nonnegative is not True:return {'status':'unknown','reason':'sqrt_domain_not_certified',**proof}
            kn=sp.simplify(k.subs(params))
            if kn.is_positive is not True:return {'status':'not_positive_or_unknown','coefficient_nominal':str(kn),**proof}
            return {'status':'verified_local_nominal','coefficient_nominal':str(kn),'T_effective':str(sp.simplify(1/k)),'T_nominal':str(1/kn),**proof}
        except Exception as exc:return {'status':'unknown','reason':str(exc)}
    for s in sorted(state):
        a=ast[s];e=elements[s];c=e.components[0];shape=tuple(norm(x) for x in c.subscripts[0])
        try:
            if c.subscripts[1]:raise ValueError('except_subscripts')
            tt=terms(a.flow)
            if any(k not in elements or k in state for _,k,_ in tt):raise ValueError('unresolved_or_stock_as_rate')
            if len(set((k,ix) for _,k,ix in tt))!=len(tt):raise ValueError('repeated_flow_reference')
            for _,k,ix in tt:
                if ix!=shape:raise ValueError('index_mapping_not_identity')
                cs=elements[k].components
                if len(cs)!=1 or tuple(norm(x) for x in cs[0].subscripts[0])!=shape or cs[0].subscripts[1]:raise ValueError('incompatible_flow_shape')
        except Exception as exc:
            result['abstentions'].append({'stock':e.name,'reason':str(exc)});continue
        ins=[k for sign,k,ix in tt if sign==1];outs=[k for sign,k,ix in tt if sign==-1]
        result['balances'].append({'stock':e.name,'inflows':[elements[k].name for k in ins],'outflows':[elements[k].name for k in outs],'indices':list(shape),'non_negative':a.non_negative,'initial':pack(a.initial),'incidence_source':'balance_references_not_physical_certification'})
        for v in outs:
            d=drain(s,v) if not shape else {'status':'unknown','reason':'indexed_symbolic_expansion_not_supported'}
            result['drains_all'].append({'stock':e.name,'outflow':elements[v].name,**d})
        if len(ins)==len(outs)==1:
            roles=[e.name,elements[ins[0]].name,elements[outs[0]].name]
            result['matches'].append({'pattern':'P01','roles':roles,'indices':list(shape),'status':'local_balance_match'})
            d=result['drains_all'][-1]
            if d['status']=='verified_local_nominal':result['matches'].append({'pattern':'local_drain','roles':roles,'indices':list(shape),**{k:v for k,v in d.items() if k not in ('stock','outflow')}})
    return result
