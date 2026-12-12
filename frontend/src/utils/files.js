export const IMAGE_EXTENSIONS = ["png", "jpg", "jpeg", "gif", "webp", "bmp"];
export const DOCUMENT_EXTENSIONS = [
  "pdf",
  "doc",
  "docx",
  "odt",
  "txt",
  "rtf",
  "xls",
  "xlsx",
  "ppt",
  "pptx",
  "zip",
];

/** Совпадает с ограничением на сервере (MAX_UPLOAD_MB по умолчанию). */
export const MAX_UPLOAD_BYTES = 20 * 1024 * 1024;

export const IMAGE_ACCEPT = IMAGE_EXTENSIONS.map((ext) => `.${ext}`).join(",");
export const DOCUMENT_ACCEPT = DOCUMENT_EXTENSIONS.map((ext) => `.${ext}`).join(
  ",",
);

export function getExtension(filename) {
  const index = filename.lastIndexOf(".");
  return index === -1 ? "" : filename.slice(index + 1).toLowerCase();
}

/**
 * Копия файла с уникальным безопасным именем.
 * Сервер принимает только латиницу, цифры, точку, дефис и подчёркивание.
 */
export function withUniqueName(file) {
  const bytes = new Uint8Array(12);
  crypto.getRandomValues(bytes);
  const id = Array.from(bytes, (byte) =>
    byte.toString(16).padStart(2, "0"),
  ).join("");
  const extension = getExtension(file.name);
  return new File([file], extension ? `${id}.${extension}` : id, {
    type: file.type,
  });
}

/** Возвращает текст ошибки или пустую строку, если файл подходит. */
export function checkUpload(file, allowedExtensions) {
  if (!allowedExtensions.includes(getExtension(file.name))) {
    return `Недопустимый тип файла. Разрешены: ${allowedExtensions.join(", ")}.`;
  }
  if (file.size > MAX_UPLOAD_BYTES) {
    return `Файл слишком большой (максимум ${MAX_UPLOAD_BYTES / 1024 / 1024} МБ).`;
  }
  return "";
}

/** Адрес загруженного файла. */
export function uploadUrl(filename) {
  return filename ? `/storage/upload/${encodeURIComponent(filename)}` : "";
}

/** Адрес скачивания документа через API. */
export function downloadUrl(filename) {
  return `/api/download/file/${encodeURIComponent(filename)}`;
}
