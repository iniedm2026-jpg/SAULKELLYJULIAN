# Rendimiento medido · MIRAFLORES LOCKS V4.3 (MIRAFLORES_JUEGO_V4.3)

- Fecha: 2026-11-24 · Equipo: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 64 GB RAM · GPU (WebGL): ANGLE (NVIDIA, NVIDIA Quadro RTX 4000 (0x00001EB1) Direct3D11 vs_5_0 ps_5_0, D3D11)
- Navegador: Microsoft Edge sin ventana (CDP), 1600×900, `pruebas/rendimiento.mjs`. 300 cuadros por medición.
- Modo: **sin límite de cuadros** (sin sincronización vertical): los FPS reflejan el coste real.
- Carga del mundo: 11068 ms (desde el inicio del motor hasta "Listo"; el total con lectura de la página es mayor).
- El tiempo de cuadro p95 indica la estabilidad. Medido solo en este equipo; en GPU más modestas use Medio o Bajo.
- Llamadas de dibujo y triángulos incluyen sombras y posproceso de un cuadro completo.

| Calidad | Vista | FPS | Cuadro medio (ms) | Cuadro p95 (ms) | Llamadas de dibujo | Triángulos |
|---|---|---|---|---|---|---|
| bajo | general | 231.7 | 4.32 | 5.00 | 822 | 4.31 M |
| bajo | cvm_110435 | 267.8 | 3.73 | 4.20 | 482 | 4.37 M |
| bajo | aerea_2023 | 247.0 | 4.05 | 4.40 | 662 | 4.44 M |
| bajo | sur | 340.2 | 2.94 | 3.60 | 322 | 4.19 M |
| bajo | vertedero | 436.1 | 2.29 | 2.30 | 121 | 4.19 M |
| bajo | viaducto | 225.8 | 4.43 | 5.30 | 853 | 4.25 M |
| bajo | cocoli_aerea | 517.6 | 1.93 | 2.40 | 154 | 3.68 M |
| medio | general | 168.9 | 5.92 | 6.60 | 1467 | 5.67 M |
| medio | cvm_110435 | 215.8 | 4.63 | 5.80 | 749 | 5.79 M |
| medio | aerea_2023 | 190.1 | 5.26 | 6.00 | 970 | 5.87 M |
| medio | sur | 260.6 | 3.84 | 10.60 | 372 | 5.35 M |
| medio | vertedero | 235.1 | 4.25 | 7.80 | 175 | 5.45 M |
| medio | viaducto | 191.3 | 5.23 | 6.10 | 930 | 5.39 M |
| medio | cocoli_aerea | 312.8 | 3.20 | 4.40 | 264 | 4.41 M |
| alto | general | 148.4 | 6.74 | 8.60 | 1480 | 5.67 M |
| alto | cvm_110435 | 175.9 | 5.68 | 7.70 | 762 | 5.79 M |
| alto | aerea_2023 | 163.2 | 6.13 | 9.20 | 983 | 5.87 M |
| alto | sur | 229.7 | 4.35 | 6.80 | 385 | 5.35 M |
| alto | vertedero | 197.5 | 5.06 | 10.60 | 188 | 5.45 M |
| alto | viaducto | 184.4 | 5.42 | 6.50 | 942 | 5.39 M |
| alto | cocoli_aerea | 250.0 | 4.00 | 7.90 | 277 | 4.41 M |
| ultra | general | 140.4 | 7.12 | 10.70 | 1480 | 5.67 M |
| ultra | cvm_110435 | 144.8 | 6.90 | 11.10 | 762 | 5.79 M |
| ultra | aerea_2023 | 133.8 | 7.47 | 13.80 | 983 | 5.87 M |
| ultra | sur | 183.8 | 5.44 | 9.30 | 377 | 5.35 M |
| ultra | vertedero | 162.9 | 6.14 | 12.80 | 188 | 5.45 M |
| ultra | viaducto | 166.3 | 6.01 | 8.60 | 948 | 5.41 M |
| ultra | cocoli_aerea | 203.5 | 4.91 | 9.80 | 277 | 4.41 M |
