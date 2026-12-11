/**
 * Actualiza en la tabla "AutoTable" las columnas:
 * - Completa salidas faltantes (02/12/2026): si una fila tiene Clock In Time pero NO Clock Out Time
 *   (la persona no marcó salida en Teams), se llena Clock Out Time con la hora en que debía salir:
 *   el Shift End Time de esa fila; si entró después del fin de su turno, la misma hora de entrada (0 h, revisar);
 *   si no tenía turno ese día, Clock In + la duración habitual de su turno (revisar).
 *   Se deja constancia en "Notes" y esa fila NUNCA se elimina, para no perder el registro.
 * - Elimina filas inválidas:
 *   Si una fila tiene Break Start Time o Break End Time,
 *   pero NO tiene Clock In Time o Clock Out Time o Shift Start Time o Shift End Time,
 *   Y ADEMÁS la columna "Hours Worked" es menor a 0.30,
 *   se elimina esa fila.
 * - DayOff: "yes"/"no" según si la fecha de la columna "Date" cae en feriado
 * - Id: descendente, de la primera fila a la última (la última fila siempre = 1)
 * - Change: siempre "yes"
 *
 * Feriados evaluados (mes/día):
 * 1/1, 1/9, 5/1, 11/3, 12/25
 */
function main(workbook: ExcelScript.Workbook) {
    const tableName = "AutoTable";

    // --- 0) Buscar la tabla ---
    const table = getTableByName(workbook, tableName);
    if (!table) {
        throw new Error(`No se encontró la tabla "${tableName}".`);
    }

    // --- 1) Obtener / asegurar columnas requeridas ---
    const dateCol = safeGetColumnByName(table, "Date");
    if (!dateCol) {
        throw new Error(`No se encontró la columna "Date" en la tabla "${tableName}".`);
    }

    const breakStartCol = safeGetColumnByName(table, "Break Start Time");
    const breakEndCol = safeGetColumnByName(table, "Break End Time");
    const clockInCol = safeGetColumnByName(table, "Clock In Time");
    const clockOutCol = safeGetColumnByName(table, "Clock Out Time");
    const shiftStartCol = safeGetColumnByName(table, "Shift Start Time");
    const shiftEndCol = safeGetColumnByName(table, "Shift End Time");
    const hoursWorkedCol = safeGetColumnByName(table, "Hours Worked"); // <-- NUEVA COLUMNA

    if (!breakStartCol || !breakEndCol || !clockInCol || !clockOutCol || !shiftStartCol || !shiftEndCol || !hoursWorkedCol) {
        throw new Error(
            `Faltan una o más columnas requeridas: "Break Start Time", "Break End Time", "Clock In Time", "Clock Out Time", "Shift Start Time", "Shift End Time", "Hours Worked".`
        );
    }

    let dayOffCol = safeGetColumnByName(table, "DayOff");
    if (!dayOffCol) {
        dayOffCol = table.addColumn(undefined, undefined, "DayOff");
    }

    let idCol = safeGetColumnByName(table, "Id");
    if (!idCol) {
        idCol = table.addColumn(undefined, undefined, "Id");
    }

    let changeCol = safeGetColumnByName(table, "Change");
    if (!changeCol) {
        changeCol = table.addColumn(undefined, undefined, "Change");
    }

    // --- 2) Obtener datos actuales ---
    let dataRange = table.getRangeBetweenHeaderAndTotal();
    if (!dataRange) {
        return {
            updatedRows: 0,
            deletedRows: 0,
            message: `La tabla "${tableName}" no tiene filas de datos.`
        };
    }

    let rowCount = dataRange.getRowCount();
    if (rowCount === 0) {
        return {
            updatedRows: 0,
            deletedRows: 0,
            message: `La tabla "${tableName}" no tiene filas de datos.`
        };
    }

    // Leer columnas necesarias para validar filas
    const breakStartValues = breakStartCol.getRangeBetweenHeaderAndTotal().getValues();
    const breakEndValues = breakEndCol.getRangeBetweenHeaderAndTotal().getValues();
    const clockInValues = clockInCol.getRangeBetweenHeaderAndTotal().getValues();
    const clockOutValues = clockOutCol.getRangeBetweenHeaderAndTotal().getValues();
    const shiftStartValues = shiftStartCol.getRangeBetweenHeaderAndTotal().getValues();
    const shiftEndValues = shiftEndCol.getRangeBetweenHeaderAndTotal().getValues();
    const hoursWorkedValues = hoursWorkedCol.getRangeBetweenHeaderAndTotal().getValues(); // <-- NUEVOS VALORES

    // --- 2b) Completar salidas faltantes (no se pierde el registro de quien no marcó salida) ---
    const completedRows = completeMissingClockOut(table, clockInCol, clockOutCol, shiftStartCol, shiftEndCol,
        clockInValues, clockOutValues, shiftStartValues, shiftEndValues, rowCount);

    // --- 3) Detectar filas inválidas a eliminar ---
    const rowsToDelete: number[] = [];

    for (let i = 0; i < rowCount; i++) {
        // Una fila cuya salida se completó es un registro real: nunca se elimina.
        if (completedRows.has(i)) continue;

        const hasBreak = hasValue(breakStartValues[i][0]) || hasValue(breakEndValues[i][0]);

        const missingAnyRequiredTime =
            !hasValue(clockInValues[i][0]) ||
            !hasValue(clockOutValues[i][0]) ||
            !hasValue(shiftStartValues[i][0]) ||
            !hasValue(shiftEndValues[i][0]);

        // <-- LÓGICA AGREGADA: Obtener el valor de Hours Worked de forma segura
        const rawHoursWorked = hoursWorkedValues[i][0];
        let hoursWorkedNum = 0;
        
        if (typeof rawHoursWorked === "number") {
            hoursWorkedNum = rawHoursWorked;
        } else if (typeof rawHoursWorked === "string" && rawHoursWorked.trim() !== "") {
            hoursWorkedNum = parseFloat(rawHoursWorked) || 0;
        }

        // <-- NUEVA CONDICIÓN: Agregar && hoursWorkedNum < 0.30
        if (hasBreak && missingAnyRequiredTime && hoursWorkedNum < 0.50) {
            rowsToDelete.push(i);
        }
    }

    // --- 4) Eliminar filas inválidas, de abajo hacia arriba ---
    for (let i = rowsToDelete.length - 1; i >= 0; i--) {
        table.deleteRowsAt(rowsToDelete[i], 1);
    }

    // --- 5) Volver a leer datos después de borrar ---
    dataRange = table.getRangeBetweenHeaderAndTotal();
    if (!dataRange) {
        return {
            updatedRows: 0,
            deletedRows: rowsToDelete.length,
            completedRows: completedRows.size,
            message: `Se eliminaron ${rowsToDelete.length} filas inválidas. No quedaron filas de datos en "${tableName}".`
        };
    }

    rowCount = dataRange.getRowCount();
    if (rowCount === 0) {
        return {
            updatedRows: 0,
            deletedRows: rowsToDelete.length,
            completedRows: completedRows.size,
            message: `Se eliminaron ${rowsToDelete.length} filas inválidas. No quedaron filas de datos en "${tableName}".`
        };
    }

    const dateValues = dateCol.getRangeBetweenHeaderAndTotal().getValues();

    // --- 6) Definir feriados (mes/día) ---
    const holidays: Array<{ m: number; d: number }> = [
        { m: 1, d: 1 },   // 1 de enero
        { m: 1, d: 9 },   // 9 de enero
        { m: 5, d: 1 },   // 1 de mayo
        { m: 11, d: 3 },  // 3 de noviembre
        { m: 12, d: 25 }  // 25 de diciembre
    ];

    const isHoliday = (m: number, d: number): boolean =>
        holidays.some(h => h.m === m && h.d === d);

    // --- 7) Construir salida para DayOff / Id / Change ---
    const dayOffOutput: string[][] = [];
    const idOutput: (string | number)[][] = [];
    const changeOutput: string[][] = [];

    for (let i = 0; i < rowCount; i++) {
        const cellVal = dateValues[i][0];
        const ymd = toYMD(cellVal);

        const isDayOff = ymd ? isHoliday(ymd.m, ymd.d) : false;
        dayOffOutput.push([isDayOff ? "yes" : "no"]);

        // Descendente: primera fila = rowCount, última fila = 1
        idOutput.push([rowCount - i]);

        // Change siempre yes
        changeOutput.push(["yes"]);
    }

    // --- 8) Escribir resultados ---
    dayOffCol.getRangeBetweenHeaderAndTotal().setValues(dayOffOutput);
    idCol.getRangeBetweenHeaderAndTotal().setValues(idOutput);
    changeCol.getRangeBetweenHeaderAndTotal().setValues(changeOutput);

    return {
        updatedRows: rowCount,
        deletedRows: rowsToDelete.length,
        completedRows: completedRows.size,
        message: `Se completaron ${completedRows.size} salidas no marcadas, se eliminaron ${rowsToDelete.length} filas inválidas y se actualizaron ${rowCount} filas en la tabla "${tableName}" (DayOff, Id y Change).`
    };
}

