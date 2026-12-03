const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage();
 await p.route('**/*',r=>{const u=r.request().url();if(u.includes('three.min.js'))return r.fulfill({body:fs.readFileSync(__dirname+'/../ref/package/build/three.min.js'),contentType:'application/javascript'});if(u.startsWith('file:'))return r.continue();return r.abort();});
 await p.goto('file://'+__dirname+'/t46a.html');await p.waitForTimeout(3000);
 await p.addScriptTag({content:fs.readFileSync(__dirname+'/../animals/classify.js','utf8')});
 const out=await p.evaluate(()=>{window.__NOOPT=true;const ids=['deer','goldDeer','bunny','fox','sheep','panda','tiger','unicorn','turtle','bird','owl','phoenix','whale','dolphin','cow','pig','chicken','horse'];const R={};
  for(const id of ids){const a=window.__DBG.makeAnimal(id);const g=a.g;g.updateMatrixWorld(true);const gi=new THREE.Matrix4().copy(g.matrixWorld).invert();const prims=[];let order=0;
   g.traverse(o=>{if(!o.isMesh)return;const rel=new THREE.Matrix4().multiplyMatrices(gi,o.matrixWorld);if(!animalFusePick(o,rel))return;
     let q=o,bone='root';while(q&&q!==g){if(a.legs.includes(q)){bone='leg'+a.legs.indexOf(q);break;}if(q===a.head){bone='head';break;}if(a.wings&&a.wings.includes(q)){bone='wing'+a.wings.indexOf(q);break;}q=q.parent;}
     const geo=o.geometry.index?o.geometry.toNonIndexed():o.geometry;const pa=geo.attributes.position;const v=new THREE.Vector3();const tri=[];for(let i=0;i<pa.count;i++){v.fromBufferAttribute(pa,i).applyMatrix4(rel);tri.push(+v.x.toFixed(4),+v.y.toFixed(4),+v.z.toFixed(4));}
     prims.push({bone,color:o.material.color.getHex(),tri});});
   const bones=['root'];a.legs.forEach((l,i)=>bones.push('leg'+i));if(a.head)bones.push('head');(a.wings||[]).forEach((w,i)=>bones.push('wing'+i));
   const real=prims.length;if(id==='tiger')prims.forEach(pr=>{if(pr.color===0x151515&&pr.bone==='root')pr.paint=true;});
   if(id!=='turtle'&&id!=='chicken'){const extras=[];prims.forEach((pr,k)=>{if(!pr.bone.startsWith('leg'))return;const t=pr.tri;let cx=0,cz=0,n=t.length/3,ymin=1e9,ymax=-1e9;for(let i=0;i<t.length;i+=3){cx+=t[i];cz+=t[i+2];ymin=Math.min(ymin,t[i+1]);ymax=Math.max(ymax,t[i+1]);}cx/=n;cz/=n;
      let rad=0;for(let i=0;i<t.length;i+=3){if(t[i+1]<ymin+(ymax-ymin)*.3)rad=Math.max(rad,Math.hypot(t[i]-cx,t[i+2]-cz));}
      const K=1.32;for(let i=0;i<t.length;i+=3){t[i]=+(cx+(t[i]-cx)*K).toFixed(4);t[i+2]=+(cz+(t[i+2]-cz)*K).toFixed(4);}rad*=K;
      if(ymax-ymin>.12){const sg=new THREE.SphereGeometry(1,16,10).toNonIndexed();const pa=sg.attributes.position;const tri=[];for(let i=0;i<pa.count;i++){tri.push(+(cx+pa.getX(i)*rad*1.3).toFixed(4),+(ymin+rad*.75+pa.getY(i)*rad*.8).toFixed(4),+(cz+rad*.35+pa.getZ(i)*rad*1.55).toFixed(4));}
        extras.push({bone:pr.bone,color:pr.color,tri,src:k});}});prims.push(...extras);}
   R[id]={bones,scale:g.scale.x,prims,np:real};}
  return R;});
 fs.writeFileSync(__dirname+'/../animals/prims.json',JSON.stringify(out));
 for(const [k,v] of Object.entries(out))console.log(k,'prims',v.prims.length,'bones',v.bones.join(','));await b.close();})();
