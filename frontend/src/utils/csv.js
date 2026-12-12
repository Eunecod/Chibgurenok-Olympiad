import Papa from "papaparse";

/** Читает CSV из файла. Excel в русской локали сохраняет в windows-1251 и с разделителем «;». */
export async function readCsvFile(file) {
  const bytes = await file.arrayBuffer();

  let text;
  try {
    text = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
  } catch {
    text = new TextDecoder("windows-1251").decode(bytes);
  }
  return parseCsv(text);
}

export function parseCsv(text) {
  const result = Papa.parse(text.replace(/^\uFEFF/, ""), {
    header: true,
    skipEmptyLines: "greedy",
    transformHeader: (header) => header.trim(),
    transform: (value) => value.trim(),
  });
  return { rows: result.data, fields: result.meta.fields ?? [] };
}

/**
 * Собирает CSV, который корректно открывается в Excel:
 * разделитель «;», BOM и экранирование ячеек, похожих на формулы.
 * columns: [{ key, title }]
 */
export function buildCsv(rows, columns) {
  const data = rows.map((row) =>
    columns.map((column) => row[column.key] ?? ""),
  );
  const csv = Papa.unparse(
    { fields: columns.map((column) => column.title), data },
    { delimiter: ";", newline: "\r\n", escapeFormulae: true },
  );
  return `\uFEFF${csv}`;
}

export function downloadCsv(filename, rows, columns) {
  const blob = new Blob([buildCsv(rows, columns)], {
    type: "text/csv;charset=utf-8",
  });
  const url = URL.createObjectURL(blob);

  const link = document.createElement("a");
  link.href = url;
  link.download = filename.endsWith(".csv") ? filename : `${filename}.csv`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}
