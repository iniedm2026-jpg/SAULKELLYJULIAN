# Rendimiento medido · MIRAFLORES LOCKS SIMULATOR 5.0 (MIRAFLORES_JUEGO_V5.0), en la misma sesión que la v1.5

- Fecha: 2026-11-25 · Equipo: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 64 GB RAM · GPU (WebGL): ANGLE (NVIDIA, NVIDIA Quadro RTX 4000 (0x00001EB1) Direct3D11 vs_5_0 ps_5_0, D3D11)
- Navegador: Microsoft Edge sin ventana (CDP), 1600×900, `pruebas/rendimiento.mjs`. 300 cuadros por medición.
- Modo: **sin límite de cuadros** (sin sincronización vertical): los FPS reflejan el coste real.
- Carga del mundo: 13879 ms (desde el inicio del motor hasta "Listo"; el total con lectura de la página es mayor).
- El tiempo de cuadro p95 indica la estabilidad. Medido solo en este equipo; en GPU más modestas use Medio o Bajo.
- Llamadas de dibujo y triángulos incluyen sombras y posproceso de un cuadro completo.

| Calidad | Vista | FPS | Cuadro medio (ms) | Cuadro p95 (ms) | Llamadas de dibujo | Triángulos |
|---|---|---|---|---|---|---|
| bajo | general | 158.8 | 6.30 | 7.70 | 1045 | 5.42 M |
| bajo | cvm_110435 | 167.7 | 5.96 | 7.50 | 780 | 6.33 M |
| bajo | aerea_2023 | 158.0 | 6.33 | 7.40 | 981 | 6.37 M |
| bajo | sur | 173.5 | 5.76 | 7.40 | 580 | 6.17 M |
| bajo | vertedero | 310.2 | 3.22 | 4.20 | 173 | 4.79 M |
| bajo | viaducto | 153.5 | 6.52 | 8.60 | 1091 | 5.37 M |
| bajo | cocoli_aerea | 218.5 | 4.58 | 5.90 | 405 | 5.15 M |
| medio | general | 106.5 | 9.39 | 11.90 | 1853 | 6.97 M |
| medio | cvm_110435 | 119.2 | 8.39 | 10.50 | 1100 | 7.92 M |
| medio | aerea_2023 | 113.7 | 8.80 | 10.90 | 1363 | 7.97 M |
| medio | sur | 158.3 | 6.32 | 7.80 | 650 | 7.49 M |
| medio | vertedero | 232.3 | 4.30 | 5.30 | 249 | 6.20 M |
| medio | viaducto | 133.9 | 7.47 | 9.60 | 1197 | 6.67 M |
| medio | cocoli_aerea | 166.9 | 5.99 | 7.70 | 571 | 6.65 M |
| alto | general | 101.2 | 9.88 | 12.30 | 1866 | 6.97 M |
| alto | cvm_110435 | 118.5 | 8.44 | 10.70 | 1113 | 7.92 M |
| alto | aerea_2023 | 114.4 | 8.74 | 10.80 | 1376 | 7.97 M |
| alto | sur | 152.0 | 6.58 | 8.00 | 655 | 7.49 M |
| alto | vertedero | 176.4 | 5.67 | 10.50 | 263 | 6.20 M |
| alto | viaducto | 134.6 | 7.43 | 8.80 | 1210 | 6.67 M |
| alto | cocoli_aerea | 164.8 | 6.07 | 7.80 | 584 | 6.65 M |
| ultra | general | 112.8 | 8.87 | 11.00 | 1866 | 6.97 M |
| ultra | cvm_110435 | 116.4 | 8.59 | 12.90 | 1110 | 7.92 M |
| ultra | aerea_2023 | 110.1 | 9.08 | 11.90 | 1380 | 7.97 M |
| ultra | sur | 142.0 | 7.04 | 8.80 | 655 | 7.48 M |
| ultra | vertedero | 149.0 | 6.71 | 12.30 | 263 | 6.20 M |
| ultra | viaducto | 125.1 | 7.99 | 9.60 | 1211 | 6.67 M |
| ultra | cocoli_aerea | 132.7 | 7.54 | 13.40 | 588 | 6.65 M |
