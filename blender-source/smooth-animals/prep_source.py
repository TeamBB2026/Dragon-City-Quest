# Edits to the game's own animal code that the smooth-animal converter builds on:
#  - manes and tails stay as separate hair (not melted into the body)
#  - big cartoon eyes (white eyeball, big pupil, shine) on every animal, kept on top of the skin
#  - bigger heads (with their ears, horns, antlers), most for the horse, unicorn and deer
# Usage: python3 prep_source.py <v46 game html> <edited game html> <export test html>
import sys
src, dst, test = sys.argv[1:4]
s = open(src).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)

# --- hair stays separate
rep("RAINBOW.forEach((c,i)=>{const t=i/5;ell(g,S(c),.06,.12,.1,0,q.by+.25+t*.75,.55+t*.3-.15);});",
    "RAINBOW.forEach((c,i)=>{const t=i/5;ell(g,S(c),.06,.12,.1,0,q.by+.25+t*.75,.55+t*.3-.15).userData.keep=true;});")
rep("RAINBOW.forEach((c,i)=>{const t=ell(g,S(c),.05,.05,.35,(i-2.5)*.03,q.by-.05-i*.03,-.95);t.rotation.x=.7;});",
    "RAINBOW.forEach((c,i)=>{const t=ell(g,S(c),.05,.05,.35,(i-2.5)*.03,q.by-.05-i*.03,-.95);t.rotation.x=.7;t.userData.keep=true;});")
rep("for(let i=0;i<6;i++){const t=i/5;ell(g,S(0x2a1a10),.05,.12,.1,0,q.by+.25+t*.75,.55+t*.3-.15);}const t2=ell(g,S(0x2a1a10),.07,.07,.4,0,q.by,-.95);t2.rotation.x=.7;",
    "for(let i=0;i<6;i++){const t=i/5;ell(g,S(0x2a1a10),.05+.02,.12*1.15,.1,0,q.by+.25+t*.75,.55+t*.3-.15).userData.keep=true;}const t2=ell(g,S(0x2a1a10),.07,.07,.4,0,q.by,-.95);t2.rotation.x=.7;t2.userData.keep=true;")

# --- cartoon eye maker + per-animal head size
rep("const black=S(0x151515),eyeM=std(0x111111,{roughness:.2});",
    "const black=S(0x151515),eyeM=std(0x111111,{roughness:.2});\n"
    "  const HEADS={horse:1.5,unicorn:1.5,deer:1.35,goldDeer:1.35,cow:1.25,fox:1.3,tiger:1.2,sheep:1.3,pig:1.15,bunny:1.2,panda:1.1},HS=HEADS[id]||1;\n"
    "  const EYE_W=std(0xffffff,{roughness:.35}),EYE_P=std(0x161616,{roughness:.15}),EYE_H=new THREE.MeshBasicMaterial({color:0xffffff});\n"
    "  function cEye(par,x,y,z,r,nx,ny,nz,iris){const n=new V3(nx,ny,nz).normalize();const k=o=>{o.userData.keep=true;return o;};\n"
    "    k(ell(par,iris?std(iris,{roughness:.3}):EYE_W,r,r*1.1,r,x,y,z));const pp=new V3(x,y,z).addScaledVector(n,r*.55);k(ell(par,EYE_P,r*.62,r*.72,r*.62,pp.x,pp.y,pp.z));\n"
    "    const hp=new V3(x,y,z).addScaledVector(n,r*.95);k(ell(par,EYE_H,r*.2,r*.2,r*.2,hp.x+(x>0?-1:1)*r*.15,hp.y+r*.3,hp.z));}")
rep("    const hg=new THREE.Group();hg.position.set(0,by+o.neck,o.body[2]*.92+o.head*.4);g.add(hg);\n    if(o.neck>.15)bone(g,bm,new V3(0,by+o.body[1]*.3,o.body[2]*.65),hg.position.clone(),o.head*.5);",
    "    const hg=new THREE.Group();hg.position.set(0,by+o.neck,o.body[2]*.92+o.head*.4*HS);g.add(hg);\n    if(o.neck>.15)bone(g,bm,new V3(0,by+o.body[1]*.3,o.body[2]*.65),hg.position.clone(),o.head*.5*Math.sqrt(HS));")
rep("    for(const s of[-1,1])ell(hg,eyeM,o.head*.12,o.head*.14,o.head*.08,s*o.head*.5,o.head*.2,o.head*.55);\n    head=hg;return {hg,by,bm};}",
    "    for(const s of[-1,1])cEye(hg,s*o.head*.42,o.head*.2,o.head*.7,o.head*.2,s*.62,.25,.75);\n    hg.scale.setScalar(HS);head=hg;return {hg,by,bm};}")
rep("for(const s of[-1,1])ell(head,eyeM,.02,.02,.02,s*.07,.04,.1);", "for(const s of[-1,1])cEye(head,s*.07,.045,.1,.036,s*.6,.3,.75);")
rep("for(const s of[-1,1])ell(head,std(id==='owl'?0xffc21a:0x111111,{roughness:.2}),C3[2]*.16,C3[2]*.16,C3[2]*.1,s*C3[2]*.3,C3[2]*.15,C3[2]*.55);",
    "for(const s of[-1,1])cEye(head,s*C3[2]*.3,C3[2]*.15,C3[2]*.52,C3[2]*.2,s*.5,.2,.85,id==='owl'?0xffc21a:null);")
rep("ell(g,eyeM,.15,.15,.1,s*2,-.2,5.4);}", "cEye(g,s*2.05,-.2,5.4,.32,s*.8,.1,.6);}")
rep("for(const s of[-1,1])ell(g,eyeM,.04,.04,.03,s*.27,.08,1.05);", "for(const s of[-1,1])cEye(g,s*.26,.08,1.05,.075,s*.7,.25,.65);")
rep("for(const s of[-1,1])ell(head,std(0x111111),.02,.02,.02,s*.07,.02,.08);", "for(const s of[-1,1])cEye(head,s*.07,.025,.075,.034,s*.65,.25,.7);")
open(dst, 'w').write(s)
# export copy: skip merging so the pieces can be read, and expose the builder
t = s.replace("g.traverse(o=>{if(o.isMesh)o.castShadow=true;});optimize(g);\n  return {g,legs,head,wings};}",
              "g.traverse(o=>{if(o.isMesh)o.castShadow=true;});if(!window.__NOOPT)optimize(g);\n  return {g,legs,head,wings};}")
t = t.replace("let last=performance.now();", "window.__DBG={makeAnimal,scene,camera,renderer,P};let last=performance.now();", 1)
open(test, 'w').write(t)
print('ok')
