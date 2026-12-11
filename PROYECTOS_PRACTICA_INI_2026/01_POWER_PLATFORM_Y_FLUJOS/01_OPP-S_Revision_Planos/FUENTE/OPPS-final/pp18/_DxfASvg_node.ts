// Office Script: DxfASvg
// Recibe un archivo DXF (ASCII) en base64 y devuelve un JSON con el SVG del símbolo, listo para la pantalla «Símbolos del editor» de OPP-S.
// Se ejecuta desde Power Automate (flujo OPPSdxfASvg) con la acción «Ejecutar script» de Excel Online (Business).
// Convierte: LINE, LWPOLYLINE y POLYLINE (con arcos), CIRCLE, ARC, ELLIPSE, SPLINE, SOLID/TRACE, HATCH sólido, TEXT, MTEXT,
// ATTRIB, WIPEOUT e INSERT (bloques anidados, escalados, girados y en espejo). Ignora cotas, puntos y capas apagadas o inmovilizadas.
// Todo queda en negro sobre blanco, con el dibujo ajustado a un cuadro de 100 unidades.

interface Par { c: number; v: string; }
interface Ent { tipo: string; capa: string; pares: Par[]; hijos: Ent[]; }
interface Bloque { nombre: string; bx: number; by: number; ents: Ent[]; }
interface M { a: number; b: number; c: number; d: number; e: number; f: number; }
interface Punto { x: number; y: number; }
interface Texto { x: number; y: number; alto: number; giro: number; ancla: string; base: string; texto: string; espejo: boolean; }
interface Figura { tipo: string; pts: Punto[]; cerrada: boolean; relleno: boolean; ancho: number; texto: Texto | null; blanco: boolean; }

function main(workbook: ExcelScript.Workbook, dxfBase64: string): string {
    let resultado: string;
    try {
        // Power Automate puede entregar el archivo en base64 (lo normal) o ya decodificado como texto (cuando viene del
        // campo de archivo del disparador de Power Apps). Si ya es texto DXF se usa tal cual.
        const entrada: string = dxfBase64 || "";
        const inicio: string = entrada.slice(0, 400);
        const esTexto: boolean = /(^|[\r\n])\s*0\s*[\r\n]+\s*SECTION/.test(inicio) || inicio.indexOf("AutoCAD Binary DXF") === 0;
        const r = convertir(esTexto ? entrada : bytesATexto(base64ABytes(entrada)));
        resultado = JSON.stringify({ ok: r.ok, mensaje: r.mensaje, svg: r.svg, figuras: r.figuras, omitidas: r.omitidas,
                                     diag: (esTexto ? "texto" : "base64") + " | " + entrada.length + " | " + inicio.slice(0, 40).replace(/[\r\n]+/g, "/") });
    } catch (e) {
        resultado = JSON.stringify({ ok: false, mensaje: "No se pudo leer el DXF: " + String(e), svg: "" });
    }
    return resultado;
}

// ------------------------------------------------------------------ lectura
function convertir(texto: string): { ok: boolean; mensaje: string; svg: string; figuras: number; omitidas: string } {
    if (texto.indexOf("AutoCAD Binary DXF") === 0) {
        return { ok: false, mensaje: "El DXF está en formato binario. En AutoCAD, guárdelo como DXF de texto (ASCII).", svg: "", figuras: 0, omitidas: "" };
    }
    const lineas: string[] = texto.split(/\r\n|\r|\n/);
    const pares: Par[] = [];
    for (let i = 0; i + 1 < lineas.length; i += 2) {
        const c = parseInt(lineas[i].trim(), 10);
        if (isNaN(c)) {
            return { ok: false, mensaje: "El archivo no parece un DXF de texto (ASCII).", svg: "", figuras: 0, omitidas: "" };
        }
        pares.push({ c: c, v: lineas[i + 1] });
    }
    // Secciones
    const capasOcultas: string[] = [];
    const bloques: Bloque[] = [];
    let entidades: Ent[] = [];
    let i = 0;
    while (i < pares.length) {
        if (pares[i].c === 0 && pares[i].v.trim() === "SECTION" && i + 1 < pares.length && pares[i + 1].c === 2) {
            const nombre = pares[i + 1].v.trim();
            let j = i + 2;
            const sec: Par[] = [];
            while (j < pares.length && !(pares[j].c === 0 && pares[j].v.trim() === "ENDSEC")) { sec.push(pares[j]); j++; }
            if (nombre === "TABLES") leerCapas(sec, capasOcultas);
            if (nombre === "BLOCKS") leerBloques(sec, bloques);
            if (nombre === "ENTITIES") entidades = agrupar(sec);
            i = j + 1;
        } else {
            i++;
        }
    }
    if (entidades.length === 0) {
        return { ok: false, mensaje: "El DXF no tiene dibujo (sección ENTITIES vacía).", svg: "", figuras: 0, omitidas: "" };
    }
    // Geometría en coordenadas del dibujo
    const figuras: Figura[] = [];
    const omitidas: string[] = [];
    const ident: M = { a: 1, b: 0, c: 0, d: 1, e: 0, f: 0 };
    for (const e of entidades) dibujar(e, ident, bloques, capasOcultas, figuras, omitidas, 0, "0");
    if (figuras.length === 0) {
        return { ok: false, mensaje: "No se encontró nada que dibujar (solo cotas, puntos o capas ocultas).", svg: "", figuras: 0, omitidas: unicos(omitidas) };
    }
    const svg = armarSvg(figuras);
    if (svg.length > 18000) {
        let version = "";
        for (let k = 0; k + 1 < pares.length; k++) if (pares[k].c === 9 && pares[k].v.trim() === "$ACADVER") { version = pares[k + 1].v.trim(); break; }
        const antigua = version !== "" && version < "AC1015";
        return { ok: false, svg: "", figuras: figuras.length, omitidas: unicos(omitidas),
                 mensaje: antigua ? "El DXF es de una versión antigua (R12) y los sombreados llegan partidos en cientos de piezas. En AutoCAD, guárdelo como «AutoCAD 2018 DXF»."
                                  : "El dibujo es demasiado complejo para un símbolo (" + svg.length + " caracteres). Simplifíquelo en AutoCAD (menos curvas y textos, sin sombreados de trama)." };
    }
    return { ok: true, mensaje: "Convertido desde AutoCAD (" + figuras.length + " elementos).", svg: svg, figuras: figuras.length, omitidas: unicos(omitidas) };
}

