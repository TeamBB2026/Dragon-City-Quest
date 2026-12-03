# Patch Dragon City Quest so animals wear one smooth skin (v47).
import sys
src, data_path, classify_path, dst = sys.argv[1:5]
s = open(src).read(); data = open(data_path).read(); classify = open(classify_path).read()
def rep(old, new):
    global s
    n = s.count(old); assert n == 1, (n, old[:90]); s = s.replace(old, new)

BUILD = r'''/* ===== Smooth one-piece animals (fused in Blender, v47) =====
   Each animal is still built from its old pieces (so its joints, eyes, horns and ears stay);
   the round body pieces are then swapped for one smooth skin that bends with the legs, head and wings.
   Stripes, spots and patches are painted on from the old pieces' colors. */
const SMOOTH_ANIMALS=true;
const ANIM_SMOOTH=__DATA__;
__CLASSIFY__
const ASG={},AMAT={};
function animalGeo(id){if(ASG[id])return ASG[id];const d=ANIM_SMOOTH[id];const dec=(s,T)=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new T(u.buffer);};
  const p=dec(d.p,Int16Array),P=new Float32Array(p.length);for(let i=0;i<p.length;i++)P[i]=p[i]/d.k;const n=dec(d.n,Int8Array),N=new Float32Array(n.length);for(let i=0;i<n.length;i++)N[i]=n[i]/127;
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(N,3));
  g.setAttribute('skinIndex',new THREE.BufferAttribute(dec(d.si,Uint8Array),4));g.setAttribute('skinWeight',new THREE.BufferAttribute(dec(d.sw,Uint8Array),4,true));
  g.setIndex(new THREE.BufferAttribute(dec(d.ix,Uint16Array),1));g.computeBoundingSphere();g.boundingSphere.radius*=1.3;
  return ASG[id]={geo:g,piece:dec(d.c,Uint8Array)};}
function animalColors(id,pal){const G=animalGeo(id),pc=G.piece,out=new Float32Array(pc.length*3);for(let i=0;i<pc.length;i++){const c=pal[pc[i]];out[i*3]=c.r;out[i*3+1]=c.g;out[i*3+2]=c.b;}return new THREE.BufferAttribute(out,3);}
function smoothAnimal(id,g,a){const d=ANIM_SMOOTH[id];if(!SMOOTH_ANIMALS||!d)return false;
  g.updateMatrixWorld(true);const gi=new THREE.Matrix4().copy(g.matrixWorld).invert();const picked=[];
  g.traverse(o=>{if(!o.isMesh)return;const rel=new THREE.Matrix4().multiplyMatrices(gi,o.matrixWorld);if(animalFusePick(o,rel))picked.push(o);});
  if(picked.length!==d.np)return false;
  const pal=picked.map(o=>o.material.color.clone());const base=picked[0].material;
  const boneOf=n=>n==='root'?g:n==='head'?a.head:n.startsWith('leg')?a.legs[+n.slice(3)]:a.wings[+n.slice(4)];
  const bones=d.bones.map(boneOf);if(bones.some(b=>!b))return false;
  const inv=bones.map(b=>new THREE.Matrix4().multiplyMatrices(gi,b.matrixWorld).invert());
  for(const o of picked)o.parent.remove(o);
  const G=animalGeo(id),geo=new THREE.BufferGeometry();for(const k of['position','normal','skinIndex','skinWeight'])geo.setAttribute(k,G.geo.attributes[k]);geo.setIndex(G.geo.index);geo.boundingSphere=G.geo.boundingSphere;
  geo.setAttribute('color',animalColors(id,pal));
  const mk=id;const mat=AMAT[mk]||(AMAT[mk]=Object.assign(new THREE.MeshStandardMaterial({vertexColors:true,roughness:base.roughness,metalness:base.metalness,emissive:base.emissive.clone(),emissiveIntensity:base.emissiveIntensity}),{skinning:true}));
  const sm=new THREE.SkinnedMesh(geo,mat);sm.userData.keep=true;sm.userData.palette=pal;sm.userData.animal=id;sm.castShadow=true;sm.receiveShadow=true;g.add(sm);
  sm.bind(new THREE.Skeleton(bones,inv),new THREE.Matrix4());return true;}
'''.replace('__DATA__', data).replace('__CLASSIFY__', classify)
rep("function makeAnimal(id){\n", BUILD + "function makeAnimal(id){\n")
rep("g.traverse(o=>{if(o.isMesh)o.castShadow=true;});optimize(g);\n  return {g,legs,head,wings};}",
    "g.traverse(o=>{if(o.isMesh)o.castShadow=true;});smoothAnimal(id,g,{legs,head,wings});optimize(g);\n  return {g,legs,head,wings};}")
# tinting (pets, Transform-O-Matic) repaints the smooth skin's colors too
rep("function tintModel(g,main,second){let k=0;g.traverse(o=>{if(!o.isMesh||!o.material||!o.material.color)return;",
    "function tintModel(g,main,second){let k=0;g.traverse(o=>{if(o.isSkinnedMesh&&o.userData.palette&&o.userData.animal){const pal=o.userData.palette.map(c=>{const h={};c.getHSL(h);return h.l<.1?c.clone():c.clone().lerp(new THREE.Color(k++%5===3?second:main),.7);});o.geometry.setAttribute('color',animalColors(o.userData.animal,pal));return;}if(!o.isMesh||!o.material||!o.material.color)return;")
open(dst, 'w').write(s); print('ok', len(s))
