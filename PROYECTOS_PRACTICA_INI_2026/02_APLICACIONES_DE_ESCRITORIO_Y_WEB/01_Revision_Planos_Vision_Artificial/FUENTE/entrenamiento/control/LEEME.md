# Hojas de control (juego 5184-0002-M)

Cuatro hojas del juego 5184-0002-M (pasamanos con contrapeso, formato ACP 2025, Inventor 2023, en español y en pulgadas):
0002, 0006, 0010 y 0014. Su verdad se transcribió a mano el 2026-11-05 con las reglas de `pruebas/verdad/LEEME.md`
(una lectura y una revisión independiente; sin revisión del senior).

Estas hojas **no se usaron para ajustar el código**: durante el desarrollo de la versión 2.4 estuvieron fuera del
proyecto y ningún agente las vio. Miden si lo que se ajustó con los PDF de `pruebas/reales` sirve para hojas nuevas.
Si se usan para corregir algo, dejan de ser control: conviene transcribir otras hojas (del juego quedan sin usar la
0004, 0005, 0008 y 0012) o, mejor, planos de otro juego.

Medición:

```powershell
py -3.12 pruebas\probar_reales.py --verdad entrenamiento\control\verdad --reales entrenamiento\control\reales --detalle
```

`mediciones/`: `r_control_base` es el código original (2.3.1), `r_control_principal` el proyecto después de la primera
ronda (ajustado a los 12 PDF anteriores: no mejoraba estas hojas) y `r_control_r2` la versión 2.4.0.
