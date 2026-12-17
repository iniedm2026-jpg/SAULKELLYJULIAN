# Replicar o continuar con Claude: manual interactivo de OBS Automation Manager

## Contexto mínimo
El manual de la televisión digital INI está en el repositorio de Kelly Reyes, https://github.com/kellyreyespro/OBS-MANAGER, y se publica con GitHub Pages en https://kellyreyespro.github.io/OBS-MANAGER/manual/. Cubre OBS Studio, OBS Automation Manager 2.2.3 y las cajillas IPTV.

## Requisitos del equipo
- Git y una cuenta con permiso de escritura en `kellyreyespro/OBS-MANAGER`, para publicar cambios.
- Edge o Chrome para probar el manual: `manual/index.html` funciona con doble clic, sin servidor.
- En la red corporativa, Git usa `http.sslBackend=schannel`. Si GitHub falla por el certificado, publique desde otra red.

## Pasos
1. `git clone https://github.com/kellyreyespro/OBS-MANAGER.git` en `D:\` (C: está casi lleno).
2. Dónde está cada cosa:
   - el contenido de los capítulos y las guías, en `manual/data/*.js` (`chapters.js`, `guias.js`, `diagnostics.js`, `enlaces.js`…);
   - las capturas, en `manual/imagenes/<tema>/`;
   - la lógica, en `manual/assets/js/`.
3. Abra `manual/index.html`, recorra las secciones cambiadas y revise la consola del navegador.
4. Confirme y suba con la cuenta de Kelly. GitHub Pages se actualiza solo.

## Prompt sugerido
```text
Trabaja en el clon de https://github.com/kellyreyespro/OBS-MANAGER (manual interactivo de OBS Automation Manager
2.2.3, televisión digital INI, Canal de Panamá). Lee README.md y la estructura de manual/.
Cambio que necesito: <p. ej. agregar un canal nuevo a la tabla / una guía paso a paso / actualizar a la versión X>.
Reglas: no incluyas contraseñas ni la clave de configuración de la cajilla; cubre nombres, cuentas, correos,
números de solicitud y códigos de equipo en las capturas nuevas; mantén el funcionamiento sin servidor (doble clic).
Al terminar, abre manual/index.html en Edge sin ventana, toma capturas de lo cambiado y dime qué probaste.
```

## Cómo verificar que quedó bien
- `manual/index.html` abre sin errores en la consola, y el buscador (Ctrl + K) encuentra el contenido nuevo.
- Las capturas nuevas no muestran datos personales ni claves.
- Después de subir, https://kellyreyespro.github.io/OBS-MANAGER/manual/ muestra el cambio.
