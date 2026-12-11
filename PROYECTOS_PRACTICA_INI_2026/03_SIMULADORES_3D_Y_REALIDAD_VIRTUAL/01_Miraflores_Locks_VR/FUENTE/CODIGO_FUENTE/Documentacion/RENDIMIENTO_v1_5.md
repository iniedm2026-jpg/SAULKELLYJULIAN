# Rendimiento medido · MIRAFLORES LOCKS SIMULATOR v1.5 (MIRAFLORES_JUEGO_v1.5)

- Fecha: 2026-11-25 · Equipo: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 64 GB RAM · GPU (WebGL): ANGLE (NVIDIA, NVIDIA Quadro RTX 4000 (0x00001EB1) Direct3D11 vs_5_0 ps_5_0, D3D11)
- Navegador: Microsoft Edge sin ventana (CDP), 1600×900, `pruebas/rendimiento.mjs`. 300 cuadros por medición.
- Modo: **sin límite de cuadros** (sin sincronización vertical): los FPS reflejan el coste real.
- Carga del mundo: 14168 ms (desde el inicio del motor hasta "Listo"; el total con lectura de la página es mayor).
- El tiempo de cuadro p95 indica la estabilidad. Medido solo en este equipo; en GPU más modestas use Medio o Bajo.
- Llamadas de dibujo y triángulos incluyen sombras y posproceso de un cuadro completo.

| Calidad | Vista | FPS | Cuadro medio (ms) | Cuadro p95 (ms) | Llamadas de dibujo | Triángulos |
|---|---|---|---|---|---|---|
| bajo | general | 156.6 | 6.39 | 7.50 | 1117 | 5.43 M |
| bajo | cvm_110435 | 160.6 | 6.23 | 7.30 | 818 | 6.26 M |
| bajo | aerea_2023 | 147.0 | 6.80 | 7.80 | 1054 | 6.30 M |
| bajo | sur | 189.2 | 5.28 | 6.40 | 581 | 6.08 M |
| bajo | vertedero | 306.5 | 3.26 | 4.30 | 173 | 4.80 M |
| bajo | viaducto | 154.3 | 6.48 | 7.70 | 1163 | 5.38 M |
| bajo | cocoli_aerea | 229.9 | 4.35 | 5.30 | 406 | 5.06 M |
| medio | general | 111.0 | 9.01 | 10.90 | 1934 | 6.99 M |
| medio | cvm_110435 | 125.8 | 7.95 | 9.50 | 1147 | 7.85 M |
| medio | aerea_2023 | 111.1 | 9.00 | 10.70 | 1445 | 7.90 M |
| medio | sur | 157.8 | 6.34 | 7.40 | 651 | 7.40 M |
| medio | vertedero | 223.9 | 4.47 | 5.50 | 249 | 6.20 M |
| medio | viaducto | 127.5 | 7.84 | 9.30 | 1269 | 6.69 M |
| medio | cocoli_aerea | 170.9 | 5.85 | 7.10 | 567 | 6.45 M |
| alto | general | 110.7 | 9.03 | 10.70 | 1947 | 6.99 M |
| alto | cvm_110435 | 120.4 | 8.31 | 11.00 | 1160 | 7.85 M |
| alto | aerea_2023 | 112.2 | 8.91 | 10.60 | 1458 | 7.90 M |
| alto | sur | 154.2 | 6.48 | 7.70 | 662 | 7.40 M |
| alto | vertedero | 183.2 | 5.46 | 10.10 | 263 | 6.20 M |
| alto | viaducto | 121.6 | 8.22 | 10.80 | 1282 | 6.69 M |
| alto | cocoli_aerea | 165.0 | 6.06 | 7.60 | 580 | 6.45 M |
| ultra | general | 112.7 | 8.87 | 10.30 | 1947 | 6.99 M |
| ultra | cvm_110435 | 106.9 | 9.35 | 16.20 | 1157 | 7.85 M |
| ultra | aerea_2023 | 102.9 | 9.72 | 11.90 | 1462 | 7.90 M |
| ultra | sur | 147.6 | 6.77 | 8.90 | 656 | 7.40 M |
| ultra | vertedero | 148.1 | 6.75 | 12.00 | 263 | 6.20 M |
| ultra | viaducto | 117.9 | 8.48 | 11.50 | 1283 | 6.69 M |
| ultra | cocoli_aerea | 139.2 | 7.18 | 12.30 | 584 | 6.45 M |
