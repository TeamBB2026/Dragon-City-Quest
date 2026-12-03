function animalFusePick(o,rel){const t=o.geometry&&o.geometry.type;if(!o.isMesh||o.isSkinnedMesh||(t!=='SphereGeometry'&&t!=='CylinderGeometry')||o.userData.fluke||o.userData.keep||!o.material||Array.isArray(o.material))return false;
  if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();const bb=o.geometry.boundingBox,sz=new THREE.Vector3().subVectors(bb.max,bb.min),sc=new THREE.Vector3();rel.decompose(new THREE.Vector3(),new THREE.Quaternion(),sc);
  const e=[Math.abs(sz.x*sc.x),Math.abs(sz.y*sc.y),Math.abs(sz.z*sc.z)].sort((a,b)=>a-b);const hsl={};o.material.color.getHSL(hsl);
  return e[2]>=.06&&e[0]>=.028&&!(hsl.l<.12&&e[2]<.1);}
