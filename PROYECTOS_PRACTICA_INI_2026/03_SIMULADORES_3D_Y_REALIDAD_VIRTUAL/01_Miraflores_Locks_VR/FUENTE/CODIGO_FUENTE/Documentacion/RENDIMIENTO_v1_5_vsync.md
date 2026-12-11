# Rendimiento medido · MIRAFLORES LOCKS SIMULATOR v1.5 (MIRAFLORES_JUEGO_v1.5)

- Fecha: 2026-11-25 · Equipo: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 64 GB RAM · GPU (WebGL): ANGLE (NVIDIA, NVIDIA Quadro RTX 4000 (0x00001EB1) Direct3D11 vs_5_0 ps_5_0, D3D11)
- Navegador: Microsoft Edge sin ventana (CDP), 1600×900, `pruebas/rendimiento.mjs`. 300 cuadros por medición.
- Modo: con sincronización vertical (60 Hz).
- Carga del mundo: 13825 ms (desde el inicio del motor hasta "Listo"; el total con lectura de la página es mayor).
- El tiempo de cuadro p95 indica la estabilidad. Medido solo en este equipo; en GPU más modestas use Medio o Bajo.
- Llamadas de dibujo y triángulos incluyen sombras y posproceso de un cuadro completo.

| Calidad | Vista | FPS | Cuadro medio (ms) | Cuadro p95 (ms) | Llamadas de dibujo | Triángulos |
|---|---|---|---|---|---|---|
| bajo | general | 59.9 | 16.69 | 18.00 | 1117 | 5.43 M |
| bajo | cvm_110435 | 59.9 | 16.68 | 18.40 | 818 | 6.26 M |
| bajo | aerea_2023 | 59.9 | 16.68 | 18.10 | 1054 | 6.30 M |
| bajo | sur | 60.0 | 16.68 | 18.20 | 589 | 6.08 M |
| bajo | vertedero | 60.0 | 16.68 | 17.50 | 172 | 4.80 M |
| bajo | viaducto | 60.0 | 16.68 | 18.00 | 1163 | 5.38 M |
| bajo | cocoli_aerea | 59.9 | 16.68 | 17.50 | 406 | 5.06 M |
| medio | general | 59.9 | 16.68 | 18.80 | 1934 | 6.99 M |
| medio | cvm_110435 | 59.9 | 16.68 | 18.10 | 1147 | 7.85 M |
| medio | aerea_2023 | 60.0 | 16.68 | 18.10 | 1445 | 7.90 M |
| medio | sur | 59.9 | 16.68 | 18.10 | 643 | 7.40 M |
| medio | vertedero | 59.9 | 16.68 | 18.20 | 250 | 6.20 M |
| medio | viaducto | 60.0 | 16.67 | 18.50 | 1269 | 6.69 M |
| medio | cocoli_aerea | 59.9 | 16.68 | 17.80 | 571 | 6.45 M |
| alto | general | 59.9 | 16.69 | 18.50 | 1947 | 6.99 M |
| alto | cvm_110435 | 59.9 | 16.69 | 18.50 | 1149 | 7.84 M |
| alto | aerea_2023 | 60.0 | 16.68 | 18.80 | 1463 | 7.90 M |
| alto | sur | 59.9 | 16.68 | 18.40 | 629 | 7.40 M |
| alto | vertedero | 59.9 | 16.68 | 18.00 | 263 | 6.20 M |
| alto | viaducto | 60.0 | 16.68 | 18.90 | 1293 | 6.69 M |
| alto | cocoli_aerea | 59.9 | 16.68 | 18.60 | 584 | 6.45 M |
| ultra | general | 59.8 | 16.73 | 20.00 | 1947 | 6.99 M |
| ultra | cvm_110435 | 60.0 | 16.68 | 18.40 | 1125 | 7.84 M |
| ultra | aerea_2023 | 59.9 | 16.68 | 19.40 | 1476 | 7.90 M |
| ultra | sur | 59.9 | 16.68 | 18.10 | 639 | 7.40 M |
| ultra | vertedero | 60.0 | 16.68 | 18.10 | 220 | 6.20 M |
| ultra | viaducto | 59.9 | 16.68 | 17.90 | 1263 | 6.67 M |
| ultra | cocoli_aerea | 60.0 | 16.68 | 18.00 | 584 | 6.45 M |