/**
 * Llena Clock Out Time en las filas que tienen Clock In Time y no tienen salida.
 * Valor: Shift End Time de la fila (si es posterior a la entrada y dentro de 16 h);
 * si no, Clock In + duración habitual del turno de esa persona (mediana de Shift End − Shift Start en la tabla),
 * o la de toda la tabla, o 8.5 h. Copia el formato de fecha/hora de la entrada y anota en "Notes".
 * Devuelve los índices de las filas completadas.
 */
function completeMissingClockOut(
    table: ExcelScript.Table,
    clockInCol: ExcelScript.TableColumn,
    clockOutCol: ExcelScript.TableColumn,
    shiftStartCol: ExcelScript.TableColumn,
    shiftEndCol: ExcelScript.TableColumn,
    clockInValues: (string | number | boolean)[][],
    clockOutValues: (string | number | boolean)[][],
    shiftStartValues: (string | number | boolean)[][],
    shiftEndValues: (string | number | boolean)[][],
    rowCount: number
): Set<number> {
    const completed = new Set<number>();
    const pending: number[] = [];
    for (let i = 0; i < rowCount; i++) {
        if (hasValue(clockInValues[i][0]) && !hasValue(clockOutValues[i][0]) && toSerial(clockInValues[i][0]) !== null) {
            pending.push(i);
        }
    }
    if (pending.length === 0) return completed;

    const nameCol = safeGetColumnByName(table, "Employee Name");
    const nameValues = nameCol ? nameCol.getRangeBetweenHeaderAndTotal().getValues() : [];
    const notesCol = safeGetColumnByName(table, "Notes");
    const notesRange = notesCol ? notesCol.getRangeBetweenHeaderAndTotal() : null;

    // Duración de turno (en días) por persona y general, a partir de los turnos de la tabla.
    const byPerson = new Map<string, number[]>();
    const all: number[] = [];
    for (let i = 0; i < rowCount; i++) {
        const s = toSerial(shiftStartValues[i][0]);
        const e = toSerial(shiftEndValues[i][0]);
        if (s === null || e === null) continue;
        const dur = e - s;
        if (dur <= 0 || dur > 16 / 24) continue;
        const name = nameValues.length ? String(nameValues[i][0] ?? "").trim() : "";
        if (!byPerson.has(name)) byPerson.set(name, []);
        (byPerson.get(name) as number[]).push(dur);
        all.push(dur);
    }

    const clockInRange = clockInCol.getRangeBetweenHeaderAndTotal();
    const clockOutRange = clockOutCol.getRangeBetweenHeaderAndTotal();

    for (const i of pending) {
        const inSerial = toSerial(clockInValues[i][0]) as number;
        const endSerial = toSerial(shiftEndValues[i][0]);
        let outSerial: number;
        let source: string;
        let review = false;
        if (endSerial !== null && endSerial > inSerial && endSerial - inSerial <= 16 / 24) {
            // Caso normal: debía salir al terminar su turno.
            outSerial = endSerial;
            source = "se completó con la hora de fin de su turno";
        } else if (endSerial !== null && endSerial <= inSerial && inSerial - endSerial <= 16 / 24) {
            // Entró después de terminar su turno: no se inventan horas; queda con 0 h para revisión.
            outSerial = inSerial;
            source = "entró después del fin de su turno; se completó con la hora de entrada";
            review = true;
        } else {
            // Sin turno ese día: entrada + duración habitual de su turno.
            const name = nameValues.length ? String(nameValues[i][0] ?? "").trim() : "";
            const own = byPerson.get(name);
            const dur = own && own.length ? median(own) : (all.length ? median(all) : 8.5 / 24);
            outSerial = inSerial + dur;
            source = "no tenía turno ese día; se completó con la duración habitual de su turno";
            review = true;
        }

        const cell = clockOutRange.getCell(i, 0);
        cell.setNumberFormat(clockInRange.getCell(i, 0).getNumberFormat());
        cell.setValue(outSerial);
        completed.add(i);

        if (notesRange) {
            const noteCell = notesRange.getCell(i, 0);
            const previous = String(noteCell.getValue() ?? "").trim();
            const note = `Salida no marcada en Teams: ${source} (${formatTime(outSerial)}).${review ? " Revisar." : ""}`;
            noteCell.setValue(previous ? `${previous} ${note}` : note);
        }
    }
    return completed;
}

