# Patch Dragon City Quest so every dragon wears the smooth one-piece skin made in Blender.
import sys, json
src, data_path, dst = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(src).read()
data = open(data_path).read()

def rep(old, new):
    global s
    n = s.count(old)
    assert n == 1, (n, old[:80])
    s = s.replace(old, new)

# 1. data + geometry builders, defined just before makeDragon
BUILD = r'''/* ===== Smooth one-piece dragon skin (sculpted in Blender, v44) =====
   The old dragon parts are still the "joints"; this skin bends with them. */
const SMOOTH_ON=true;
const SMOOTH_DATA=__DATA__;
const SDG=(()=>{const dec=(s,T)=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new T(u.buffer);};
  const f32=(a,k)=>{const o=new Float32Array(a.length);for(let i=0;i<a.length;i++)o[i]=a[i]/k;return o;};
  function geo(d,skinned){const g=new THREE.BufferGeometry();
    g.setAttribute('position',new THREE.BufferAttribute(f32(dec(d.p,Int16Array),4096),3));
    g.setAttribute('normal',new THREE.BufferAttribute(f32(dec(d.n,Int8Array),127),3));
    g.setAttribute('uv',new THREE.BufferAttribute(f32(dec(d.uv,Int16Array),1024),2));
    g.setIndex(new THREE.BufferAttribute(dec(d.ix,Uint16Array),1));
    if(skinned){g.setAttribute('skinIndex',new THREE.BufferAttribute(dec(d.si,Uint8Array),4));g.setAttribute('skinWeight',new THREE.BufferAttribute(dec(d.sw,Uint8Array),4,true));
      let o=0;d.g.forEach((c,i)=>{g.addGroup(o,c,i);o+=c;});}
    g.computeBoundingSphere();if(skinned)g.boundingSphere.radius*=1.25;return g;}
  return {body:geo(SMOOTH_DATA.body,true),memb:geo(SMOOTH_DATA.membrane),arm:geo(SMOOTH_DATA.arm)};})();
// textures re-tiled for the new skin (u goes around the body, v runs along it)
function retile(t,rx,ry){const c=t.clone();c.wrapS=c.wrapT=THREE.RepeatWrapping;c.repeat.set(rx,ry);c.needsUpdate=true;return c;}
const SDT={};function sdTex(t,rx,ry){const k=t.uuid+rx+'_'+ry;return SDT[k]||(SDT[k]=retile(t,rx,ry));}
const SD_REST={neck:new V3(0,2.58,1.64),head:new V3(0,3.18,2.25)};
function smoothSkin(M,head,legs,tail,wings,skin,belly,membrane,o){
  const neck=new THREE.Object3D();neck.position.copy(new V3(0,1.85,.9).lerp(head.position,.55));M.add(neck);
  const bones=[M,neck,head],rest=[new V3(),SD_REST.neck,SD_REST.head];
  for(const L of legs){bones.push(L.up);rest.push(L.up.parent.position.clone());}
  for(const L of legs){const k=o.lite?L.up:L.knee;bones.push(k);rest.push(o.lite?L.up.parent.position.clone():L.up.parent.position.clone().add(new V3(0,-.68,0)));}
  for(let i=0;i<10;i++){const j=Math.min(tail.length-1,Math.floor(i*tail.length/10));bones.push(tail[j]);rest.push(new V3(0,1.5,-1.35-j*o.segL));}
  const inv=rest.map(p=>new THREE.Matrix4().makeTranslation(-p.x,-p.y,-p.z));
  // own copies: this three.js version keeps one shader per material, and the small head pieces share 'skin'
  const mats=[skin,belly].map(m=>{const c=m.clone();c.skinning=true;return c;});
  const sm=new THREE.SkinnedMesh(SDG.body,mats);sm.userData.keep=true;sm.castShadow=!o.lite;sm.receiveShadow=true;
  M.add(sm);sm.bind(new THREE.Skeleton(bones,inv),new THREE.Matrix4());
  for(const sh of wings){const w=sh.children[0],side=sh.userData.side;
    for(const [g,m] of [[SDG.memb,membrane],[SDG.arm,skin]]){const me=new THREE.Mesh(g,m);me.userData.keep=true;me.scale.x=side;me.castShadow=!o.lite;w.add(me);}}
  return sm;}
'''
BUILD = BUILD.replace('__DATA__', data)
rep('function makeDragon(type,color,age,opts={}){\n', BUILD + 'function makeDragon(type,color,age,opts={}){\n')

