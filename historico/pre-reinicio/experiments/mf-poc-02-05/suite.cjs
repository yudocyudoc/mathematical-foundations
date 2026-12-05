// Synthetic development suite MF-POC-02 through 05; no blind claims.
function suite(){
 const eps=.12, dt=.2, horizon=20, sample=1, G=100;
 const ks=[.05,.075,.1,.125,.15],cs=[2,3,4,5],ls=[.0025,.005,.01],qs=[.2,.5,1];
 const primitives=[
 {id:"A",kind:"linear",dep:["x","G"],fragment:true},
 {id:"B",kind:"logistic",dep:["x","G"],fragment:true},
 {id:"C",kind:"clip",dep:["x","G"],fragment:true},
 {id:"D",kind:"tanh",dep:["x","G"],fragment:true},
 {id:"E",kind:"clip",dep:["x","G"],fragment:true,turnover:10},
 {id:"F",kind:"quadratic",dep:["x","G"],fragment:true},
 {id:"G",kind:"growth",dep:["x"],fragment:false},
 {id:"H",kind:"constant",dep:[],fragment:false},
 {id:"I",kind:"decay",dep:["x"],fragment:false}
 ];
 const retrieved=primitives.filter(m=>m.fragment||m.dep.includes("x")&&m.dep.includes("G"));
 const compositions=retrieved.filter(m=>!m.turnover&&m.kind!=="quadratic").flatMap(m=>[{...m,id:m.id+"+I",loss:"decay",parents:[m.id,"I"]},{...m,id:m.id+"+H-",loss:"constant",parents:[m.id,"H"]}]);
 const library=[...retrieved,...compositions];
 function net(m,p,x){const d=p.k*(G-x);let f=0;switch(m.kind){case"linear":f=d;break;case"logistic":f=d*x/G;break;case"clip":f=Math.max(-p.c,Math.min(p.c,d));break;case"tanh":f=p.c*Math.tanh(d/p.c);break;case"quadratic":f=p.k*(G-x)**2;break;default:throw Error("unsupported");}return f;}
 function flows(m,p,x){let f=net(m,p,x);const loss=m.loss==="decay"?p.l*x:m.loss==="constant"?p.l:0;return [Math.max(f,0)+(m.turnover||0),Math.max(-f,0)+(m.turnover||0)+loss];}
 function param(m){return ks.flatMap(k=>(["clip","tanh"].includes(m.kind)?cs:[0]).flatMap(c=>(m.loss==="decay"?ls:m.loss==="constant"?qs:[0]).map(l=>({k,c,l}))));}
 function simulate(flow,x0){let x=x0;const ys=[x],gross=[flow(x).reduce((a,b)=>a+b,0)];const f=x=>{const [a,b]=flow(x);return a-b;};for(let i=1;i<=horizon/dt;i++){const a=f(x),b=f(x+dt*a/2),c=f(x+dt*b/2),d=f(x+dt*c);x+=dt*(a+2*b+2*c+d)/6;if(!Number.isFinite(x)||Math.abs(x)>1e8||x<0)return null;if(i%5===0){ys.push(x);gross.push(flow(x).reduce((a,b)=>a+b,0));}}return {stock:ys,gross};}
 const scenarios=[
 {id:"POC02",description:"known in library",truth:"A",oracle:x=>{const f=.125*(100-x);return [Math.max(0,f),Math.max(0,-f)];}},
 {id:"POC03",description:"new composition",truth:"C+I",oracle:x=>{const f=Math.max(-3,Math.min(3,.1*(100-x)));return [Math.max(0,f),Math.max(0,-f)+.005*x];}},
 {id:"POC04",description:"out of catalog",truth:null,oracle:x=>{const z=100-x,f=.1*z/(1+(z/20)**2);return [Math.max(0,f),Math.max(0,-f)];}},
 {id:"POC05",description:"stock observational equivalence",truth:"E",oracle:x=>{const f=Math.max(-3,Math.min(3,.1*(100-x)));return [Math.max(0,f)+10,Math.max(0,-f)+10];}}
 ];
 const maxerr=(a,b)=>!a||!b?Infinity:Math.max(...a.map((v,i)=>Math.abs(v-b[i])));
 const cache=new Map();function pred(m,p,x0){const key=JSON.stringify([m.id,p,x0]);if(!cache.has(key))cache.set(key,simulate(x=>flows(m,p,x),x0));return cache.get(key);}
 function summary(active){return active.map(a=>({id:a.m.id,count:a.ps.length}));}
 function filter(active,obs,x0,channel){return active.map(a=>({...a,ps:a.ps.filter(p=>maxerr(pred(a.m,p,x0)?.[channel],obs)<=eps)})).filter(a=>a.ps.length);}
 function choose(active,designs){return designs.map(d=>{const env=active.map(a=>{const ys=a.ps.map(p=>pred(a.m,p,d.x0)?.[d.channel]).filter(Boolean);return {id:a.m.id,ok:ys.length===a.ps.length,lo:Array.from({length:21},(_,i)=>Math.min(...ys.map(y=>y[i]))),hi:Array.from({length:21},(_,i)=>Math.max(...ys.map(y=>y[i])))};});let n=0,s=0;for(let i=0;i<env.length;i++)for(let j=i+1;j<env.length;j++){const a=env[i],b=env[j],gap=a.ok&&b.ok?Math.max(0,...a.lo.map((v,t)=>Math.max(v-b.hi[t],b.lo[t]-a.hi[t]))):0;if(gap>2*eps)n++;s+=gap;}return {...d,n,s};}).sort((a,b)=>b.n-a.n||b.s-a.s||a.x0-b.x0);}
 function run(sc){const observations=[];function measure(x0,channel){const sim=simulate(sc.oracle,x0);const y=sim[channel].map((v,i)=>v+.025*Math.sin(1.73*i+0.19*x0+(channel==="gross"?2:0)));observations.push({x0,channel,y});return y;}
 const initial=measure(98,"stock");
 let active=filter(library.map(m=>({m,ps:param(m)})),initial,98,"stock");
 const calibration=summary(active),initialBase=calibration.filter(a=>!a.id.includes("+"));
 const trace=[];let allowed=[20,50,80,120,150,180];
 for(let step=0;step<2&&active.length>1;step++){const ranked=choose(active,allowed.map(x0=>({x0,channel:"stock"})));const choice=ranked[0];if(choice.n===0)break;allowed=allowed.filter(x=>x!==choice.x0);active=filter(active,measure(choice.x0,choice.channel),choice.x0,choice.channel);trace.push({choice,ranked,after:summary(active)});}
 const stock=summary(active);
 // Separate confirmatory stock condition, not selected or used in calibration/design.
 if(active.length){active=filter(active,measure(35,"stock"),35,"stock");trace.push({choice:{x0:35,channel:"stock",role:"fixed holdout check"},after:summary(active)});}
 const stockConfirmed=summary(active);
 if(active.length>1){const rank=choose(active,[20,100,180].map(x0=>({x0,channel:"gross"})));const choice=rank[0];if(choice.n>0){active=filter(active,measure(choice.x0,choice.channel),choice.x0,choice.channel);trace.push({choice,ranked:rank,after:summary(active)});}}
 const final=summary(active);
 return {id:sc.id,description:sc.description,truth:sc.truth,initialBase,calibration,trace,stock,stockConfirmed,final,parameters:active.map(a=>({id:a.m.id,ps:a.ps})),observations,verdict:final.length===0?"ABSTAIN_NO_COMPATIBLE_CANDIDATE":final.length>1?"ABSTAIN_AMBIGUOUS":"SINGLE_COMPATIBLE_ON_GRID"};
 }
 return {protocol:{eps,dt,horizon,sample,noise:"bounded deterministic sinusoid amplitude 0.025; not statistical confidence",ks,cs,ls,qs,stockDesignBudget:2,fixedHoldoutX0:35,grossDesignBudget:1,scope:"synthetic development; oracle code visible; not blind; finite parameter grid; no neural components"},primitives,compositions,results:scenarios.map(run)};
}
const fs=require("node:fs");const r=suite();fs.mkdirSync("results",{recursive:true});fs.writeFileSync("results/suite.json",JSON.stringify(r,null,2));console.log(JSON.stringify(r.results.map(a=>({id:a.id,truth:a.truth,initialBase:a.initialBase,calibration:a.calibration,trace:a.trace.map(t=>({choice:t.choice,after:t.after})),stockConfirmed:a.stockConfirmed,final:a.final,parameters:a.parameters,verdict:a.verdict})),null,2));
