# Patch Dragon City Quest so people wear one smooth skin (v46).
import sys
src, data_path, dst = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(src).read(); data = open(data_path).read()
def rep(old, new):
    global s
    n = s.count(old); assert n == 1, (n, old[:90]); s = s.replace(old, new)

BUILD = r'''/* ===== Smooth one-piece people (sculpted in Blender, v46) =====
   The old arm/leg joints still move them; clothes are painted on as colors. */
const SMOOTH_PEOPLE=true;
const SMOOTH_PERSON=__DATA__;
const SPD=(()=>{const dec=(s,T)=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new T(u.buffer);};const d=SMOOTH_PERSON;
  const p=dec(d.p,Int16Array),P=new Float32Array(p.length);for(let i=0;i<p.length;i++)P[i]=p[i]/8192;const n=dec(d.n,Int8Array),N=new Float32Array(n.length);for(let i=0;i<n.length;i++)N[i]=n[i]/127;
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.computeBoundingSphere();
  return {pos:g.attributes.position,nrm:new THREE.BufferAttribute(N,3),si:new THREE.BufferAttribute(dec(d.si,Uint8Array),4),sw:new THREE.BufferAttribute(dec(d.sw,Uint8Array),4,true),
    ix:new THREE.BufferAttribute(dec(d.ix,Uint16Array),1),z:dec(d.z,Uint8Array),nv:d.nv,bs:new THREE.Sphere(g.boundingSphere.center.clone(),g.boundingSphere.radius*1.4)};})();
const PMAT=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.72,metalness:0});PMAT.skinning=true;
const PCOLS={};
function personColorAttr(c,o){const key=[c.skin,c.shirt,c.pants,c.shoe||0x2b2b2b,o.dress?1:0,o.shorts?1:0,o.longSl?1:0].join('_');if(PCOLS[key])return PCOLS[key];
  const cs=new THREE.Color(c.skin),csh=new THREE.Color(c.shirt),cp=new THREE.Color(c.pants),cso=new THREE.Color(c.shoe||0x2b2b2b),cw=new THREE.Color(0xf2f2f2);
  const z=SPD.z,n=SPD.nv,out=new Float32Array(n*3);
  for(let i=0;i<n;i++){const zone=z[i*2],t=z[i*2+1]/255;let col=cs;
    switch(zone){case 1:col=csh;break;case 2:col=o.dress?csh:cp;break;case 3:col=o.dress?cs:o.shorts?(t<.5?cp:cs):cp;break;case 4:col=(o.dress||o.shorts)?cs:cp;break;
      case 5:col=cso;break;case 6:col=cw;break;case 7:col=o.longSl?csh:(t<.4?csh:cs);break;case 8:col=o.longSl?(t<.94?csh:cs):cs;break;default:col=cs;}
    out[i*3]=col.r;out[i*3+1]=col.g;out[i*3+2]=col.b;}
  return PCOLS[key]=new THREE.BufferAttribute(out,3);}
function personSkin(g,hd,legs,arms,c,o){
  const geo=new THREE.BufferGeometry();geo.setAttribute('position',SPD.pos);geo.setAttribute('normal',SPD.nrm);geo.setAttribute('skinIndex',SPD.si);geo.setAttribute('skinWeight',SPD.sw);
  geo.setAttribute('color',personColorAttr(c,o));geo.setIndex(SPD.ix);geo.boundingSphere=SPD.bs;
  const L=legs,A=arms;const bones=[g,hd,L[0],L[1],L[0].userData.kn,L[1].userData.kn,A[0].ag,A[1].ag,A[0].fa,A[1].fa];
  const rest=[[0,0,0],[0,1.675,0],[-.095,.92,0],[.095,.92,0],[-.095,.46,0],[.095,.46,0],[-.205,1.42,0],[.205,1.42,0],[-.205,1.12,0],[.205,1.12,0]];
  const sm=new THREE.SkinnedMesh(geo,PMAT);sm.userData.keep=true;sm.castShadow=true;sm.receiveShadow=true;g.add(sm);
  sm.bind(new THREE.Skeleton(bones,rest.map(p=>new THREE.Matrix4().makeTranslation(-p[0],-p[1],-p[2]))),new THREE.Matrix4());return sm;}
'''.replace('__DATA__', data)
rep("function makePerson(c){\n", BUILD + "function makePerson(c){\n  const SMP=SMOOTH_PEOPLE;\n")
rep("limb(lg,dress?skin:pants,.082,.064,.47);const kn=new THREE.Group();kn.position.y=-.46;lg.add(kn);ell(kn,dress||shorts?skin:pants,.066,.06,.066,0,0,0);limb(kn,dress||shorts?skin:pants,.064,.044,.4);",
    "if(!SMP)limb(lg,dress?skin:pants,.082,.064,.47);const kn=new THREE.Group();kn.position.y=-.46;lg.add(kn);lg.userData.kn=kn;if(!SMP){ell(kn,dress||shorts?skin:pants,.066,.06,.066,0,0,0);limb(kn,dress||shorts?skin:pants,.064,.044,.4);}")