/** Mediana de una lista no vacía. */
function median(values: number[]): number {
    const v = [...values].sort((a, b) => a - b);
    const m = Math.floor(v.length / 2);
    return v.length % 2 ? v[m] : (v[m - 1] + v[m]) / 2;
}

/** Serial de Excel (días) a partir de un número o de un texto "M/D/YYYY h:mm AM/PM" o "YYYY-MM-DD[ T]HH:mm". */
function toSerial(value: unknown): number | null {
    if (typeof value === "number") return Number.isFinite(value) && value > 0 ? value : null;
    if (typeof value !== "string") return null;
    const text = value.trim();
    if (text === "") return null;
    let y = 0, mo = 0, d = 0, h = 0, mi = 0;
    let m = text.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})(?:\s+(\d{1,2}):(\d{2})(?::\d{2})?\s*([AaPp][Mm])?)?$/);
    if (m) {
        mo = Number(m[1]); d = Number(m[2]); y = Number(m[3]);
        if (m[4] !== undefined) {
            h = Number(m[4]); mi = Number(m[5]);
            const ampm = (m[6] || "").toUpperCase();
            if (ampm === "PM" && h < 12) h += 12;
            if (ampm === "AM" && h === 12) h = 0;
        }
    } else {
        m = text.match(/^(\d{4})-(\d{1,2})-(\d{1,2})(?:[T\s](\d{1,2}):(\d{2}))?/);
        if (!m) {
            const n = Number(text);
            return Number.isFinite(n) && n > 0 ? n : null;
        }
        y = Number(m[1]); mo = Number(m[2]); d = Number(m[3]);
        if (m[4] !== undefined) { h = Number(m[4]); mi = Number(m[5]); }
    }
    if (mo < 1 || mo > 12 || d < 1 || d > 31 || h > 23 || mi > 59) return null;
    const ms = Date.UTC(y, mo - 1, d, h, mi) - Date.UTC(1899, 11, 30);
    return ms / 86400000;
}

