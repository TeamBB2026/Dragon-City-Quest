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
   const soup=geo=>{const gg=geo.index?geo.toNonIndexed():geo;const pa=gg.attributes.position,t=[];for(let i=0;i<pa.count;i++)t.push(+pa.getX(i).toFixed(4),+pa.getY(i).toFixed(4),+pa.getZ(i).toFixed(4));return t;};
   const capsule=(ax,ay,az,bx,by,bz,r1,r2)=>{const A=new THREE.Vector3(ax,ay,az),B=new THREE.Vector3(bx,by,bz),d=new THREE.Vector3().subVectors(B,A),L=d.length();
     const c=new THREE.CylinderGeometry(r2,r1,L,20,1,false);c.translate(0,L/2,0);const q=new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),d.clone().normalize());c.applyMatrix4(new THREE.Matrix4().makeRotationFromQuaternion(q));c.translate(ax,ay,az);
     const s1=new THREE.SphereGeometry(r1,20,12);s1.translate(ax,ay,az);const s2=new THREE.SphereGeometry(r2,20,12);s2.translate(bx,by,bz);return [...soup(c),...soup(s1),...soup(s2)];};
   const ellip=(cx,cy,cz,rx,ry,rz)=>{const e=new THREE.SphereGeometry(1,22,14);e.scale(rx,ry,rz);e.translate(cx,cy,cz);return soup(e);};
   if(id!=='turtle'&&id!=='chicken'){const extras=[];prims.forEach((pr,k)=>{if(!pr.bone.startsWith('leg'))return;const t=pr.tri;let cx=0,cz=0,n=t.length/3,ymin=1e9,ymax=-1e9;for(let i=0;i<t.length;i+=3){cx+=t[i];cz+=t[i+2];ymin=Math.min(ymin,t[i+1]);ymax=Math.max(ymax,t[i+1]);}cx/=n;cz/=n;
      let rad=0;for(let i=0;i<t.length;i+=3)rad=Math.max(rad,Math.hypot(t[i]-cx,t[i+2]-cz));
      const H=ymax-ymin;const rTop=Math.max(rad*2.05,H*.16),rBot=Math.max(rad*1.25,H*.075);
      // tapered leg, thick at the top, slimmer at the ankle
      pr.tri=capsule(cx,ymax-rTop*.2,cz,cx,ymin+rBot*1.05,cz+rBot*.15,rTop,rBot);
      // paw / hoof
      extras.push({bone:pr.bone,color:pr.color,src:k,tri:ellip(cx,ymin+rBot*.8,cz+rBot*.45,rBot*1.35,rBot*.85,rBot*1.7)});
      // thigh / shoulder bulge that melts the leg into the body
      const front=cz>0;extras.push({bone:pr.bone,color:pr.color,src:(id==='panda'&&front)?k:0,tri:ellip(cx*1.02,ymax+rTop*.55,cz+(front?-rTop*.15:rTop*.1),rTop*1.3,rTop*1.75,rTop*(front?1.45:1.7))});});prims.push(...extras);}
   R[id]={bones,scale:g.scale.x,prims,np:real};}
  return R;});
 fs.writeFileSync(__dirname+'/../animals/prims.json',JSON.stringify(out));
 for(const [k,v] of Object.entries(out))console.log(k,'prims',v.prims.length,'bones',v.bones.join(','));await b.close();})();