function unicos(lista: string[]): string {
    const vistos: string[] = [];
    for (const x of lista) if (vistos.indexOf(x) < 0) vistos.push(x);
    return vistos.join(", ");
}

function leerCapas(sec: Par[], ocultas: string[]): void {
    let enCapa = false;
    let nombre = "";
    let color = 0;
    let banderas = 0;
    const cerrar = (): void => {
        if (enCapa && (color < 0 || (banderas & 1) === 1)) ocultas.push(nombre.toUpperCase());
    };
    for (const p of sec) {
        if (p.c === 0) {
            cerrar();
            enCapa = p.v.trim() === "LAYER";
            nombre = ""; color = 0; banderas = 0;
        } else if (enCapa) {
            if (p.c === 2) nombre = p.v.trim();
            if (p.c === 62) color = parseInt(p.v, 10);
            if (p.c === 70) banderas = parseInt(p.v, 10);
        }
    }
    cerrar();
}

function leerBloques(sec: Par[], bloques: Bloque[]): void {
    let i = 0;
    while (i < sec.length) {
        if (sec[i].c === 0 && sec[i].v.trim() === "BLOCK") {
            let nombre = "";
            let bx = 0;
            let by = 0;
            let j = i + 1;
            while (j < sec.length && sec[j].c !== 0) {
                if (sec[j].c === 2) nombre = sec[j].v.trim();
                if (sec[j].c === 10) bx = num(sec[j].v);
                if (sec[j].c === 20) by = num(sec[j].v);
                j++;
            }
            const cuerpo: Par[] = [];
            while (j < sec.length && !(sec[j].c === 0 && sec[j].v.trim() === "ENDBLK")) { cuerpo.push(sec[j]); j++; }
            bloques.push({ nombre: nombre.toUpperCase(), bx: bx, by: by, ents: agrupar(cuerpo) });
            i = j + 1;
        } else {
            i++;
        }
    }
}

// Agrupa los pares en entidades; VERTEX/ATTRIB quedan como hijos de POLYLINE/INSERT hasta SEQEND.
function agrupar(sec: Par[]): Ent[] {
    const lista: Ent[] = [];
    let actual: Ent | null = null;
    let padre: Ent | null = null;
    for (const p of sec) {
        if (p.c === 0) {
            const tipo = p.v.trim();
            if (tipo === "SEQEND") { padre = null; actual = null; continue; }
            const e: Ent = { tipo: tipo, capa: "0", pares: [], hijos: [] };
            if ((tipo === "VERTEX" || tipo === "ATTRIB") && padre) {
                padre.hijos.push(e);
            } else {
                lista.push(e);
                padre = (tipo === "POLYLINE" || tipo === "INSERT") ? e : null;
            }
            actual = e;
        } else if (actual) {
            if (p.c === 8) actual.capa = p.v.trim();
            actual.pares.push(p);
        }
    }
    return lista;
}

function num(v: string): number {
    const n = parseFloat(v);
    return isNaN(n) ? 0 : n;
}
function val(e: Ent, c: number, def: number): number {
    for (const p of e.pares) if (p.c === c) return num(p.v);
    return def;
}
function txt(e: Ent, c: number): string {
    for (const p of e.pares) if (p.c === c) return p.v;
    return "";
}
function todos(e: Ent, c: number): number[] {
    const r: number[] = [];
    for (const p of e.pares) if (p.c === c) r.push(num(p.v));
    return r;
}

// ------------------------------------------------------------------ transformaciones
function mult(m: M, n: M): M {
    return { a: m.a * n.a + m.c * n.b, b: m.b * n.a + m.d * n.b, c: m.a * n.c + m.c * n.d, d: m.b * n.c + m.d * n.d,
             e: m.a * n.e + m.c * n.f + m.e, f: m.b * n.e + m.d * n.f + m.f };
}
function ap(m: M, x: number, y: number): Punto {
    return { x: m.a * x + m.c * y + m.e, y: m.b * x + m.d * y + m.f };
}
// Sistema de coordenadas del objeto: con extrusión (0,0,-1) el eje X queda invertido.
function ocs(e: Ent): M {
    const z = val(e, 230, 1);
    return z < 0 ? { a: -1, b: 0, c: 0, d: 1, e: 0, f: 0 } : { a: 1, b: 0, c: 0, d: 1, e: 0, f: 0 };
}

