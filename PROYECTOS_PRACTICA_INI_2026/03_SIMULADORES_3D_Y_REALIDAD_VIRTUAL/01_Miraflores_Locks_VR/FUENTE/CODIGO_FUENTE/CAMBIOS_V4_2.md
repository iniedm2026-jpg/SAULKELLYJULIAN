# MIRAFLORES LOCKS SIMULATOR 4.2 · Precisión y detalle (2026-11-23)

La 4.2 está en `MIRAFLORES_JUEGO_V4.2`, una copia de la 4.1 con control de versiones (git, un commit por etapa). La 4.1 sigue intacta en `MIRAFLORES_JUEGO_V4` y en `MIRAFLORES_JUEGO_V4.1.zip`.

No se cambiaron el renderizador, la resolución interna, las sombras, el antialiasing, la distancia de visión ni la resolución de las texturas. El rendimiento se midió antes y después: `Documentacion/RENDIMIENTO_V4_1_misma_sesion.md` y `RENDIMIENTO_V4_2.md`.

## 1. Método

**Inventario.** `herramientas/inventario.py` genera `Documentacion/INVENTARIO_V4_2.md` y su JSON: 25 estructuras, cada una con identificador, zona, posición, dimensiones, estado, referencias con fecha, confianza, correcciones y validación.

**Foto contra juego.**
- Herramienta nueva: `herramientas/comparar_foto.py` + cámaras estimadas en `pruebas/vistas_v42.mjs`.
- La lámina muestra foto, juego antes, juego después, mezcla al 50 % y bordes del juego sobre la foto.
- Agrega indicadores de coincidencia de bordes y de color, solo como diagnóstico.
- Fotos de referencia: tres de **dominio público** (`recursos/referencias_dp/`).
- Wikimedia Commons y Pixabay estaban bloqueados por certificado en esta red, y la cámara web de la ACP rechazó la conexión.

**Comparación por sectores con el satélite** (herramienta de la 4.0). Sectores nuevos:
- `C1_cocoli` y `C2_cocoli_norte`;
- `R5_cauce_sur`;
- `Z1_corozal_oeste`.

Para Cocolí y Corozal se descargaron mosaicos Esri z18, solo como referencia de medición.

**Ciclo de trabajo:** investigar, implementar, capturar, comparar, corregir y volver a capturar. Los resultados están en `Capturas_V4_2/`.

## 2. Miraflores (prioridad 1)

| Elemento | Antes (4.1) | Evidencia | 4.2 |
|---|---|---|---|
| Caseta de control (1913) | Techo de ~16° y linternón con techo casi plano | Foto de dominio público del 16-01-2026 | Techo de ~22°, linternón con techo de 1,45 m de alzado y cara inferior del balcón sombreada. Lámina en `Capturas_V4_2/foto_vs_juego/FOTO_caseta_2026.jpg` |
| Locomotoras (mulas) | Cuerpo claro, topes cúbicos, barandas blancas | Foto de dominio público de la mula 119 (08-04-2025); ACP (Mitsubishi, 1999-2004) | Acero inoxidable sin pintar, bastidor y testero gris azulado, topes circulares amarillos, barandas tubulares de acero con pasamanos intermedio, visera negra y placa frontal con número. Lámina en `FOTO_mula_119_2025.jpg` |
| Compuertas a inglete | Hojas oscuras con pasarela y barandas amarillas de riostras inclinadas | ACP (64 × 7 pies); foto de 2026 (barandas) | **Sin cambios.** Coinciden con la evidencia. No se agregaron vigas ni nervios en las caras porque no se pudieron verificar |
| Cadenas de defensa | No existían en el modelo | ACP: retiradas entre 1976 y 1980 | Correcto que no estén |
| **Cauce al Pacífico** (z 500–2430) | El «mar» inundaba tierra firme al este (bosque y Corozal Oeste) y no llegaba a la orilla oeste real (~150 m de diferencia). La prolongación lejana iba recta hacia el sur | Imagen Esri z16/z18 | Orillas digitalizadas cada 100 m (±15 m). La prolongación sigue la dirección real del canal, hacia el suroeste. Este error venía de versiones anteriores y estaba fuera del marco revisado |
| Centro de Visitantes | Estado de 2023-2025 | ACP 31-12-2025 y prensa 09-10-2026: obras hasta fines de 2026, con 6 miradores proyectados | **Sin cambios:** no hay imágenes de 2026 de lo nuevo, así que no se inventó |

## 3. Cocolí (prioridad 2)

Antes, las cámaras se veían como tierra con árboles y solo había 4 de las 9 tinas. Ahora hay un módulo propio: `src/world/cocoli.js` (planta y relieve) y `src/world/cocoli_build.js` (estructuras). **No reutiliza nada de Miraflores.**

**Cámaras**
- 3 cámaras de 427 × 55 × 18,3 m (ACP), en escalera.
- Eje y cabezas medidos sobre OSM y la imagen z18: eje girado −6,0° y cabezas a unos 470 m entre sí.
- Muros escalonados con coronamiento y bolardos, y agua a su nivel en cada cámara.

