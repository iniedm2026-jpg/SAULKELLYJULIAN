# Rendimiento medido · MIRAFLORES LOCKS V3

- Fecha: 2026-11-20 · Equipo: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 64 GB RAM · GPU (WebGL): ANGLE (NVIDIA, NVIDIA Quadro RTX 4000 (0x00001EB1) Direct3D11 vs_5_0 ps_5_0, D3D11)
- Navegador: Microsoft Edge sin ventana (CDP), 1600×900, `pruebas/rendimiento.mjs`. 300 cuadros por medición.
- Modo: **sin límite de cuadros** (sin sincronización vertical): los FPS reflejan el coste real.
- Carga del mundo: 4972 ms (desde el inicio del motor hasta "Listo"; el total con lectura de la página es mayor).
- El tiempo de cuadro p95 indica la estabilidad. Medido solo en este equipo; en GPU más modestas use Medio o Bajo.
- Llamadas de dibujo y triángulos incluyen sombras y posproceso de un cuadro completo.

| Calidad | Vista | FPS | Cuadro medio (ms) | Cuadro p95 (ms) | Llamadas de dibujo | Triángulos |
|---|---|---|---|---|---|---|
| bajo | general | 285.9 | 3.50 | 4.00 | 751 | 3.88 M |
| bajo | cvm_110435 | 411.5 | 2.43 | 2.80 | 374 | 3.84 M |
| bajo | aerea_2023 | 368.4 | 2.71 | 3.00 | 507 | 3.85 M |
| bajo | sur | 445.4 | 2.25 | 2.40 | 201 | 3.81 M |
| medio | general | 194.2 | 5.15 | 5.60 | 1430 | 5.27 M |
| medio | cvm_110435 | 248.3 | 4.03 | 12.50 | 652 | 5.19 M |
| medio | aerea_2023 | 238.5 | 4.19 | 8.90 | 829 | 5.21 M |
| medio | sur | 288.9 | 3.46 | 2.90 | 231 | 5.12 M |
| alto | general | 177.1 | 5.65 | 6.80 | 1443 | 5.27 M |
| alto | cvm_110435 | 204.3 | 4.89 | 19.40 | 665 | 5.19 M |
| alto | aerea_2023 | 195.1 | 5.13 | 13.70 | 842 | 5.21 M |
| alto | sur | 264.2 | 3.79 | 2.80 | 244 | 5.12 M |
| ultra | general | 147.8 | 6.77 | 12.30 | 1443 | 5.27 M |
| ultra | cvm_110435 | 166.9 | 5.99 | 30.10 | 665 | 5.19 M |
| ultra | aerea_2023 | 159.5 | 6.27 | 22.30 | 842 | 5.21 M |
| ultra | sur | 211.8 | 4.72 | 3.10 | 244 | 5.12 M |