// ------------------------------------------------------------------ entidades → figuras
function dibujar(e: Ent, m0: M, bloques: Bloque[], ocultas: string[], figs: Figura[], omit: string[], nivel: number, capaPadre: string): void {
    const capa = e.capa === "0" ? capaPadre : e.capa;
    if (ocultas.indexOf(capa.toUpperCase()) >= 0) return;
    if (val(e, 60, 0) === 1) return;                       // invisible
    const t = e.tipo;
    const m = mult(m0, ocs(e));
    if (t === "LINE") {
        figs.push(linea([ap(m, val(e, 10, 0), val(e, 20, 0)), ap(m, val(e, 11, 0), val(e, 21, 0))], false, 0));
    } else if (t === "LWPOLYLINE") {
        const xs = todos(e, 10);
        const ys = todos(e, 20);
        const bul: number[] = [];
        // los bulges (42) van detrás de cada vértice; si un vértice no tiene, vale 0
        let k = -1;
        for (const p of e.pares) {
            if (p.c === 10) { k++; bul[k] = 0; }
            if (p.c === 42 && k >= 0) bul[k] = num(p.v);
        }
        const cerrada = (val(e, 70, 0) & 1) === 1;
        const pts: Punto[] = [];
        for (let i = 0; i < xs.length; i++) pts.push({ x: xs[i], y: ys[i] });
        figs.push(linea(trazarBulges(pts, bul, cerrada).map(p => ap(m, p.x, p.y)), cerrada, val(e, 43, 0)));
    } else if (t === "POLYLINE") {
        const banderas = val(e, 70, 0);
        if ((banderas & (16 | 64)) !== 0) { omit.push("malla 3D"); return; }
        const pts: Punto[] = [];
        const bul: number[] = [];
        for (const v of e.hijos) {
            if ((val(v, 70, 0) & 16) !== 0) continue;      // vértices de control de curvas
            pts.push({ x: val(v, 10, 0), y: val(v, 20, 0) });
            bul.push(val(v, 42, 0));
        }
        const cerrada = (banderas & 1) === 1;
        figs.push(linea(trazarBulges(pts, bul, cerrada).map(p => ap(m, p.x, p.y)), cerrada, val(e, 40, 0)));
    } else if (t === "CIRCLE") {
        figs.push(linea(arco(val(e, 10, 0), val(e, 20, 0), val(e, 40, 0), 0, 360).map(p => ap(m, p.x, p.y)), true, 0));
    } else if (t === "ARC") {
        let a1 = val(e, 50, 0);
        let a2 = val(e, 51, 0);
        if (a2 <= a1) a2 += 360;
        figs.push(linea(arco(val(e, 10, 0), val(e, 20, 0), val(e, 40, 0), a1, a2).map(p => ap(m, p.x, p.y)), false, 0));
    } else if (t === "ELLIPSE") {
        const cx = val(e, 10, 0), cy = val(e, 20, 0), mx = val(e, 11, 0), my = val(e, 21, 0), r = val(e, 40, 1);
        let p1 = val(e, 41, 0), p2 = val(e, 42, Math.PI * 2);
        if (p2 <= p1) p2 += Math.PI * 2;
        const pts: Punto[] = [];
        const n = Math.max(8, Math.ceil((p2 - p1) / (Math.PI * 2) * 48));
        for (let i = 0; i <= n; i++) {
            const u = p1 + (p2 - p1) * i / n;
            pts.push({ x: cx + mx * Math.cos(u) - my * r * Math.sin(u), y: cy + my * Math.cos(u) + mx * r * Math.sin(u) });
        }
        // La elipse se define en coordenadas del mundo (sin OCS)
        const entera = Math.abs(p2 - p1 - Math.PI * 2) < 1e-6;
        figs.push(linea(pts.map(p => ap(m0, p.x, p.y)), entera, 0));
    } else if (t === "SPLINE") {
        const pts = spline(e);
        if (pts.length > 1) figs.push(linea(pts.map(p => ap(m0, p.x, p.y)), (val(e, 70, 0) & 1) === 1, 0));
    } else if (t === "SOLID" || t === "TRACE") {
        const q = [ap(m, val(e, 10, 0), val(e, 20, 0)), ap(m, val(e, 11, 0), val(e, 21, 0)), ap(m, val(e, 13, val(e, 12, 0)), val(e, 23, val(e, 22, 0))), ap(m, val(e, 12, 0), val(e, 22, 0))];
        figs.push({ tipo: "poli", pts: q, cerrada: true, relleno: true, ancho: 0, texto: null, blanco: false });
    } else if (t === "HATCH") {
        const solido = val(e, 70, 0) === 1;
        if (!solido) { omit.push("sombreado de trama"); return; }
        for (const anillo of contornosHatch(e)) {
            figs.push({ tipo: "poli", pts: anillo.map(p => ap(m, p.x, p.y)), cerrada: true, relleno: true, ancho: 0, texto: null, blanco: false });
        }
    } else if (t === "WIPEOUT") {
        omit.push("coberturas (wipeout)");                     // en el editor quedaría como un cuadro con marco
    } else if (t === "ATTDEF") {
        return;                                                // la definición del atributo no se dibuja; sí el ATTRIB de la inserción
    } else if (t === "TEXT" || t === "ATTRIB") {
        if (t === "ATTRIB" && (val(e, 70, 0) & 1) === 1) return;   // atributo invisible
        const h = val(e, 72, 0), v = val(e, 73, t === "ATTRIB" ? val(e, 74, 0) : 0);
        const usa11 = h !== 0 || v !== 0;
        const x = usa11 ? val(e, 11, val(e, 10, 0)) : val(e, 10, 0);
        const y = usa11 ? val(e, 21, val(e, 20, 0)) : val(e, 20, 0);
        const ancla = h === 1 || h === 4 ? "middle" : h === 2 ? "end" : "start";
        const base = h === 4 ? "middle" : v === 3 ? "top" : v === 2 ? "middle" : v === 1 ? "bottom" : "baseline";
        agregarTexto(figs, m, x, y, val(e, 40, 1), val(e, 50, 0), ancla, base, limpiarTexto(txt(e, 1)));
    } else if (t === "MTEXT") {
        let contenido = "";
        for (const p of e.pares) if (p.c === 3 || p.c === 1) contenido += p.v;
        const adj = val(e, 71, 1);
        const ancla = [1, 4, 7].indexOf(adj) >= 0 ? "start" : [2, 5, 8].indexOf(adj) >= 0 ? "middle" : "end";
        const base = adj <= 3 ? "top" : adj <= 6 ? "middle" : "bottom";
        let giro = val(e, 50, 0);
        const dx = val(e, 11, 0), dy = val(e, 21, 0);
        if (dx !== 0 || dy !== 0) giro = Math.atan2(dy, dx) * 180 / Math.PI;
        const renglones = limpiarMtext(contenido).split("\n");
        const alto = val(e, 40, 1);
        // varias líneas: se apilan según el anclaje vertical
        const n = renglones.length;
        for (let k = 0; k < n; k++) {
            const desplaz = base === "top" ? k : base === "middle" ? k - (n - 1) / 2 : k - (n - 1);
            const rad = giro * Math.PI / 180;
            const ox = Math.sin(rad) * desplaz * alto * 1.5;
            const oy = -Math.cos(rad) * desplaz * alto * 1.5;
            agregarTexto(figs, m0, val(e, 10, 0) + ox, val(e, 20, 0) + oy, alto, giro, ancla, base, renglones[k]);
        }
    } else if (t === "INSERT") {
        if (nivel > 12) return;
        const nombre = txt(e, 2).trim().toUpperCase();
        let b: Bloque | null = null;
        for (const x of bloques) if (x.nombre === nombre) b = x;
        if (!b) { omit.push("bloque " + nombre); return; }
        const sx = val(e, 41, 1), sy = val(e, 42, 1), rot = val(e, 50, 0) * Math.PI / 180;
        const cols = Math.max(1, val(e, 70, 1)), filas = Math.max(1, val(e, 71, 1));
        const dc = val(e, 44, 0), df = val(e, 45, 0);
        for (let fi = 0; fi < filas; fi++) {
            for (let co = 0; co < cols; co++) {
                const cs = Math.cos(rot), sn = Math.sin(rot);
                const ox = co * dc, oy = fi * df;
                const tr: M = { a: cs * sx, b: sn * sx, c: -sn * sy, d: cs * sy,
                                e: val(e, 10, 0) + cs * ox - sn * oy, f: val(e, 20, 0) + sn * ox + cs * oy };
                const mb = mult(m, mult(tr, { a: 1, b: 0, c: 0, d: 1, e: -b.bx, f: -b.by }));
                for (const h of b.ents) dibujar(h, mb, bloques, ocultas, figs, omit, nivel + 1, capa);
            }
        }
        for (const a of e.hijos) dibujar(a, m0, bloques, ocultas, figs, omit, nivel + 1, capa);   // atributos (en coordenadas del mundo)
    } else if (t === "DIMENSION" || t === "LEADER" || t === "MULTILEADER" || t === "MLEADER" || t === "ACAD_TABLE") {
        omit.push("cotas y directrices");
    } else if (t === "POINT" || t === "VIEWPORT" || t === "XLINE" || t === "RAY" || t === "IMAGE" || t === "OLE2FRAME") {
        if (t === "IMAGE" || t === "OLE2FRAME") omit.push("imágenes");
    } else {
        omit.push(t);
    }
}