**Compuertas rodantes (8, dos por cabeza)**
- 57,6 m de largo y 10 m de espesor (ACP), con rigidizadores verticales y baranda.
- Cerradas, con cubierta verde, como se ven en la imagen.
- Nichos al este, hasta los edificios de maquinaria de techo azul.
- Sobre la cabeza superior cruza la calle de servicio que marca OSM; se quitó el puente genérico que se dibujaba ahí.

**Tinas de reutilización:** las 9 (3 por cámara), con bordes de concreto claro, muros divisorios y agua a niveles escalonados.

**Sin locomotoras:** según la ACP, Cocolí funciona con remolcadores.

**Plataformas y terreno.** El relieve SRTM de la zona es anterior a la construcción, así que el terreno se excava bajo cámaras, nichos y tinas, y se nivela en las plataformas.

**Estimado:**
- cotas de muros y plataformas;
- niveles de cámaras y tinas;
- altura de las compuertas por cabeza (se simplificó a la cota del muro);
- carros y rieles de las compuertas (no se modelaron).

La torre de control no se modeló: existe, pero no se identificó su posición.

## 4. Corozal Oeste (prioridad 3): Edificio 721

**Identificación.**
- Dirección pública «ACP | Edificio 721, 721 Calle Veranera, Corozal Oeste» (Waze), antes «División de Ingeniería, Edificio 721».
- Sus coordenadas caen en el edificio OSM way 450670209.
- Que «INI» sea la División de Ingeniería es una deducción (~85 %): la sigla figura en una norma pública de la ACP, pero sin definición.

**Modelo** (`src/world/data/corozal.js`):
- huella OSM descompuesta en bloque principal, conector y bloque trasero, con entrada techada;
- cubiertas según la imagen z18: teja terracota, azotea clara y anexo con teja rojo oscuro;
- dos plantas, muros crema y ventanas corridas, según la descripción de una foto pública (no incorporada por derechos);
- alturas estimadas;
- sin interiores ni elementos de seguridad.

Una foto de usuario describía el techo como «oscuro», pero la imagen satelital muestra teja terracota, y eso es lo que se modeló.

**Entorno.** Se agregó el extracto OSM de Corozal Oeste: 78 edificios, 52 calles y 25 estacionamientos más. Antes la zona estaba bajo el agua por el error del cauce.

## 5. Archivos

**Nuevos:**
- `src/world/cocoli.js`, `src/world/cocoli_build.js`
- `src/world/data/corozal.js`
- `herramientas/inventario.py`, `herramientas/comparar_foto.py`
- `herramientas/fuentes/osm_corozal_oeste_2026-11-23.osm`
- `pruebas/vistas_v42.mjs`
- `recursos/referencias_dp/`
- `herramientas/marcas_v42.json`

**Modificados:**
- `src/world/buildings.js` (caseta, Edificio 721)
- `src/world/locomotive.js` (acabados de la mula)
- `src/world/terrain.js` (relieve de Cocolí)
- `src/world/site.js` (cauce lejano)
- `src/world/water.js` (prolongación del cauce)
- `src/world/bridges.js` y `src/world/roads.js` (cruce sobre las compuertas de Cocolí)
- `src/world/vegetation.js` (sin árboles en el recinto de Cocolí)
- `src/main.js` (construcción de Cocolí)
- `herramientas/datos_sitio.py`:
  - orillas del cauce;
  - extracto de Corozal;
  - región ampliada;
  - Edificio 721 fuera de la lista genérica;
  - tinas OSM de Cocolí reemplazadas por el módulo.
- `src/world/data/sitio.js` (regenerado)
- `pruebas/capturar_vistas.mjs`, `pruebas/rendimiento.mjs`, `pruebas/sectores.json`, `herramientas/lamina_antes_despues.py`
- `src/ui/ui.js` y `package.json` (versión 4.2)

## 6. Pendiente por falta de evidencia

**Miraflores**
- Estructura de las caras de las hojas de compuerta (vigas, nervios, lado de la chapa).
- Medidas exactas de las mulas: las de 10,6 × 3,19 × 3,88 m solo aparecen en un resumen de búsqueda; el modelo usa 15,2 m.
- Disposición interior de la mula.
- Lado de la escalera exterior de la caseta: las fotos de la V2 la ponen al oeste y la de 2026 sugiere el este.
- Nuevos miradores del Centro de Visitantes (obras de 2026).
- Comparación con las fotos de Wikimedia Commons ya identificadas (autor, licencia y fecha en `REFERENCIAS_V4_2.md`), cuando la red lo permita.

**Cocolí**
- Torre de control.
- Altura real de cada compuerta en el modelo.
- Carros y rieles de las compuertas.
- Cotas oficiales de muros y tinas.
- Edificios de maquinaria con fachada real.

**Corozal**
- Alturas y fachada del Edificio 721 (solo se tiene la descripción de una foto de usuario).
- Significado oficial de «INI».