/** "h:mm AM/PM" de un serial de Excel. */
function formatTime(serial: number): string {
    const totalMin = Math.round((serial - Math.floor(serial)) * 24 * 60) % (24 * 60);
    const h24 = Math.floor(totalMin / 60);
    const mi = totalMin % 60;
    const h12 = h24 % 12 === 0 ? 12 : h24 % 12;
    return `${h12}:${String(mi).padStart(2, "0")} ${h24 < 12 ? "AM" : "PM"}`;
}

/** Determina si una celda tiene valor útil. */
function hasValue(value: unknown): boolean {
    if (value === null || value === undefined) return false;

    if (typeof value === "string") {
        return value.trim() !== "";
    }

    if (typeof value === "number") {
        return Number.isFinite(value);
    }

    if (typeof value === "boolean") {
        return true;
    }

    return true;
}

/** Obtiene una tabla por nombre. */
function getTableByName(workbook: ExcelScript.Workbook, name: string): ExcelScript.Table | null {
    const tables = workbook.getTables();
    for (const t of tables) {
        if (t.getName() === name) return t;
    }
    return null;
}

/** Obtiene una columna por nombre sin lanzar excepción si no existe. */
function safeGetColumnByName(table: ExcelScript.Table, name: string): ExcelScript.TableColumn | null {
    try {
        return table.getColumnByName(name);
    } catch {
        return null;
    }
}

