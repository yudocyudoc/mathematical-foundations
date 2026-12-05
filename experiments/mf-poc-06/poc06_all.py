import itertools as it, json, pathlib, sys, numpy as np, sympy as sp
from scipy.optimize import linprog
ROOT=pathlib.Path(__file__).parent
EPS=0.001
NLOCAL=12
BUDGET=3
MODELS=('teacup','SIR','Roessler','oscillator','Lotka_Volterra','pendulum')

def read_models(path):
    rows=[json.loads(l) for l in pathlib.Path(path).read_text().splitlines() if l.strip()]
    return {r['id']:r for r in rows if r['id'] in MODELS}

def polynomial_templates(donors):
    out=[]; skipped=[]
    for d in donors:
        exprs=d['derived']['expanded_derivatives_at_source_parameters']; n=len(exprs); v=sp.symbols(f'S1:{n+1}')
        for i,s in enumerate(exprs):
            try: terms=sp.Poly(sp.sympify(s,locals=dict(zip(map(str,v),v))),*v).monoms()
            except sp.PolynomialError: skipped.append([d['id'],i]);continue
            if max(map(sum,terms))>2: skipped.append([d['id'],i]);continue
            out.append({'source':d['id'],'row':i,'dimension':n,'terms':terms})
    return out,skipped

def mapped_templates(templates,n,row):
    out={}
    for t in templates:
        i=t['row']; used=sorted({j for p in t['terms'] for j,e in enumerate(p) if e and j!=i})
        for perm in it.permutations([j for j in range(n) if j!=row],len(used)):
            m={i:row,**dict(zip(used,perm))}; terms=[]
            for p in t['terms']:
                q=[0]*n
                for j,e in enumerate(p):
                    if e:q[m[j]]=e
                terms.append(tuple(q))
            key=tuple(sorted(terms));out.setdefault(key,[]).append([t['source'],i])
    return out

def design_points(d):
    x0=np.array([float(sp.sympify(s)) for s in d['derived']['initial_state']]); n=len(x0); scale=np.maximum(abs(x0),1.0); center=x0/scale
    rng=np.random.default_rng(4421); local=center+rng.uniform(-.025,.025,(NLOCAL,n)); local[0]=center
    grid=np.array(list(it.product([-.6,0,.6],repeat=n)))+center
    hold=center+rng.uniform(-.5,.5,(12,n))
    if d['id'] in ('SIR','Lotka_Volterra'): local=np.maximum(local,0);grid=np.maximum(grid,0);hold=np.maximum(hold,0)
    if d['id']=='teacup': local=np.clip(local,32/scale,212/scale);grid=np.clip(grid,32/scale,212/scale);hold=np.clip(hold,32/scale,212/scale)
    grid=np.unique(grid,axis=0);grid=grid[np.any(abs(grid-center)>1e-12,axis=1)]
    return scale,local,grid,hold

def observation_package(d):
    # Development oracle: normalized MF02 source equations. Solver receives only arrays.
    scale,local,grid,hold=design_points(d);n=len(scale);v=sp.symbols(f'S1:{n+1}')
    expr=[sp.sympify(s,locals=dict(zip(map(str,v),v))) for s in d['derived']['expanded_derivatives_at_source_parameters']]
    f=sp.lambdify(v,expr,'numpy');
    def observe(xs):return np.array([np.asarray(f(*(z*scale)),float)/scale for z in xs])
    y0=observe(local);rate_scale=np.maximum(1.,np.max(abs(y0),axis=0));
    def normalized(xs):return observe(xs)/rate_scale
    return {'n':n,'local':local,'grid':grid,'hold':hold,'y_local':y0/rate_scale,'y_grid':normalized(grid),'y_hold':normalized(hold),'scale':scale,'rate_scale':rate_scale}

def matrix(xs,support):
    return np.column_stack([np.prod(xs**np.array(p),axis=1) for p in support])

def fit(xs,y,support):
    A=matrix(xs,support);k=len(support)
    # Minimax residual (bounded error model); not statistical confidence.
    if np.linalg.matrix_rank(A,tol=1e-10)<k:return None
    z=linprog(np.r_[np.zeros(k),1.],A_ub=np.vstack([np.c_[A,-np.ones(len(y))],np.c_[-A,-np.ones(len(y))]]),b_ub=np.r_[y,-y],bounds=[(None,None)]*k+[(0,None)],method='highs')
    if not z.success or z.x[-1]>EPS+1e-9:return None
    return z.x[:-1]

