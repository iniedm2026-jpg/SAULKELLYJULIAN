// La 5.4 construye las 23 réplicas en pm-replicas. Evita preparar además
// las copias y proxies antiguos que quedarían ocultos, duplicando memoria.
export const PARCHES_54 = [
  {id:'orbita-conjunto-completo-54',buscar:'maxDistance:70,maxPolarAngle:',reemplazo:'maxDistance:1600,maxPolarAngle:'},
  {id:'compilacion-bajo-demanda-54',buscar:'HH(n).then(()=>{t.compileAsync&&',reemplazo:'HH(n).then(()=>{!window.__pmReplicasCAD&&t.compileAsync&&'},
  {
    id: 'copias-gestionadas-54',
    buscar: 'async function $H(n){',
    reemplazo: 'async function $H(n){if(window.__pmReplicasCAD){if(bn.ready||bn.building||!_e.ready||!rt.ready)return;bn.building=!0;window.__pmAntesGemelo&&window.__pmAntesGemelo(_e);const pmRoot=new vn;pmRoot.name="COPIAS_GESTIONADAS_PM54";n.add(pmRoot);Object.assign(bn,{root:pmRoot,pairs:[],meshes:[],small:[],stats:{sourceMeshes:_e.meshes.length,mergedMeshes:0,triangles:0,ms:0},ready:!0,building:!1});Ge({twinReady:!0,twinProgress:1});return;}',
  },
  {
    id: 'proxies-gestionados-54',
    buscar: 'async function HH(n){',
    reemplazo: 'async function HH(n){if(window.__pmReplicasCAD){Object.assign(si,{ready:!0,building:!1,leaves:[],stats:{pm54:!0}});window.__sim&&(window.__sim.leafLOD=si);return;}',
  },
];