function linea(pts: Punto[], cerrada: boolean, ancho: number): Figura {
    return { tipo: "poli", pts: pts, cerrada: cerrada, relleno: false, ancho: ancho, texto: null, blanco: false };
}

function agregarTexto(figs: Figura[], m: M, x: number, y: number, alto: number, giroGrados: number, ancla: string, base: string, contenido: string): void {
    if (contenido.trim() === "") return;
    const p = ap(m, x, y);
    // el giro y la escala del texto se toman de la transformación acumulada
    const r = giroGrados * Math.PI / 180;
    const dir = { x: m.a * Math.cos(r) + m.c * Math.sin(r), y: m.b * Math.cos(r) + m.d * Math.sin(r) };
    const det = m.a * m.d - m.b * m.c;
    const escala = Math.sqrt(Math.abs(det));
    const giro = Math.atan2(dir.y, dir.x) * 180 / Math.PI;
    figs.push({ tipo: "texto", pts: [p], cerrada: false, relleno: true, ancho: 0, blanco: false,
                texto: { x: p.x, y: p.y, alto: alto * escala, giro: giro, ancla: ancla, base: base, texto: contenido, espejo: det < 0 } });
}

function limpiarTexto(s: string): string {
    return s.replace(/%%[cC]/g, "Ø").replace(/%%[dD]/g, "°").replace(/%%[pP]/g, "±").replace(/%%[uUoO]/g, "").replace(/%%%/g, "%");
}

