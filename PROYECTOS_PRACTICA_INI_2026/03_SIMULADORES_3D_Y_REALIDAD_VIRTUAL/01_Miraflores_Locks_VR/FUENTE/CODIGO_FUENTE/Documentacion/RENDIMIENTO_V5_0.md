# Rendimiento medido · MIRAFLORES LOCKS V5.0 (MIRAFLORES_JUEGO_V5.0)

- Fecha: 2026-11-25 · Equipo: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 64 GB RAM · GPU (WebGL): ANGLE (NVIDIA, NVIDIA Quadro RTX 4000 (0x00001EB1) Direct3D11 vs_5_0 ps_5_0, D3D11)
- Navegador: Microsoft Edge sin ventana (CDP), 1600×900, `pruebas/rendimiento.mjs`. 300 cuadros por medición.
- Modo: **sin límite de cuadros** (sin sincronización vertical): los FPS reflejan el coste real.
- Carga del mundo: 13111 ms (desde el inicio del motor hasta "Listo"; el total con lectura de la página es mayor).
- El tiempo de cuadro p95 indica la estabilidad. Medido solo en este equipo; en GPU más modestas use Medio o Bajo.
- Llamadas de dibujo y triángulos incluyen sombras y posproceso de un cuadro completo.

| Calidad | Vista | FPS | Cuadro medio (ms) | Cuadro p95 (ms) | Llamadas de dibujo | Triángulos |
|---|---|---|---|---|---|---|
| bajo | general | 180.1 | 5.55 | 6.30 | 1045 | 5.42 M |
| bajo | cvm_110435 | 175.1 | 5.71 | 6.70 | 780 | 6.33 M |
| bajo | aerea_2023 | 166.3 | 6.01 | 6.60 | 981 | 6.37 M |
| bajo | sur | 203.9 | 4.90 | 5.60 | 580 | 6.17 M |
| bajo | vertedero | 343.4 | 2.91 | 3.60 | 173 | 4.79 M |
| bajo | viaducto | 178.5 | 5.60 | 6.30 | 1091 | 5.37 M |
| bajo | cocoli_aerea | 244.2 | 4.10 | 4.70 | 405 | 5.15 M |
| medio | general | 129.9 | 7.70 | 8.60 | 1853 | 6.97 M |
| medio | cvm_110435 | 142.4 | 7.02 | 7.80 | 1100 | 7.92 M |
| medio | aerea_2023 | 127.9 | 7.82 | 9.50 | 1363 | 7.97 M |
| medio | sur | 170.7 | 5.86 | 6.90 | 650 | 7.49 M |
| medio | vertedero | 216.0 | 4.63 | 6.50 | 248 | 6.20 M |
| medio | viaducto | 149.4 | 6.70 | 7.70 | 1197 | 6.67 M |
| medio | cocoli_aerea | 189.2 | 5.29 | 6.80 | 571 | 6.65 M |
| alto | general | 126.6 | 7.90 | 9.30 | 1866 | 6.97 M |
| alto | cvm_110435 | 138.4 | 7.23 | 8.20 | 1113 | 7.92 M |
| alto | aerea_2023 | 129.3 | 7.73 | 9.00 | 1376 | 7.97 M |
| alto | sur | 167.4 | 5.97 | 6.80 | 663 | 7.49 M |
| alto | vertedero | 184.3 | 5.43 | 9.90 | 263 | 6.20 M |
| alto | viaducto | 144.7 | 6.91 | 8.10 | 1210 | 6.67 M |
| alto | cocoli_aerea | 168.0 | 5.95 | 8.40 | 584 | 6.65 M |
| ultra | general | 123.8 | 8.08 | 9.80 | 1866 | 6.97 M |
| ultra | cvm_110435 | 124.8 | 8.01 | 12.90 | 1113 | 7.92 M |
| ultra | aerea_2023 | 118.7 | 8.43 | 12.00 | 1376 | 7.97 M |
| ultra | sur | 150.9 | 6.63 | 10.80 | 657 | 7.49 M |
| ultra | vertedero | 151.3 | 6.61 | 12.40 | 263 | 6.20 M |
| ultra | viaducto | 134.6 | 7.43 | 9.00 | 1211 | 6.67 M |
| ultra | cocoli_aerea | 141.9 | 7.05 | 14.60 | 588 | 6.65 M |
