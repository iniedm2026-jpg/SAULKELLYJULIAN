// Tipos de ExcelScript (subconjunto, firmas del API oficial) para verificar los scripts de marcaciones.
declare namespace ExcelScript {
  type CellValue = string | number | boolean;
  interface Range {
    getRowCount(): number;
    getValues(): (string | number | boolean)[][];
    setValues(values: (string | number | boolean)[][]): void;
    getValue(): string | number | boolean;
    setValue(value: any): void;
    getCell(row: number, column: number): Range;
    getNumberFormat(): string;
    setNumberFormat(numberFormat: string): void;
  }
  interface TableColumn {
    getRangeBetweenHeaderAndTotal(): Range;
    getName(): string;
  }
  interface Table {
    getName(): string;
    getColumnByName(key: string): TableColumn;
    addColumn(index?: number, values?: (boolean | string | number)[], name?: string): TableColumn;
    getRangeBetweenHeaderAndTotal(): Range;
    deleteRowsAt(index: number, count?: number): void;
  }
  interface Workbook {
    getTables(): Table[];
  }
}
