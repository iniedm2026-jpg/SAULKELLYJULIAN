# Rendimiento medido · MIRAFLORES LOCKS V5.0 (MIRAFLORES_JUEGO_V5.0)

- Fecha: 2026-11-25 · Equipo: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 64 GB RAM · GPU (WebGL): ANGLE (NVIDIA, NVIDIA Quadro RTX 4000 (0x00001EB1) Direct3D11 vs_5_0 ps_5_0, D3D11)
- Navegador: Microsoft Edge sin ventana (CDP), 1600×900, `pruebas/rendimiento.mjs`. 300 cuadros por medición.
- Modo: con sincronización vertical (60 Hz).
- Carga del mundo: 12996 ms (desde el inicio del motor hasta "Listo"; el total con lectura de la página es mayor).
- El tiempo de cuadro p95 indica la estabilidad. Medido solo en este equipo; en GPU más modestas use Medio o Bajo.
- Llamadas de dibujo y triángulos incluyen sombras y posproceso de un cuadro completo.

| Calidad | Vista | FPS | Cuadro medio (ms) | Cuadro p95 (ms) | Llamadas de dibujo | Triángulos |
|---|---|---|---|---|---|---|
| bajo | general | 60.0 | 16.68 | 17.30 | 1045 | 5.42 M |
| bajo | cvm_110435 | 59.9 | 16.68 | 17.40 | 780 | 6.33 M |
| bajo | aerea_2023 | 59.9 | 16.68 | 17.40 | 981 | 6.37 M |
| bajo | sur | 60.0 | 16.68 | 17.40 | 588 | 6.17 M |
| bajo | vertedero | 59.9 | 16.69 | 17.30 | 172 | 4.79 M |
| bajo | viaducto | 60.0 | 16.68 | 17.40 | 1091 | 5.37 M |
| bajo | cocoli_aerea | 60.0 | 16.68 | 17.30 | 405 | 5.15 M |
| medio | general | 59.9 | 16.68 | 17.80 | 1853 | 6.97 M |
| medio | cvm_110435 | 59.9 | 16.68 | 17.50 | 1100 | 7.92 M |
| medio | aerea_2023 | 59.9 | 16.68 | 17.70 | 1363 | 7.97 M |
| medio | sur | 59.9 | 16.68 | 17.50 | 642 | 7.49 M |
| medio | vertedero | 59.9 | 16.68 | 17.40 | 250 | 6.20 M |
| medio | viaducto | 59.9 | 16.68 | 17.50 | 1197 | 6.67 M |
| medio | cocoli_aerea | 59.9 | 16.68 | 17.40 | 575 | 6.65 M |
| alto | general | 59.9 | 16.68 | 17.80 | 1866 | 6.97 M |
| alto | cvm_110435 | 59.9 | 16.68 | 17.90 | 1102 | 7.91 M |
| alto | aerea_2023 | 59.9 | 16.68 | 17.50 | 1381 | 7.97 M |
| alto | sur | 60.0 | 16.68 | 18.10 | 628 | 7.48 M |
| alto | vertedero | 60.0 | 16.68 | 17.80 | 263 | 6.20 M |
| alto | viaducto | 60.0 | 16.68 | 17.90 | 1221 | 6.67 M |
| alto | cocoli_aerea | 59.9 | 16.68 | 18.20 | 588 | 6.65 M |
| ultra | general | 59.9 | 16.68 | 18.40 | 1866 | 6.97 M |
| ultra | cvm_110435 | 59.9 | 16.68 | 18.20 | 1078 | 7.91 M |
| ultra | aerea_2023 | 59.9 | 16.68 | 18.00 | 1393 | 7.97 M |
| ultra | sur | 60.0 | 16.68 | 17.90 | 638 | 7.48 M |
| ultra | vertedero | 59.9 | 16.69 | 17.80 | 218 | 6.19 M |
| ultra | viaducto | 59.9 | 16.68 | 17.60 | 1191 | 6.65 M |
| ultra | cocoli_aerea | 59.9 | 16.68 | 17.60 | 588 | 6.65 M |