/**
 * Convierte un valor de celda Excel a {y,m,d}.
 * Soporta:
 * - número Excel serial
 * - string tipo "MM/DD/YYYY"
 * - string tipo "M/D/YYYY h:mm tt"
 * - string tipo "YYYY-MM-DD"
 */
function toYMD(value: unknown): { y: number; m: number; d: number } | null {
    if (typeof value === "number" && Number.isFinite(value)) {
        return excelSerialToYMD(value);
    }

    if (typeof value === "string") {
        const iso = parseYYYYMMDD(value);
        if (iso) return iso;

        const us = parseMMDDYYYYFlexible(value);
        if (us) return us;
    }

    return null;
}

/** Parsea "YYYY-MM-DD" */
function parseYYYYMMDD(s: string): { y: number; m: number; d: number } | null {
    const text = s.trim();
    const match = text.match(/^(\d{4})-(\d{1,2})-(\d{1,2})/);
    if (!match) return null;

    const y = Number(match[1]);
    const m = Number(match[2]);
    const d = Number(match[3]);

    if (!Number.isInteger(y) || !Number.isInteger(m) || !Number.isInteger(d)) return null;
    if (m < 1 || m > 12 || d < 1 || d > 31) return null;

    return { y, m, d };
}

/**
 * Parsea "MM/DD/YYYY" o "M/D/YYYY h:mm tt"
 * Extrae solo la parte de fecha.
 */
function parseMMDDYYYYFlexible(s: string): { y: number; m: number; d: number } | null {
    const text = s.trim();
    const datePart = text.split(" ")[0];
    const parts = datePart.split("/");

    if (parts.length !== 3) return null;

    const m = Number(parts[0]);
    const d = Number(parts[1]);
    const y = Number(parts[2]);

    if (!Number.isInteger(m) || !Number.isInteger(d) || !Number.isInteger(y)) return null;
    if (m < 1 || m > 12 || d < 1 || d > 31 || y < 1900 || y > 9999) return null;

    return { y, m, d };
}

/** Convierte serial de Excel (1900-date system) a {y,m,d}. Ignora fracción de día. */
function excelSerialToYMD(serial: number): { y: number; m: number; d: number } {
    const base = new Date(Date.UTC(1899, 11, 30));
    base.setUTCDate(base.getUTCDate() + Math.floor(serial));

    return {
        y: base.getUTCFullYear(),
        m: base.getUTCMonth() + 1,
        d: base.getUTCDate()
    };
}