def candidates(templates,n,row,mode):
    direct=mapped_templates(templates,n,row);basis=sorted({p for s in direct for p in s})
    if mode=='direct':return list(direct),direct
    if mode=='compose_terms':
        # Follow-up diagnostic: map each donor monomial independently.
        single=[{**t,'terms':[p]} for t in templates for p in t['terms']]
        basis=sorted({p for s in mapped_templates(single,n,row) for p in s})
    if mode=='generic':basis=[p for p in it.product(range(3),repeat=n) if sum(p)<=2]
    return [s for k in range(1,min(3,len(basis))+1) for s in it.combinations(basis,k)],direct

def solve(templates,obs,mode):
    n=obs['n'];xs=obs['local'].copy();ys=obs['y_local'].copy(); supports=[candidates(templates,n,i,mode)[0] for i in range(n)];history=[];unused=list(range(len(obs['grid'])))
    def active():
        return [[(s,c) for s in supports[i] if (c:=fit(xs,ys[:,i],s)) is not None] for i in range(n)]
    a=active(); initial=[len(r) for r in a]
    for _ in range(BUDGET):
        if any(not r for r in a) or not unused:break
        # Point-fit disagreement heuristic, not robust optimal design.
        scores=[]
        for j in unused:
            z=obs['grid'][j:j+1];score=0.
            for r in a:
                pred=np.array([(matrix(z,s)@c)[0] for s,c in r]); score+=float(np.max(pred)-np.min(pred))
            scores.append((score,-j))
        score,neg=max(scores); j=-neg
        if score<=2*EPS:break
        unused.remove(j);xs=np.vstack([xs,obs['grid'][j]]);ys=np.vstack([ys,obs['y_grid'][j]]);a=active();history.append({'grid_index':j,'score':score,'counts':[len(r) for r in a]})
    # Fixed evaluation observations never included in fitting or design.
    validated=[]
    for i,r in enumerate(a):
        validated.append([(s,c,float(np.max(abs(matrix(obs['hold'],s)@c-obs['y_hold'][:,i])))) for s,c in r])
    passed=[[v for v in r if v[2]<=EPS] for r in validated]
    # Minimal-support report is a parsimony preference, not a proof of unique mechanism.
    minimal=[[v for v in r if len(v[0])==min(len(w[0]) for w in r)] if r else [] for r in passed]
    def pack(r):return [{'support':s,'coefficients':c.tolist(),'holdout_error':e} for s,c,e in r]
    return {'mode':mode,'candidate_counts':[len(s) for s in supports],'initial':initial,'history':history,'pre_holdout':[len(r) for r in a],'holdout_pass':[len(r) for r in passed],'minimal':[pack(r) for r in minimal],'verdict':'NO_COMPATIBLE_FIELD' if any(not r for r in passed) else ('UNIQUE_MINIMAL_SUPPORT' if all(len(r)==1 for r in minimal) else 'AMBIGUOUS_MINIMAL_SUPPORT')}

def evaluate(d,obs,result):
    # Truth used only after search. Compare exact polynomial support, not mechanism identity.
    n=obs['n'];v=sp.symbols(f'S1:{n+1}');truth=[]
    for s in d['derived']['expanded_derivatives_at_source_parameters']:
        try:truth.append(tuple(sorted(sp.Poly(sp.sympify(s,locals=dict(zip(map(str,v),v))),*v).monoms())))
        except sp.PolynomialError:truth.append(None)
    matches=[]
    for i,r in enumerate(result['minimal']):matches.append(any(tuple(map(tuple,p['support']))==truth[i] for p in r))
    result['truth_support']=truth;result['truth_in_minimal']=matches;result['all_polynomial_supports_recovered']=all(matches) and all(t is not None for t in truth)
    return result

def main():
    models=read_models(sys.argv[1]);report=[]
    for target,d in models.items():
        donors=[v for k,v in models.items() if k!=target and k!='pendulum'] # polynomial-only library by design
        templates,skipped=polynomial_templates(donors);obs=observation_package(d)
        res=[evaluate(d,obs,solve(templates,obs,m)) for m in ('direct','compose','generic','compose_terms')]
        report.append({'target':target,'donors':[v['id'] for v in donors],'templates':templates,'skipped':skipped,'observations':{k:v.tolist() if isinstance(v,np.ndarray) else v for k,v in obs.items()},'results':res})
        print(target,[(r['mode'],r['initial'],len(r['history']),r['holdout_pass'],r['verdict'],r['all_polynomial_supports_recovered']) for r in res],flush=True)
    (ROOT/'report_all.json').write_text(json.dumps({'protocol':{'eps':EPS,'local_points':NLOCAL,'budget':BUDGET,'holdout_points':12,'max_terms':3,'noise':'none','scope':'development; local oracle from prior normalized MF02 equations; no target equations passed to solver; public target known to designer; not blind'},'targets':report},indent=2))
if __name__=='__main__':main()
