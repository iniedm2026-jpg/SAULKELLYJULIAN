/* =====================================================================
   Manual interactivo Modix BIG-Meter V4 — registro de datos.
   Se carga antes que cualquier archivo de data/. Solo define colecciones
   y funciones de registro; no contiene lógica de interfaz.
   Formato: _herramientas/FORMATO_DATOS.md
   ===================================================================== */
(function () {
  'use strict';
  var M = window.MDX = window.MDX || {};
  M.version = '1.0';
  M.fecha = '2026-12-03';
  var cols = {
    caps: 'cap', guias: 'guia', diags: 'diag', gcodes: 'gcode', comps: 'comp', mants: 'mant', vers: 'ver',
    videos: 'video', materiales: 'material', defectos: 'defecto', herramientas: 'herramienta', checklists: 'checklist'
  };
  Object.keys(cols).forEach(function (k) {
    M[k] = M[k] || [];
    M[cols[k]] = function (o) { M[k].push(o); return o; };
  });
  M.ilustraciones = M.ilustraciones || {};
  M.ilus = function (id, svg) { M.ilustraciones[id] = svg; };
  M.fotos = M.fotos || [];
})();
