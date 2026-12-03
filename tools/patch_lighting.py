# v45 lighting: soft sky sheen, gentle shading under things, warmer sun, cooler shadows.
# Pure shader math added to three.js's own lighting, so it works on every device.
import sys
src, dst = sys.argv[1], sys.argv[2]
RIM = sys.argv[3] if len(sys.argv) > 3 else '0.55'
UNDER = sys.argv[4] if len(sys.argv) > 4 else '0.62'
s = open(src).read()
CODE = r'''/* ================= v45 lighting: game-style soft light =================
   1) Edges catch a soft glow of sky color (like a real game engine's sky reflections).
   2) Undersides and downward faces get a bit darker (soft, fake ambient occlusion).
   3) Sun a little warmer and stronger, shadows a little cooler. Follows time of day and weather. */
THREE.ShaderChunk.lights_fragment_end+=`
#if defined( STANDARD ) && NUM_HEMI_LIGHTS > 0
{
  vec3 wN45=inverseTransformDirection(geometry.normal,viewMatrix);
  float up45=wN45.y*.5+.5;
  vec3 sky45=mix(hemisphereLights[0].groundColor,hemisphereLights[0].skyColor,up45);
  float fr45=pow(1.0-clamp(dot(geometry.normal,geometry.viewDir),0.,1.),3.0);
  reflectedLight.indirectSpecular+=sky45*fr45*(1.0-material.specularRoughness*.55)*__RIM__;
  reflectedLight.indirectDiffuse*=mix(__UNDER__,1.0,smoothstep(0.,.75,up45));
  reflectedLight.directDiffuse*=mix(.92,1.,smoothstep(0.,.6,up45));
}
#endif`;
{const _us=updateSky;updateSky=function(){_us();const day=sun.color.getHex()===0xfff1dc;
  sun.intensity*=1.1;hemi.intensity*=.92;if(day){sun.color.setHex(0xffe9c6);hemi.color.setHex(0xc9e2ff);}};}
sun.shadow.normalBias=.03;sun.shadow.bias=-.0003;
'''.replace('__RIM__', RIM).replace('__UNDER__', UNDER)
marker = "let last=performance.now();"
assert s.count(marker) == 1
s = s.replace(marker, CODE + marker)
open(dst, 'w').write(s)
print('ok')
