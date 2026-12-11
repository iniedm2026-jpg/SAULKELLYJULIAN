# Rendimiento medido · MIRAFLORES LOCKS SIMULATOR 5.0 (MIRAFLORES_JUEGO_V5.0), en la misma sesión que la v1.5

- Fecha: 2026-11-25 · Equipo: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 64 GB RAM · GPU (WebGL): ANGLE (NVIDIA, NVIDIA Quadro RTX 4000 (0x00001EB1) Direct3D11 vs_5_0 ps_5_0, D3D11)
- Navegador: Microsoft Edge sin ventana (CDP), 1600×900, `pruebas/rendimiento.mjs`. 300 cuadros por medición.
- Modo: con sincronización vertical (60 Hz).
- Carga del mundo: 13506 ms (desde el inicio del motor hasta "Listo"; el total con lectura de la página es mayor).
- El tiempo de cuadro p95 indica la estabilidad. Medido solo en este equipo; en GPU más modestas use Medio o Bajo.
- Llamadas de dibujo y triángulos incluyen sombras y posproceso de un cuadro completo.

| Calidad | Vista | FPS | Cuadro medio (ms) | Cuadro p95 (ms) | Llamadas de dibujo | Triángulos |
|---|---|---|---|---|---|---|
| bajo | general | 60.0 | 16.68 | 18.00 | 1045 | 5.42 M |
| bajo | cvm_110435 | 60.0 | 16.68 | 17.60 | 780 | 6.33 M |
| bajo | aerea_2023 | 59.9 | 16.68 | 17.60 | 981 | 6.37 M |
| bajo | sur | 60.0 | 16.68 | 17.40 | 588 | 6.17 M |
| bajo | vertedero | 59.9 | 16.68 | 17.30 | 172 | 4.79 M |
| bajo | viaducto | 59.9 | 16.68 | 17.70 | 1091 | 5.37 M |
| bajo | cocoli_aerea | 59.9 | 16.68 | 17.50 | 405 | 5.15 M |
| medio | general | 60.0 | 16.68 | 18.10 | 1853 | 6.97 M |
| medio | cvm_110435 | 59.9 | 16.68 | 17.60 | 1100 | 7.92 M |
| medio | aerea_2023 | 59.9 | 16.68 | 18.60 | 1363 | 7.97 M |
| medio | sur | 59.9 | 16.68 | 17.90 | 642 | 7.49 M |
| medio | vertedero | 59.9 | 16.68 | 17.80 | 250 | 6.20 M |
| medio | viaducto | 58.6 | 17.07 | 20.50 | 1197 | 6.67 M |
| medio | cocoli_aerea | 59.9 | 16.68 | 19.70 | 575 | 6.65 M |
| alto | general | 59.9 | 16.69 | 18.80 | 1866 | 6.97 M |
| alto | cvm_110435 | 59.9 | 16.68 | 18.60 | 1102 | 7.91 M |
| alto | aerea_2023 | 60.0 | 16.68 | 18.80 | 1381 | 7.97 M |
| alto | sur | 59.9 | 16.68 | 18.80 | 628 | 7.48 M |
| alto | vertedero | 59.9 | 16.68 | 18.00 | 263 | 6.20 M |
| alto | viaducto | 60.0 | 16.68 | 18.40 | 1221 | 6.67 M |
| alto | cocoli_aerea | 60.0 | 16.68 | 18.30 | 588 | 6.65 M |
| ultra | general | 59.9 | 16.68 | 18.60 | 1866 | 6.97 M |
| ultra | cvm_110435 | 60.0 | 16.68 | 18.40 | 1078 | 7.91 M |
| ultra | aerea_2023 | 59.9 | 16.68 | 18.60 | 1393 | 7.97 M |
| ultra | sur | 59.9 | 16.68 | 17.90 | 638 | 7.48 M |
| ultra | vertedero | 59.9 | 16.68 | 17.50 | 219 | 6.19 M |
| ultra | viaducto | 59.9 | 16.68 | 17.80 | 1191 | 6.65 M |
| ultra | cocoli_aerea | 59.9 | 16.68 | 17.40 | 588 | 6.65 M |
