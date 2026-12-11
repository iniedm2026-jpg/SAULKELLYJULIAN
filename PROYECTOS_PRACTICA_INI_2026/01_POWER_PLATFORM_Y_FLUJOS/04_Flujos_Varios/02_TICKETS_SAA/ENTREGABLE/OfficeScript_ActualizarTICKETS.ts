function main(workbook: ExcelScript.Workbook, encabezados: string, filas: string): string {
  const tabla = workbook.getTable("Table1");
  if (!tabla) {
    throw new Error("No existe la tabla Table1 en el libro.");
  }

  const esperados: string[] = JSON.parse(encabezados);
  const datos: (string | number | boolean | null)[][] = JSON.parse(filas);

  const encabezado = tabla.getHeaderRowRange();
  const actuales = encabezado.getValues()[0].map(v => String(v).trim());
  if (actuales.length !== esperados.length || actuales.some((h, i) => h !== esperados[i])) {
    throw new Error(`Los encabezados de Table1 no coinciden con los del modelo. Excel: ${actuales.join(", ")}`);
  }
  if (datos.length === 0) {
    throw new Error("El modelo no devolvió filas; no se modificó el archivo.");
  }

  const fechaIso = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.\d+)?$/;
  const numero = /^-?\d+(\.\d+)?$/;
  const baseExcel = Date.UTC(1899, 11, 30);
  const columnasFecha = new Set<number>();

  const valores: (string | number | boolean)[][] = datos.map(fila => {
    if (fila.length !== esperados.length) {
      throw new Error("Una fila del modelo no tiene la misma cantidad de columnas que Table1.");
    }
    return fila.map((v, c) => {
      if (v === null || v === undefined) {
        return "";
      }
      if (typeof v === "string") {
        const m = v.match(fechaIso);
        if (m) {
          columnasFecha.add(c);
          return (Date.UTC(+m[1], +m[2] - 1, +m[3], +m[4], +m[5], +m[6]) - baseExcel) / 86400000;
        }
        if (numero.test(v)) {
          return Number(v);
        }
      }
      return v;
    });
  });

  const filasAnteriores = tabla.getRowCount();
  const lote = 1000;
  for (let i = 0; i < valores.length; i += lote) {
    const parte = valores.slice(i, i + lote);
    encabezado.getOffsetRange(1 + i, 0).getResizedRange(parte.length - 1, 0).setValues(parte);
  }
  tabla.resize(encabezado.getResizedRange(valores.length, 0));

  if (filasAnteriores > valores.length) {
    encabezado
      .getOffsetRange(1 + valores.length, 0)
      .getResizedRange(filasAnteriores - valores.length - 1, 0)
      .clear(ExcelScript.ClearApplyTo.contents);
  }

  const cuerpo = tabla.getRangeBetweenHeaderAndTotal();
  columnasFecha.forEach(c => cuerpo.getColumn(c).setNumberFormat("m/d/yyyy h:mm"));

  return `Filas escritas: ${valores.length} (antes: ${filasAnteriores})`;
}