rep("if(shorts)box(lg,pants,.17,.06,.17,0,-.3,0);", "if(shorts&&!SMP)box(lg,pants,.17,.06,.17,0,-.3,0);")
rep("ell(kn,shoe,.056,.042,.12,0,-.425,.04);ell(kn,std(0xf2f2f2),.058,.012,.122,0,-.455,.04);", "if(!SMP){ell(kn,shoe,.056,.042,.12,0,-.425,.04);ell(kn,std(0xf2f2f2),.058,.012,.122,0,-.455,.04);}")
rep("{const hp=new THREE.Mesh(taperG(.152,.14),dress?shirt:pants);", "if(!SMP){const hp=new THREE.Mesh(taperG(.152,.14),dress?shirt:pants);")
rep("const w=new THREE.Mesh(taperG(.19,.148),shirt);w.scale.set(1,.45,.62);torso.add(w);\n  ell(g,shirt,.19,.075,.118,0,1.46,0);for(const s of[-1,1])ell(g,shirt,.062,.06,.065,s*.19,1.44,0);",
    "if(!SMP){const w=new THREE.Mesh(taperG(.19,.148),shirt);w.scale.set(1,.45,.62);torso.add(w);\n  ell(g,shirt,.19,.075,.118,0,1.46,0);for(const s of[-1,1])ell(g,shirt,.062,.06,.065,s*.19,1.44,0);}")
rep("    if(longSl)limb(ag,shirt,.056,.047,.3);else{limb(ag,skin,.046,.042,.3);const sl=new THREE.Mesh(taperG(.062,.058),shirt);sl.scale.y=.13;ag.add(sl);}\n    ell(ag,longSl?shirt:skin,.046,.045,.046,0,-.3,0);",
    "    if(!SMP){if(longSl)limb(ag,shirt,.056,.047,.3);else{limb(ag,skin,.046,.042,.3);const sl=new THREE.Mesh(taperG(.062,.058),shirt);sl.scale.y=.13;ag.add(sl);}\n    ell(ag,longSl?shirt:skin,.046,.045,.046,0,-.3,0);}")
rep("const fa=new THREE.Group();fa.position.y=-.3;ag.add(fa);limb(fa,longSl?shirt:skin,.043,.034,.25);if(longSl)mesh(fa,CYL,skin,.033,.03,.033,0,-.255,0);\n    ell(fa,skin,.026,.048,.034,0,-.3,.004);ell(fa,skin,.011,.026,.012,-s*.022,-.29,.022);",
    "const fa=new THREE.Group();fa.position.y=-.3;ag.add(fa);if(!SMP){limb(fa,longSl?shirt:skin,.043,.034,.25);if(longSl)mesh(fa,CYL,skin,.033,.03,.033,0,-.255,0);\n    ell(fa,skin,.026,.048,.034,0,-.3,.004);ell(fa,skin,.011,.026,.012,-s*.022,-.29,.022);}")
rep("g.add(nk);limb(nk,skin,.046,.052,.09);", "g.add(nk);if(!SMP)limb(nk,skin,.046,.052,.09);")
rep("  ell(hd,skin,.095,.122,.105,0,-.004,0);\n", "  if(!SMP)ell(hd,skin,.095,.122,.105,0,-.004,0);\n")
rep("  const k=c.ht||1;g.scale.set(k*(c.wd||1),k,k*(c.wd||1));\n  optimize(g);return {g,legs,arms,head:null};",
    "  if(SMP){hd.scale.setScalar(1.14);hd.position.y=1.69;personSkin(g,hd,legs,arms,c,{dress,shorts,longSl});}\n  const k=c.ht||1;g.scale.set(k*(c.wd||1),k,k*(c.wd||1));\n  optimize(g);return {g,legs,arms,head:null};")
open(dst, 'w').write(s); print('ok', len(s))