# 2. switch off the old blocky pieces when the smooth skin is on
rep("let lids=null;const lite=!!opts.lite,", "let lids=null;const SM=SMOOTH_ON&&!opts.blocky;const lite=!!opts.lite,")
rep("  {const t=new THREE.Mesh(TORSO_G,skin);", "  if(!SM){const t=new THREE.Mesh(TORSO_G,skin);")
rep("  {let prev=new V3(0,1.78,.95);", "  if(!SM){let prev=new V3(0,1.78,.95);")
rep("ell(head,skin,.36,.31,.46,0,.02,-.02);{const sn=new THREE.Mesh(SNOUT_G,skin);sn.scale.set(.25,.17,.66);sn.position.set(0,-.04,.48);head.add(sn);}ell(head,skin,.17,.12,.12,0,-.02,.82);",
    "if(!SM){ell(head,skin,.36,.31,.46,0,.02,-.02);{const sn=new THREE.Mesh(SNOUT_G,skin);sn.scale.set(.25,.17,.66);sn.position.set(0,-.04,.48);head.add(sn);}ell(head,skin,.17,.12,.12,0,-.02,.82);}")
rep("const up=new THREE.Group();g.add(up);limb(up,skin,front?.2:.24,.15,.68);ell(lite?up:g,skin,front?.21:.29,front?.4:.5,front?.24:.33,0,-.16,front?.02:-.04);",
    "const up=new THREE.Group();g.add(up);if(!SM){limb(up,skin,front?.2:.24,.15,.68);ell(lite?up:g,skin,front?.21:.29,front?.4:.5,front?.24:.33,0,-.16,front?.02:-.04);}")
rep("const kl=limb(up,skin,.15,.12,.58);kl.position.y=-.68;ell(up,skin,.16,.08,.24,0,-1.28,.08);",
    "if(!SM){const kl=limb(up,skin,.15,.12,.58);kl.position.y=-.68;ell(up,skin,.16,.08,.24,0,-1.28,.08);}")
rep("limb(knee,skin,.15,.12,.58);const foot=new THREE.Group();foot.position.y=-.6;knee.add(foot);ell(foot,skin,.16,.08,.24,0,0,.08);",
    "if(!SM)limb(knee,skin,.15,.12,.58);const foot=new THREE.Group();foot.position.y=-.6;knee.add(foot);if(!SM)ell(foot,skin,.16,.08,.24,0,0,.08);")
rep("const mm=new THREE.Mesh(WG[String(side)],membrane);mm.castShadow=true;w.add(mm);", "if(!SM){const mm=new THREE.Mesh(WG[String(side)],membrane);mm.castShadow=true;w.add(mm);}")
rep("    bone(w,boneM,P0,E1,.11);bone(w,boneM,E1,W1,.08);\n    for(const [fx,fz,r] of [[3.7,.05,.05],[2.75,-1.55,.045],[1.55,-1.85,.04],[.35,-1.5,.035]])bone(w,boneM,W1,new V3(fx*side,0,fz),r);",
    "    if(!SM){bone(w,boneM,P0,E1,.11);bone(w,boneM,E1,W1,.08);\n    for(const [fx,fz,r] of [[3.7,.05,.05],[2.75,-1.55,.045],[1.55,-1.85,.04],[.35,-1.5,.035]])bone(w,boneM,W1,new V3(fx*side,0,fz),r);}")
rep("{const r2=Math.max(.05,.48*Math.pow(1-(i+1)/nT,.9));tube(g,skin,new V3(0,0,0),new V3(0,0,-segL),r,r2);if(!lite||i===0)ell(g,skin,r,r*.95,r,0,0,0);}",
    "if(!SM){const r2=Math.max(.05,.48*Math.pow(1-(i+1)/nT,.9));tube(g,skin,new V3(0,0,0),new V3(0,0,-segL),r,r2);if(!lite||i===0)ell(g,skin,r,r*.95,r,0,0,0);}")
# 3. textures that suit the new skin + build the skin
rep("  root.traverse(o=>{if(o.isMesh)o.castShadow=!lite;});\n  optimize(root);",
    "  if(SM){if(skin.map)skin.map=skin.map===scaleTex?sdTex(scaleTex,7,1.5):sdTex(skin.map,robo?4:1,robo?1.2:.11);if(belly.map)belly.map=robo?sdTex(robotBelly,1,.6):sdTex(bellyTex,1,2.2);if(robo)belly.emissiveMap=belly.map;\n"
    "    smoothSkin(M,head,legs,tail,wings,skin,belly,membrane,{lite,segL});}\n"
    "  root.traverse(o=>{if(o.isMesh)o.castShadow=!lite;});\n  optimize(root);")
open(dst, 'w').write(s)
print('ok', len(s))
s = open(dst).read()
old = "function torsoWear(M,mat){const m=new THREE.Mesh(TORSO_G,mat);m.scale.set(1.16,1.1,2.5);m.position.set(0,1.64,.2);"
new = "function torsoWear(M,mat){const m=new THREE.Mesh(TORSO_G,mat);if(SMOOTH_ON){m.scale.set(1.28,1.18,2.62);m.position.set(0,1.66,.12);}else{m.scale.set(1.16,1.1,2.5);m.position.set(0,1.64,.2);}"
assert s.count(old) == 1; s = s.replace(old, new); open(dst, 'w').write(s); print('coats ok')
