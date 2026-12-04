// MF-POC-01: synthetic retrieval, calibration, experiment design.
function pilot(){
 const X="x", G="G", K="k", C="c";
 const sub=["sub",G,X], lin=["mul",K,sub], clip=["min",C,["max",["neg",C],lin]];
 const lib=[
 {id:"A",name:"ajuste lineal",ast:lin,flow:"net"},
 {id:"B",name:"logistico",ast:["div",["mul",K,X,sub],G],flow:"net"},
 {id:"C",name:"ajuste limitado",ast:clip,flow:"net",cap:true},
 {id:"D",name:"saturacion suave",ast:["mul",C,["tanh",["div",lin,C]]],flow:"net",cap:true},
 {id:"E",name:"ajuste limitado + transito compensado",ast:clip,flow:"gross",cap:true},
 {id:"F",name:"ajuste cuadratico",ast:["mul",K,sub,sub],flow:"net"},
 {id:"G",name:"crecimiento exponencial",ast:["mul",K,X],flow:"net"},
 {id:"H",name:"entrada constante",ast:K,flow:"net"},
 {id:"I",name:"decaimiento",ast:["neg",["mul",K,X]],flow:"net"}
 ];
 const ev=(a,x,k,c)=>{if(typeof a==="number")return a;if(typeof a==="string")return {x,G:100,k,c}[a];const [o,...args]=a;const z=args.map(b=>ev(b,x,k,c));switch(o){case"sub":return z[0]-z[1];case"mul":return z.reduce((a,b)=>a*b,1);case"div":return z[0]/z[1];case"neg":return -z[0];case"min":return Math.min(...z);case"max":return Math.max(...z);case"tanh":return Math.tanh(z[0]);}};
 const walk=a=>Array.isArray(a)?[a,...a.slice(1).flatMap(walk)]:[a];
 const refs=a=>new Set(walk(a).filter(b=>typeof b==="string"&&["x","G"].includes(b)));
 const jacc=(a,b)=>[...a].filter(x=>b.has(x)).length/new Set([...a,...b]).size;
 const targetRefs=new Set(["x","G"]);
 const retrieval=lib.map(m=>({id:m.id,name:m.name,equation:walk(m.ast).some(a=>JSON.stringify(a)===JSON.stringify(sub))?1:0,connection:jacc(refs(m.ast),targetRefs),flow:m.flow}));
 const retrieved=lib.filter(m=>retrieval.find(r=>r.id===m.id).equation===1||retrieval.find(r=>r.id===m.id).connection===1);
 const eps=.1, horizon=20, dt=.1, times=Array.from({length:21},(_,i)=>i);
 const trajectory=(m,x0,k,c)=>{let x=x0;const y=[x];const f=x=>ev(m.ast,x,k,c);for(let i=1;i<=200;i++){const a=f(x),b=f(x+dt*a/2),d=f(x+dt*b/2),e=f(x+dt*d);x+=dt*(a+2*b+2*d+e)/6;if(!Number.isFinite(x)||Math.abs(x)>1e12)return null;if(i%10===0)y.push(x);}return y;};
 // Synthetic observation oracle: deliberately not passed to retrieval or experiment design.
 const observe=x0=>trajectory(lib[2],x0,.1,3);
 const err=(a,b)=>!a||!b?Infinity:Math.max(...a.map((v,i)=>Math.abs(v-b[i])));
 const base=observe(98);
 const fits=retrieved.map(m=>{const accepted=[];let best=null;for(let i=0;i<=40;i++){const k=.005+i*.005;for(let j=0;j<(m.cap?21:1);j++){const c=m.cap?1+j*.25:0;const e=err(trajectory(m,98,k,c),base);if(Number.isFinite(e)&&(!best||e<best.error))best={k,c,error:e};if(e<=eps)accepted.push({k,c,error:e});}}return {id:m.id,best,accepted};});
 const active=fits.filter(f=>f.accepted.length);
 // Score only predictions of calibration-compatible candidates, not oracle at interventions.
 const designs=[20,50,80,120,150,180].map(x0=>{
   const env=active.map(f=>{const m=lib.find(m=>m.id===f.id);const ys=f.accepted.map(p=>trajectory(m,x0,p.k,p.c)).filter(Boolean);return {id:f.id,valid:ys.length,total:f.accepted.length,lo:times.map((_,i)=>Math.min(...ys.map(y=>y[i]))),hi:times.map((_,i)=>Math.max(...ys.map(y=>y[i])))};});
   let separated=0,score=0;const pairs=[];
   for(let i=0;i<env.length;i++)for(let j=i+1;j<env.length;j++){const a=env[i],b=env[j];const gap=a.valid!==a.total||b.valid!==b.total?0:Math.max(0,...times.map((_,t)=>Math.max(a.lo[t]-b.hi[t],b.lo[t]-a.hi[t])));if(gap>2*eps)separated++;score+=gap;pairs.push({a:a.id,b:b.id,gap});}
   return {x0,separated,score,pairs};
 }).sort((a,b)=>b.separated-a.separated||b.score-a.score||a.x0-b.x0);
 const selected=designs[0].x0, observed=observe(selected);
 const after=active.map(f=>{const m=lib.find(m=>m.id===f.id);const evaluated=f.accepted.map(p=>({...p,interventionError:err(trajectory(m,selected,p.k,p.c),observed)}));return {id:f.id,before:f.accepted.length,after:evaluated.filter(p=>p.interventionError<=eps).length,minError:Math.min(...evaluated.map(p=>p.interventionError)),surviving:evaluated.filter(p=>p.interventionError<=eps)};});
 const cases=active.map(f=>({id:f.id,k:f.best.k,c:f.best.c,x0:selected,y:trajectory(lib.find(m=>m.id===f.id),selected,f.best.k,f.best.c)}));for(const a of after)for(const p of a.surviving){cases.push({id:a.id,k:p.k,c:p.c,x0:selected,y:trajectory(lib.find(m=>m.id===a.id),selected,p.k,p.c)});} cases.push({id:"target",k:.1,c:3,x0:selected,y:observed});
 const toMo=(a,k,c,x)=>{if(typeof a==="number")return String(a);if(typeof a==="string")return {x,G:"100.0",k:String(k),c:String(c)}[a];const [op,...as]=a,z=as.map(b=>toMo(b,k,c,x));if(op==="neg")return `(-${z[0]})`;if(["min","max","tanh"].includes(op))return `${op}(${z.join(",")})`;return `(${z.join({sub:"-",mul:"*",div:"/"}[op])})`;};
 const modelica="model RivalExperiment\n"+cases.map((p,i)=>`  Real s${i}(start=${p.x0}, fixed=true);`).join("\n")+"\nequation\n"+cases.map((p,i)=>{const m=lib.find(m=>m.id===(p.id==="target"?"C":p.id));const f=toMo(m.ast,p.k,p.c,`s${i}`);return `  der(s${i}) = ${m.flow==="gross"?`(max(0,${f})+10)-(max(0,-${f})+10)`:f};`;}).join("\n")+"\nend RivalExperiment;\n";
 const result={scope:"synthetic nonblind development proof; no encoder",protocol:{eps,dt,horizon,calibrationX0:98,kGrid:[.005,.205,.005],capGrid:[1,6,.25],designCandidates:[20,50,80,120,150,180],knownGoal:100,partialEquation:sub,knownDependencies:["x","G"],designRule:"maximize robust pair count with pointwise envelope gap > 2 eps, then sum gaps; finite parameter grid only"},library:lib,retrieval,calibration:fits.map(f=>({id:f.id,best:f.best,count:f.accepted.length})),designs,selected,base,observed,after,cases,modelica,notes:["Same net dynamics C/E, different gross turnover (10 units/time added to both directions).","Synthetic oracle in same code, no blind generalization claim.","Finite parameter grid, not proof of continuous-family exclusion.","No noise added, eps is an exploratory observation compatibility bound."]};
 return result;
}
const fs=require("node:fs");const r=pilot();fs.mkdirSync("results",{recursive:true});fs.writeFileSync("results/poc.json",JSON.stringify(r,null,2));fs.writeFileSync("results/RivalExperiment.mo",r.modelica);fs.writeFileSync("results/run.mos",'loadFile("RivalExperiment.mo");\ngetErrorString();\nsimulate(RivalExperiment,startTime=0,stopTime=20,numberOfIntervals=200,tolerance=1e-10,outputFormat="csv");\ngetErrorString();\n');console.log(JSON.stringify({calibration:r.calibration,designs:r.designs.map(d=>({x0:d.x0,separated:d.separated,score:d.score})),selected:r.selected,after:r.after.map(a=>({id:a.id,before:a.before,after:a.after,minError:a.minError}))},null,2));
