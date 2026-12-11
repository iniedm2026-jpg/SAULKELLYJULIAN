function main(workbook: ExcelScript.Workbook) {
  // === CONFIGURACIÓN ===
  const tableName = "AutoTable";

  // Obtener tabla
  const table = workbook.getTable(tableName);
  if (!table) {
    throw new Error(`No se encontró la tabla '${tableName}'.`);
  }

  // Obtener encabezados
  const headerRange = table.getHeaderRowRange();
  const headers = headerRange.getValues()[0].map(h => String(h).trim());

  function getColIndex(columnName: string): number {
    const index = headers.indexOf(columnName);
    if (index === -1) {
      throw new Error(`No se encontró la columna '${columnName}' en la tabla '${tableName}'.`);
    }
    return index;
  }

  // === COLUMNAS BASE ===
  const employeeNameCol = getColIndex("Employee Name");
  const scheduleGroupCol = getColIndex("Schedule Group");
  const dateCol = getColIndex("Date");

  const clockInCol = getColIndex("Clock In Time");
  const clockOutCol = getColIndex("Clock Out Time");

  const breakStartCol = getColIndex("Break Start Time");
  const breakEndCol = getColIndex("Break End Time");

  const shiftStartCol = getColIndex("Shift Start Time");
  const shiftEndCol = getColIndex("Shift End Time");

  const unpaidHoursCol = getColIndex("Unpaid Hours");

  // === COLUMNAS DE FÓRMULAS ===
  const paidHoursCol = getColIndex("Paid Hours");
  const hoursScheduleCol = getColIndex("Hours Scheduled");
  const hoursWorkedCol = getColIndex("Hours Worked");
  const hoursWorkedMinusBreakHoursCol = getColIndex("Hours Worked Minus Break Hours");
  const hoursWorkedPastScheduleShiftCol = getColIndex("Hours Worked Past Scheduled Shift");
  const breaksHoursTakenCol = getColIndex("Breaks Hours Taken");
  const breakHoursTakenPastScheduleBreakCol = getColIndex("Break Hours Taken Past Scheduled Break");

  // Obtener datos actuales
  const currentDataRange = table.getRangeBetweenHeaderAndTotal();
  if (!currentDataRange) {
    return { updatedRows: 0, message: "La tabla no tiene filas de datos." };
  }

  const currentValues = currentDataRange.getValues();

  function splitExceptionValue(value: unknown): { hasException: boolean; first: string; second: string } {
    const text = String(value ?? "").trim();
    if (text === "") {
      return { hasException: false, first: "", second: "" };
    }

    const parts = text
      .split(/<br\s*\/?>|\r\n|\n|\r/gi)
      .map(p => p.trim())
      .filter(p => p !== "");

    if (parts.length >= 2) {
      return {
        hasException: true,
        first: parts[0],
        second: parts[1]
      };
    }

    return {
      hasException: false,
      first: text,
      second: ""
    };
  }

  // === 1) LIMPIAR FILAS VACÍAS Y 2) SEPARAR EXCEPCIONES ===
  const processedRows: (string | number | boolean)[][] = [];

  for (let r = 0; r < currentValues.length; r++) {
    const row = [...currentValues[r]] as (string | number | boolean)[];

    const employeeName = String(row[employeeNameCol] ?? "").trim();

    // Eliminar cualquier fila donde Employee Name esté vacío
    if (employeeName === "") {
      continue;
    }

    // Separar posibles excepciones por grupo
    const clockInSplit = splitExceptionValue(row[clockInCol]);
    const clockOutSplit = splitExceptionValue(row[clockOutCol]);

    const breakStartSplit = splitExceptionValue(row[breakStartCol]);
    const breakEndSplit = splitExceptionValue(row[breakEndCol]);

    const shiftStartSplit = splitExceptionValue(row[shiftStartCol]);
    const shiftEndSplit = splitExceptionValue(row[shiftEndCol]);

    const hasClockException =
      clockInSplit.hasException || clockOutSplit.hasException;

    const hasBreakException =
      breakStartSplit.hasException || breakEndSplit.hasException;

    const hasShiftException =
      shiftStartSplit.hasException || shiftEndSplit.hasException;

    const hasAnyException =
      hasClockException || hasBreakException || hasShiftException;

    // === Fila original: dejar primer valor donde hay excepción ===
    const baseRow = [...row] as (string | number | boolean)[];

    if (clockInSplit.hasException) baseRow[clockInCol] = clockInSplit.first;
    if (clockOutSplit.hasException) baseRow[clockOutCol] = clockOutSplit.first;

    if (breakStartSplit.hasException) baseRow[breakStartCol] = breakStartSplit.first;
    if (breakEndSplit.hasException) baseRow[breakEndCol] = breakEndSplit.first;

    if (shiftStartSplit.hasException) baseRow[shiftStartCol] = shiftStartSplit.first;
    if (shiftEndSplit.hasException) baseRow[shiftEndCol] = shiftEndSplit.first;

    if (hasAnyException) {
      baseRow[unpaidHoursCol] = "";
    }

    processedRows.push(baseRow);

    // === Crear segunda fila si hay excepción ===
    if (hasAnyException) {
      const secondRow = [...baseRow] as (string | number | boolean)[];

      // Mantener solo los datos de identidad
      secondRow[employeeNameCol] = baseRow[employeeNameCol];
      secondRow[scheduleGroupCol] = baseRow[scheduleGroupCol];
      secondRow[dateCol] = baseRow[dateCol];

      // PRIMERO: vaciar TODOS los campos de tiempo para evitar que hereden valores
      secondRow[clockInCol] = "";
      secondRow[clockOutCol] = "";
      secondRow[breakStartCol] = "";
      secondRow[breakEndCol] = "";
      secondRow[shiftStartCol] = "";
      secondRow[shiftEndCol] = "";

      // LUEGO: solo rellenar el "second" de los grupos que realmente tengan excepción
      if (hasClockException) {
        secondRow[clockInCol] = clockInSplit.hasException ? clockInSplit.second : "";
        secondRow[clockOutCol] = clockOutSplit.hasException ? clockOutSplit.second : "";
      }

      if (hasBreakException) {
        secondRow[breakStartCol] = breakStartSplit.hasException ? breakStartSplit.second : "";
        secondRow[breakEndCol] = breakEndSplit.hasException ? breakEndSplit.second : "";
      }

      if (hasShiftException) {
        secondRow[shiftStartCol] = shiftStartSplit.hasException ? shiftStartSplit.second : "";
        secondRow[shiftEndCol] = shiftEndSplit.hasException ? shiftEndSplit.second : "";
      }

      // Borrar Unpaid Hours en fila adicional
      secondRow[unpaidHoursCol] = "";

      processedRows.push(secondRow);
    }
  }

  // === REEMPLAZAR CONTENIDO DE LA TABLA ===
  const bodyRange = table.getRangeBetweenHeaderAndTotal();
  if (bodyRange) {
    const existingRowCount = bodyRange.getRowCount();
    if (existingRowCount > 0) {
      table.deleteRowsAt(0, existingRowCount);
    }
  }

  // Insertar filas procesadas
  for (const row of processedRows) {
    table.addRow(-1, row);
  }

  // === 3) APLICAR FÓRMULAS ===
  const dataRange = table.getRangeBetweenHeaderAndTotal();
  if (!dataRange) {
    return { updatedRows: 0, message: "No quedaron filas de datos después del procesamiento." };
  }

  const rowCount = dataRange.getRowCount();
  let updatedRows = 0;

  for (let i = 0; i < rowCount; i++) {
    const employeeName = String(dataRange.getCell(i, employeeNameCol).getValue() ?? "").trim();
    const excelRow = dataRange.getCell(i, 0).getRowIndex() + 1;

    if (employeeName !== "") {
      dataRange.getCell(i, paidHoursCol).setFormula(`=ROUND(L${excelRow}-J${excelRow},2)`);
      dataRange.getCell(i, hoursScheduleCol).setFormula(`=ROUND(IF(I${excelRow}-H${excelRow}>0,(I${excelRow}-H${excelRow})*24,0),2)`);
      dataRange.getCell(i, hoursWorkedCol).setFormula(`=ROUND(IF(G${excelRow}-F${excelRow}>0,(G${excelRow}-F${excelRow})*24,0),2)`);
      dataRange.getCell(i, hoursWorkedMinusBreakHoursCol).setFormula(`=ROUND(M${excelRow}-S${excelRow},2)`);
      dataRange.getCell(i, hoursWorkedPastScheduleShiftCol).setFormula(`=ROUND(IF(G${excelRow}-I${excelRow}>0,(G${excelRow}-I${excelRow})*24,0),2)`);
      dataRange.getCell(i, breaksHoursTakenCol).setFormula(`=ROUND(IF(Q${excelRow}-P${excelRow}>0,(Q${excelRow}-P${excelRow})*24,0),2)`);
      dataRange.getCell(i, breakHoursTakenPastScheduleBreakCol).setFormula(`=ROUND(IF(S${excelRow}-J${excelRow}>0,(S${excelRow}-J${excelRow}),0),2)`);

      updatedRows++;
    } else {
      dataRange.getCell(i, paidHoursCol).clear(ExcelScript.ClearApplyTo.contents);
      dataRange.getCell(i, hoursScheduleCol).clear(ExcelScript.ClearApplyTo.contents);
      dataRange.getCell(i, hoursWorkedCol).clear(ExcelScript.ClearApplyTo.contents);
      dataRange.getCell(i, hoursWorkedMinusBreakHoursCol).clear(ExcelScript.ClearApplyTo.contents);
      dataRange.getCell(i, hoursWorkedPastScheduleShiftCol).clear(ExcelScript.ClearApplyTo.contents);
      dataRange.getCell(i, breaksHoursTakenCol).clear(ExcelScript.ClearApplyTo.contents);
      dataRange.getCell(i, breakHoursTakenPastScheduleBreakCol).clear(ExcelScript.ClearApplyTo.contents);
    }
  }

  // === 4) FORMATO NUMÉRICO ===
  table.getColumnByName("Paid Hours").getRangeBetweenHeaderAndTotal().setNumberFormatLocal("0.00");
  table.getColumnByName("Hours Scheduled").getRangeBetweenHeaderAndTotal().setNumberFormatLocal("0.00");
  table.getColumnByName("Hours Worked").getRangeBetweenHeaderAndTotal().setNumberFormatLocal("0.00");
  table.getColumnByName("Hours Worked Minus Break Hours").getRangeBetweenHeaderAndTotal().setNumberFormatLocal("0.00");
  table.getColumnByName("Hours Worked Past Scheduled Shift").getRangeBetweenHeaderAndTotal().setNumberFormatLocal("0.00");
  table.getColumnByName("Breaks Hours Taken").getRangeBetweenHeaderAndTotal().setNumberFormatLocal("0.00");
  table.getColumnByName("Break Hours Taken Past Scheduled Break").getRangeBetweenHeaderAndTotal().setNumberFormatLocal("0.00");

  // === 5) QUITAR NEGRITA DEL CUERPO DE LA TABLA ===
  const finalDataRange = table.getRangeBetweenHeaderAndTotal();
  if (finalDataRange) {
    finalDataRange.getFormat().getFont().setBold(false);
  }

  return {
    updatedRows: updatedRows,
    totalRowsAfterProcessing: processedRows.length,
    message: `Se procesaron ${processedRows.length} filas y se actualizaron ${updatedRows} filas con fórmulas en la tabla '${tableName}'.`
  };
}