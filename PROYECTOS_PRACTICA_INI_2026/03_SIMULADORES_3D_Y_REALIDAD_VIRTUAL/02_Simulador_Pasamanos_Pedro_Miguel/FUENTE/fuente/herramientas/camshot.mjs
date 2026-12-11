// Renderiza la escena desde una cámara arbitraria (coordenadas locales de la esclusa) y guarda PNG.
import fs from 'node:fs';
export async function camShot(b, file, posL, tgtL, { fov = 55, w = 1600, h = 900 } = {}) {
  const data = await b.eval(`(()=>{const T=__sim.THREE,S=__sim,F=S.lock.frame;const cam=new T.PerspectiveCamera(${fov},${w}/${h},0.1,2000);
  const p=new T.Vector3(...${JSON.stringify(posL)}).applyMatrix4(F), t=new T.Vector3(...${JSON.stringify(tgtL)}).applyMatrix4(F);
  cam.position.copy(p);cam.lookAt(t);cam.updateMatrixWorld();const gl=S.three.gl;const sky=S.pm&&S.pm.entorno&&S.pm.entorno.sky;const sp=sky?sky.position.clone():null;if(sky){sky.position.copy(p);sky.updateMatrixWorld();}const sz=gl.getSize(new T.Vector2());gl.render(S.three.scene,cam);const url=gl.domElement.toDataURL('image/png');if(sky){sky.position.copy(sp);sky.updateMatrixWorld();}return url;})()`);
  fs.writeFileSync(file, Buffer.from(data.split(',')[1], 'base64'));
}
