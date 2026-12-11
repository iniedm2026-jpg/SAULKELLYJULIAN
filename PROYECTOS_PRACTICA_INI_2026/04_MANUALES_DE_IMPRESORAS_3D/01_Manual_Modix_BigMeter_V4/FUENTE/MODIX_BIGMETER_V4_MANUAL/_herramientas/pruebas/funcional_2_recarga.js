// Tras recargar la página: los datos registrados deben seguir ahí.
const R = {};
const reg = MDX.store.get('mant.reg', {}), bit = MDX.store.get('bitacora', []), ver = MDX.store.get('ver.estado', {}), bm = MDX.store.get('marcadores', null);
R.calendario_persiste = Object.keys(reg).length === 1 ? 'OK' : 'FALLA ' + Object.keys(reg).length;
R.bitacora_persiste = bit.length === 1 ? 'OK' : 'FALLA ' + bit.length;
R.verificar_persiste = Object.values(ver).some((v) => v.val === 'Valor de prueba') ? 'OK' : 'FALLA';
R.marcadores_persisten = JSON.stringify(bm || MDX.store.keys().filter((k) => /marc|bm/i.test(k)));
R.marca = MDX.store.get('qa.marca', null);
// Restauración de respaldo: simula la lectura de un archivo JSON exportado
const respaldo = { app: 'Manual Modix BIG-Meter V4', version: MDX.version, fecha: new Date().toISOString(), datos: { bitacora: bit.concat([{ id: 'r1', fecha: MDX.today(), tipo: 'Inspección', comp: 'General', desc: 'Registro restaurado', resp: 'QA' }]) } };
const rf = MDX.readFile; MDX.readFile = (acc, cb) => cb(JSON.stringify(respaldo));
MDX.restoreAll(['bitacora'], () => {}); await dormir(200);
const btn = document.querySelector('.modal-backdrop .btn.primary, .modal-backdrop .btn.danger'); if (btn) btn.click(); await dormir(200);
MDX.readFile = rf;
R.respaldo_restaura = MDX.store.get('bitacora', []).length === 2 ? 'OK' : 'FALLA ' + MDX.store.get('bitacora', []).length;
return R;
