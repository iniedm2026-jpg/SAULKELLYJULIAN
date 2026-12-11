import { conectarFirefox } from "./bidi.mjs";
const b = await conectarFirefox();
try {
  const t = n => b.evalApp(`(() => { const e = [...document.querySelectorAll('[data-control-name="${n}"]')].find(x => x.getBoundingClientRect().width > 0); return e ? e.innerText.trim() : null; })()`);
  console.log("título:", await t("lblOfiTit"), "| msg:", await t("lblOfiMsg"), "| guardar:", await t("btnOfiGuardar"));
  await b.evalApp(`document.querySelector('[data-control-name="lblOfiMsg"]')?.scrollIntoView({block:'center'})`);
  await new Promise(s => setTimeout(s, 1200));
  await b.captura("capturas/_estado_ff.png");
} finally { await b.cerrar(); }