function limpiarMtext(s: string): string {
    let r = s.replace(/\\P/g, "\n").replace(/\\~/g, " ");
    r = r.replace(/\\[ACcFfHhQqTtWwp][^;]*;/g, "");            // códigos con parámetro: \H2.5; \fArial|b0; ...
    r = r.replace(/\\[LlOoKk]/g, "");                          // subrayado, tachado
    r = r.replace(/\\S([^;]*);/g, (x: string, g: string) => g.replace(/[\^#\/]/g, "/"));
    r = r.replace(/\\U\+([0-9A-Fa-f]{4})/g, (x: string, g: string) => String.fromCharCode(parseInt(g, 16)));
    r = r.replace(/[{}]/g, "").replace(/\\\\/g, "\\");
    return limpiarTexto(r);
}

// Arco de circunferencia como puntos (grados, sentido antihorario).
function arco(cx: number, cy: number, r: number, a1: number, a2: number): Punto[] {
    const pts: Punto[] = [];
    const n = Math.max(6, Math.ceil((a2 - a1) / 360 * 48));
    for (let i = 0; i <= n; i++) {
        const a = (a1 + (a2 - a1) * i / n) * Math.PI / 180;
        pts.push({ x: cx + r * Math.cos(a), y: cy + r * Math.sin(a) });
    }
    return pts;
}

// Polilínea con «bulge» (arco entre vértices): tangente del cuarto del ángulo incluido.
function trazarBulges(pts: Punto[], bul: number[], cerrada: boolean): Punto[] {
    const out: Punto[] = [];
    const n = pts.length;
    if (n === 0) return out;
    const tramos = cerrada ? n : n - 1;
    out.push(pts[0]);
    for (let i = 0; i < tramos; i++) {
        const p = pts[i], q = pts[(i + 1) % n], b = bul[i] || 0;
        if (Math.abs(b) < 1e-9) { out.push(q); continue; }
        const ang = 4 * Math.atan(b);
        const dx = q.x - p.x, dy = q.y - p.y, cuerda = Math.sqrt(dx * dx + dy * dy);
        if (cuerda < 1e-12) { out.push(q); continue; }
        const r = cuerda / (2 * Math.sin(Math.abs(ang) / 2));
        const mx = (p.x + q.x) / 2, my = (p.y + q.y) / 2;
        const h = r * Math.cos(Math.abs(ang) / 2) * (b > 0 ? 1 : -1);
        const cx = mx - dy / cuerda * h, cy = my + dx / cuerda * h;
        const a1 = Math.atan2(p.y - cy, p.x - cx);
        const pasos = Math.max(4, Math.ceil(Math.abs(ang) / (Math.PI * 2) * 48));
        for (let k = 1; k <= pasos; k++) {
            const a = a1 + ang * k / pasos;
            out.push({ x: cx + r * Math.cos(a), y: cy + r * Math.sin(a) });
        }
    }
    if (cerrada) out.pop();
    return out;
}

// B-spline (De Boor) con nodos y pesos; si no hay puntos de control, usa los puntos de ajuste.
function spline(e: Ent): Punto[] {
    const grado = Math.round(val(e, 71, 3));
    const nodos = todos(e, 40);
    const xs = todos(e, 10), ys = todos(e, 20);
    const pesos = todos(e, 41);
    if (xs.length < 2 || nodos.length < xs.length + grado + 1) {
        const fx = todos(e, 11), fy = todos(e, 21);
        const pts: Punto[] = [];
        for (let i = 0; i < fx.length; i++) pts.push({ x: fx[i], y: fy[i] });
        return pts;
    }
    const n = xs.length;
    const t0 = nodos[grado], t1 = nodos[n];
    const pasos = Math.min(120, Math.max(16, n * 8));
    const out: Punto[] = [];
    for (let s = 0; s <= pasos; s++) {
        const t = s === pasos ? t1 - 1e-9 : t0 + (t1 - t0) * s / pasos;
        let k = grado;
        while (k < n - 1 && t >= nodos[k + 1]) k++;
        const dx: number[] = [], dy: number[] = [], dw: number[] = [];
        for (let j = 0; j <= grado; j++) {
            const w = pesos.length === n ? pesos[k - grado + j] : 1;
            dx.push(xs[k - grado + j] * w); dy.push(ys[k - grado + j] * w); dw.push(w);
        }
        for (let r = 1; r <= grado; r++) {
            for (let j = grado; j >= r; j--) {
                const i = k - grado + j;
                const den = nodos[i + grado - r + 1] - nodos[i];
                const al = den === 0 ? 0 : (t - nodos[i]) / den;
                dx[j] = (1 - al) * dx[j - 1] + al * dx[j];
                dy[j] = (1 - al) * dy[j - 1] + al * dy[j];
                dw[j] = (1 - al) * dw[j - 1] + al * dw[j];
            }
        }
        out.push({ x: dx[grado] / dw[grado], y: dy[grado] / dw[grado] });
    }
    return out;
}

// Contornos de un HATCH: polilíneas (con bulges) o aristas (línea, arco, elipse, spline).
function contornosHatch(e: Ent): Punto[][] {
    const anillos: Punto[][] = [];
    const ps = e.pares;
    let i = 0;
    while (i < ps.length && ps[i].c !== 91) i++;
    if (i >= ps.length) return anillos;
    const cantidad = parseInt(ps[i].v, 10);
    i++;
    for (let a = 0; a < cantidad && i < ps.length; a++) {
        while (i < ps.length && ps[i].c !== 92) i++;
        if (i >= ps.length) break;
        const tipo = parseInt(ps[i].v, 10); i++;
        const anillo: Punto[] = [];
        if ((tipo & 2) === 2) {                       // polilínea
            let conBulge = 0, cerrada = 0, nv = 0;
            while (i < ps.length && ps[i].c !== 93) { if (ps[i].c === 72) conBulge = parseInt(ps[i].v, 10); if (ps[i].c === 73) cerrada = parseInt(ps[i].v, 10); i++; }
            nv = parseInt(ps[i].v, 10); i++;
            const pts: Punto[] = []; const bul: number[] = [];
            for (let k = 0; k < nv; k++) {
                while (i < ps.length && ps[i].c !== 10) i++;
                const x = num(ps[i].v); i++;
                const y = num(ps[i].v); i++;
                let b = 0;
                if (conBulge && i < ps.length && ps[i].c === 42) { b = num(ps[i].v); i++; }
                pts.push({ x: x, y: y }); bul.push(b);
            }
            for (const p of trazarBulges(pts, bul, true)) anillo.push(p);
        } else {                                      // aristas
            while (i < ps.length && ps[i].c !== 93) i++;
            const na = parseInt(ps[i].v, 10); i++;
            for (let k = 0; k < na; k++) {
                while (i < ps.length && ps[i].c !== 72) i++;
                const te = parseInt(ps[i].v, 10); i++;
                const leer = (c: number): number => { while (i < ps.length && ps[i].c !== c) i++; const v = num(ps[i].v); i++; return v; };
                if (te === 1) {
                    const x1 = leer(10), y1 = leer(20), x2 = leer(11), y2 = leer(21);
                    anillo.push({ x: x1, y: y1 }, { x: x2, y: y2 });
                } else if (te === 2) {
                    const cx = leer(10), cy = leer(20), r = leer(40), a1 = leer(50), a2 = leer(51), ccw = leer(73);
                    let s = a1, f = a2;
                    if (f <= s) f += 360;
                    let pts = arco(cx, cy, r, s, f);
                    if (!ccw) pts = arco(cx, cy, r, -a1, -a1 + ((f - s))).map(p => ({ x: p.x, y: 2 * cy - p.y }));
                    for (const p of pts) anillo.push(p);
                } else if (te === 3) {
                    const cx = leer(10), cy = leer(20), mx = leer(11), my = leer(21), rr = leer(40);
                    let p1 = leer(50) * Math.PI / 180, p2 = leer(51) * Math.PI / 180; const ccw = leer(73);
                    if (p2 <= p1) p2 += Math.PI * 2;
                    for (let s = 0; s <= 24; s++) {
                        let u = p1 + (p2 - p1) * s / 24;
                        if (!ccw) u = -u;
                        anillo.push({ x: cx + mx * Math.cos(u) - my * rr * Math.sin(u), y: cy + my * Math.cos(u) + mx * rr * Math.sin(u) });
                    }
                } else if (te === 4) {
                    const grado = Math.round(leer(94));
                    leer(73); leer(74);
                    const nn = Math.round(leer(95)), nc = Math.round(leer(96));
                    const nodos: Par[] = [];
                    for (let q = 0; q < nn; q++) { while (ps[i].c !== 40) i++; nodos.push({ c: 40, v: ps[i].v }); i++; }
                    const ctrl: Par[] = [];
                    for (let q = 0; q < nc; q++) { while (ps[i].c !== 10) i++; ctrl.push({ c: 10, v: ps[i].v }); i++; ctrl.push({ c: 20, v: ps[i].v }); i++; }
                    const falsa: Ent = { tipo: "SPLINE", capa: "0", pares: [{ c: 71, v: String(grado) }].concat(nodos).concat(ctrl), hijos: [] };
                    for (const p of spline(falsa)) anillo.push(p);
                }
            }
        }
        if (anillo.length > 2) anillos.push(anillo);
    }
    return anillos;
}

function recorteWipeout(e: Ent): Punto[] {
    // Contorno en coordenadas de la imagen: origen (10,20), vectores U (11,21) y V (12,22), puntos de recorte 14/24 en píxeles con origen en el centro.
    const ox = val(e, 10, 0), oy = val(e, 20, 0), ux = val(e, 11, 1), uy = val(e, 21, 0), vx = val(e, 12, 0), vy = val(e, 22, 1);
    const xs = todos(e, 14), ys = todos(e, 24);
    const pts: Punto[] = [];
    for (let i = 0; i < xs.length; i++) {
        const u = xs[i] + 0.5, v = ys[i] + 0.5;
        pts.push({ x: ox + u * ux + v * vx, y: oy + u * uy + v * vy });
    }
    if (pts.length === 2) {
        const a = pts[0], b = pts[1];
        return [a, { x: b.x, y: a.y }, b, { x: a.x, y: b.y }];
    }
    return pts;
}

// ------------------------------------------------------------------ SVG
// Une líneas, arcos y polilíneas abiertas que se tocan en sus extremos; si el recorrido se cierra, queda como figura cerrada
// (así un cuadrado dibujado con 4 líneas recibe el interior blanco igual que una polilínea cerrada).
function unirTramos(figs: Figura[], tol: number): Figura[] {
    const fijas: Figura[] = [];
    const abiertas: Figura[] = [];
    for (const f of figs) {
        if (f.tipo === "poli" && !f.relleno && !f.cerrada && f.pts.length >= 2) abiertas.push({ tipo: f.tipo, pts: f.pts.slice(), cerrada: false, relleno: false, ancho: f.ancho, texto: null, blanco: false });
        else fijas.push(f);
    }
    const cerca = (a: Punto, b: Punto): boolean => Math.abs(a.x - b.x) <= tol && Math.abs(a.y - b.y) <= tol;
    const unidas: Figura[] = [];
    while (abiertas.length > 0) {
        const c = abiertas.shift() as Figura;
        let crecio = true;
        while (crecio && !(c.pts.length > 2 && cerca(c.pts[0], c.pts[c.pts.length - 1]))) {
            crecio = false;
            for (let i = 0; i < abiertas.length; i++) {
                const o = abiertas[i];
                const ini = c.pts[0], fin = c.pts[c.pts.length - 1], oi = o.pts[0], of = o.pts[o.pts.length - 1];
                if (cerca(fin, oi)) c.pts = c.pts.concat(o.pts.slice(1));
                else if (cerca(fin, of)) c.pts = c.pts.concat(o.pts.slice(0, -1).reverse());
                else if (cerca(ini, of)) c.pts = o.pts.slice(0, -1).concat(c.pts);
                else if (cerca(ini, oi)) c.pts = o.pts.slice(1).reverse().concat(c.pts);
                else continue;
                abiertas.splice(i, 1);
                crecio = true;
                break;
            }
        }
        if (c.pts.length > 2 && cerca(c.pts[0], c.pts[c.pts.length - 1])) { c.pts.pop(); c.cerrada = true; }
        unidas.push(c);
    }
    return fijas.concat(unidas);
}

function armarSvg(figsOriginales: Figura[]): string {
    let figs = figsOriginales;
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    const ampliar = (x: number, y: number): void => { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); };
    for (const f of figs) {
        if (f.tipo === "texto" && f.texto) {
            // caja aproximada del texto (ancho ≈ 0,6 de la altura por carácter)
            const t = f.texto;
            const largo = t.texto.length * t.alto * 0.62;
            const r = t.giro * Math.PI / 180;
            const ax = t.ancla === "middle" ? -largo / 2 : t.ancla === "end" ? -largo : 0;
            const ay = t.base === "top" ? -t.alto : t.base === "middle" ? -t.alto / 2 : t.base === "bottom" ? 0 : -0.2 * t.alto;
            for (const [u, v] of [[ax, ay], [ax + largo, ay], [ax, ay + t.alto], [ax + largo, ay + t.alto]]) {
                ampliar(t.x + u * Math.cos(r) - v * Math.sin(r), t.y + u * Math.sin(r) + v * Math.cos(r));
            }
        } else {
            for (const p of f.pts) ampliar(p.x, p.y);
        }
    }
    const w = Math.max(x1 - x0, 1e-9), h = Math.max(y1 - y0, 1e-9);
    const lado = Math.max(w, h);
    figs = unirTramos(figs, lado * 1e-4);
    const k = 92 / lado;                                     // el dibujo ocupa 92 de 100 y queda un margen para el trazo
    const W = w * k + 8, H = h * k + 8;
    const X = (x: number): number => (x - x0) * k + 4;
    const Y = (y: number): number => (y1 - y) * k + 4;        // el eje Y de AutoCAD sube; el del SVG baja
    const f2 = (n: number): string => { const s = (Math.round(n * 100) / 100).toFixed(2); return s.replace(/\.?0+$/, "") || "0"; };
    const trazo = 3.2;
    const partes: string[] = [];
    // 1) Fondo blanco de las figuras cerradas (como los símbolos estándar: interior blanco, borde negro). Va primero para no tapar los detalles.
    for (const f of figs) {
        if (f.tipo !== "poli" || !f.cerrada || f.relleno || f.pts.length < 3) continue;
        partes.push(`<path d="${trayecto(f, X, Y, f2)}" fill="#FFFFFF"/>`);
    }
    // 2) Trazos, rellenos sólidos y textos, en el orden del dibujo.
    for (const f of figs) {
        if (f.tipo === "texto" && f.texto) {
            const t = f.texto;
            const giro = -t.giro;
            const dy = t.base === "top" ? 0.8 : t.base === "middle" ? 0.35 : t.base === "bottom" ? -0.2 : 0;
            const tf = Math.abs(giro) > 0.01 ? ` transform="rotate(${f2(giro)} ${f2(X(t.x))} ${f2(Y(t.y))})"` : "";
            partes.push(`<text x="${f2(X(t.x))}" y="${f2(Y(t.y) + dy * t.alto * k)}" font-size="${f2(t.alto * k * 1.38)}" font-family="Arial" font-weight="bold" text-anchor="${t.ancla}" fill="#000000"${tf}>${escapar(t.texto)}</text>`);
            continue;
        }
        if (f.pts.length < 2) continue;
        const d = trayecto(f, X, Y, f2);
        if (f.relleno) {
            const color = f.blanco ? "#FFFFFF" : "#000000";
            partes.push(`<path d="${d}" fill="${color}" stroke="${color}" stroke-width="0.6"/>`);
        } else {
            const ancho = f.ancho > 0 ? Math.max(trazo, f.ancho * k) : trazo;
            partes.push(`<path d="${d}" fill="none" stroke="#000000" stroke-width="${f2(ancho)}" stroke-linecap="round" stroke-linejoin="round"/>`);
        }
    }
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${f2(W)} ${f2(H)}" width="${f2(W)}" height="${f2(H)}">` + partes.join("") + "</svg>";
}

function trayecto(f: Figura, X: (x: number) => number, Y: (y: number) => number, f2: (n: number) => string): string {
    let d = "M" + f2(X(f.pts[0].x)) + " " + f2(Y(f.pts[0].y));
    let ultimo = d;
    for (let i = 1; i < f.pts.length; i++) {
        const seg = "L" + f2(X(f.pts[i].x)) + " " + f2(Y(f.pts[i].y));
        if (seg !== ultimo) d += seg;
        ultimo = seg;
    }
    return f.cerrada ? d + "Z" : d;
}

function escapar(s: string): string {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

// ------------------------------------------------------------------ base64 y texto
const ALFABETO: string = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

function base64ABytes(texto: string): Uint8Array {
    const limpio: string = texto.replace(/^data:[^,]*,/, "").replace(/[^A-Za-z0-9+/]/g, "");
    const salida: Uint8Array = new Uint8Array(Math.floor(limpio.length * 3 / 4));
    let buffer = 0, bits = 0, n = 0;
    for (let i = 0; i < limpio.length; i++) {
        buffer = ((buffer << 6) | ALFABETO.indexOf(limpio.charAt(i))) & 0xffffff;
        bits += 6;
        if (bits >= 8) { bits -= 8; salida[n++] = (buffer >>> bits) & 0xff; }
    }
    return salida.subarray(0, n);
}

// UTF-8 (DXF de AutoCAD 2007 o posterior); si no es UTF-8 válido, se lee como Windows-1252.
function bytesATexto(b: Uint8Array): string {
    const partes: string[] = [];
    let i = 0, valido = true;
    const trozo: number[] = [];
    const volcar = (): void => { if (trozo.length) { partes.push(String.fromCharCode.apply(null, trozo)); trozo.length = 0; } };
    while (i < b.length) {
        const c = b[i];
        let cp = c, largo = 1;
        if (c >= 0xf0) { cp = ((c & 7) << 18) | ((b[i + 1] & 63) << 12) | ((b[i + 2] & 63) << 6) | (b[i + 3] & 63); largo = 4; }
        else if (c >= 0xe0) { cp = ((c & 15) << 12) | ((b[i + 1] & 63) << 6) | (b[i + 2] & 63); largo = 3; }
        else if (c >= 0xc0) { cp = ((c & 31) << 6) | (b[i + 1] & 63); largo = 2; }
        else if (c >= 0x80) { valido = false; break; }
        for (let k = 1; k < largo; k++) if (i + k >= b.length || (b[i + k] & 0xc0) !== 0x80) valido = false;
        if (!valido) break;
        if (cp > 0xffff) { cp -= 0x10000; trozo.push(0xd800 + (cp >> 10), 0xdc00 + (cp & 0x3ff)); } else trozo.push(cp);
        if (trozo.length > 8000) volcar();
        i += largo;
    }
    volcar();
    if (valido) return partes.join("");
    const w1252: number[] = [0x20ac, 0x81, 0x201a, 0x192, 0x201e, 0x2026, 0x2020, 0x2021, 0x2c6, 0x2030, 0x160, 0x2039, 0x152, 0x8d, 0x17d, 0x8f,
        0x90, 0x2018, 0x2019, 0x201c, 0x201d, 0x2022, 0x2013, 0x2014, 0x2dc, 0x2122, 0x161, 0x203a, 0x153, 0x9d, 0x17e, 0x178];
    const r: string[] = [];
    const t: number[] = [];
    for (let j = 0; j < b.length; j++) {
        const c = b[j];
        t.push(c >= 0x80 && c < 0xa0 ? w1252[c - 0x80] : c);
        if (t.length > 8000) { r.push(String.fromCharCode.apply(null, t)); t.length = 0; }
    }
    if (t.length) r.push(String.fromCharCode.apply(null, t));
    return r.join("");
}

export { main, convertir };
