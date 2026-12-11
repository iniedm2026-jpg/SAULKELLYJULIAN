# Rendimiento medido · MIRAFLORES LOCKS V4 (MIRAFLORES_JUEGO_V4)

- Fecha: 2026-11-23 · Equipo: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 64 GB RAM · GPU (WebGL): ANGLE (NVIDIA, NVIDIA Quadro RTX 4000 (0x00001EB1) Direct3D11 vs_5_0 ps_5_0, D3D11)
- Navegador: Microsoft Edge sin ventana (CDP), 1600×900, `pruebas/rendimiento.mjs`. 300 cuadros por medición.
- Modo: **sin límite de cuadros** (sin sincronización vertical): los FPS reflejan el coste real.
- Carga del mundo: 5981 ms (desde el inicio del motor hasta "Listo"; el total con lectura de la página es mayor).
- El tiempo de cuadro p95 indica la estabilidad. Medido solo en este equipo; en GPU más modestas use Medio o Bajo.
- Llamadas de dibujo y triángulos incluyen sombras y posproceso de un cuadro completo.

| Calidad | Vista | FPS | Cuadro medio (ms) | Cuadro p95 (ms) | Llamadas de dibujo | Triángulos |
|---|---|---|---|---|---|---|
| bajo | general | 257.5 | 3.88 | 4.80 | 757 | 3.83 M |
| bajo | cvm_110435 | 361.3 | 2.77 | 3.50 | 377 | 3.79 M |
| bajo | aerea_2023 | 336.9 | 2.97 | 3.40 | 512 | 3.81 M |
| bajo | sur | 456.7 | 2.19 | 2.40 | 204 | 3.76 M |
| bajo | vertedero | 425.3 | 2.35 | 1.60 | 62 | 3.74 M |
| bajo | viaducto | 264.5 | 3.78 | 4.40 | 770 | 3.84 M |
| medio | general | 185.7 | 5.38 | 6.00 | 1439 | 5.18 M |
| medio | cvm_110435 | 238.9 | 4.19 | 11.00 | 657 | 5.09 M |
| medio | aerea_2023 | 232.8 | 4.29 | 8.40 | 836 | 5.11 M |
| medio | sur | 281.3 | 3.55 | 3.30 | 236 | 5.01 M |
| medio | vertedero | 266.0 | 3.76 | 2.60 | 105 | 4.99 M |
| medio | viaducto | 229.7 | 4.35 | 5.00 | 837 | 5.10 M |
| alto | general | 172.2 | 5.81 | 6.70 | 1452 | 5.18 M |
| alto | cvm_110435 | 196.7 | 5.08 | 21.90 | 670 | 5.09 M |
| alto | aerea_2023 | 189.6 | 5.27 | 14.30 | 849 | 5.11 M |
| alto | sur | 255.4 | 3.92 | 3.50 | 249 | 5.01 M |
| alto | vertedero | 221.8 | 4.51 | 2.70 | 118 | 4.99 M |
| alto | viaducto | 209.1 | 4.78 | 7.80 | 850 | 5.10 M |
| ultra | general | 143.9 | 6.95 | 12.90 | 1452 | 5.18 M |
| ultra | cvm_110435 | 163.2 | 6.13 | 26.50 | 670 | 5.09 M |
| ultra | aerea_2023 | 155.8 | 6.42 | 20.70 | 849 | 5.11 M |
| ultra | sur | 207.2 | 4.83 | 3.40 | 249 | 5.01 M |
| ultra | vertedero | 180.0 | 5.56 | 2.70 | 118 | 4.99 M |
| ultra | viaducto | 172.6 | 5.80 | 13.40 | 850 | 5.10 M |
