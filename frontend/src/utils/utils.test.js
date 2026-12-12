import { describe, expect, it } from "vitest";

import { buildCsv, parseCsv } from "./csv.js";
import {
  datestampStatus,
  formatDatestamp,
  formatDuration,
  formatMinutes,
  toDatestamp,
} from "./dates.js";
import { gradeFitsLevel } from "./grades.js";
import { emptyAnswer, isAnswered, normalizeAnswer } from "./quiz.js";

describe("dates", () => {
  it("форматирует и разбирает дату", () => {
    expect(formatDatestamp(20250131)).toBe("31.01.2025");
    expect(formatDatestamp(undefined)).toBe("—");
    expect(toDatestamp("2025-01-31")).toBe(20250131);
  });

  it("определяет статус даты", () => {
    expect(datestampStatus(20250201, 20250131)).toBe("upcoming");
    expect(datestampStatus(20250131, 20250131)).toBe("today");
    expect(datestampStatus(20250130, 20250131)).toBe("past");
  });

  it("форматирует длительность и склоняет минуты", () => {
    expect(formatDuration(3725)).toBe("01:02:05");
    expect(formatDuration(-5)).toBe("00:00:00");
    expect(formatMinutes(1)).toBe("1 минута");
    expect(formatMinutes(3)).toBe("3 минуты");
    expect(formatMinutes(11)).toBe("11 минут");
    expect(formatMinutes(21)).toBe("21 минута");
  });
});

describe("gradeFitsLevel", () => {
  it("сравнивает класс с числом и диапазоном", () => {
    expect(gradeFitsLevel("5", "5")).toBe(true);
    expect(gradeFitsLevel("6", "5-7")).toBe(true);
    expect(gradeFitsLevel("8", "5-7")).toBe(false);
    expect(gradeFitsLevel("", "5")).toBe(false);
    expect(gradeFitsLevel("abc", "5-7")).toBe(false);
  });
});

describe("csv", () => {
  it("разбирает файл с «;», BOM и пустыми строками", () => {
    const { rows, fields } = parseCsv(
      "\uFEFFШкола;Класс;ФИО\r\nЛицей 1;5; Иван Иванов \r\n\r\n",
    );
    expect(fields).toEqual(["Школа", "Класс", "ФИО"]);
    expect(rows).toEqual([
      { Школа: "Лицей 1", Класс: "5", ФИО: "Иван Иванов" },
    ]);
  });

  it("собирает CSV с BOM и экранирует формулы", () => {
    const csv = buildCsv(
      [{ login: "=SUM(A1)", score: 10 }],
      [
        { key: "login", title: "Логин" },
        { key: "score", title: "Балл" },
      ],
    );
    expect(csv.startsWith("\uFEFFЛогин;Балл")).toBe(true);
    expect(csv).not.toContain(";=SUM");
    expect(csv).toContain("'=SUM(A1)");
  });
});

describe("quiz answers", () => {
  it("создаёт пустые ответы по типу", () => {
    expect(emptyAnswer("single")).toBeNull();
    expect(emptyAnswer("multiple")).toEqual([]);
    expect(emptyAnswer("text")).toBe("");
  });

  it("нормализует сохранённые ответы", () => {
    expect(normalizeAnswer("single", "x")).toBeNull();
    expect(normalizeAnswer("single", 0)).toBe(0);
    expect(normalizeAnswer("multiple", [1, "a", 2])).toEqual([1, 2]);
    expect(normalizeAnswer("text", 5)).toBe("");
  });

  it("определяет, что на вопрос отвечено", () => {
    expect(isAnswered("single", 0)).toBe(true);
    expect(isAnswered("single", null)).toBe(false);
    expect(isAnswered("multiple", [])).toBe(false);
    expect(isAnswered("text", "   ")).toBe(false);
    expect(isAnswered("detailed", "ответ")).toBe(true);
  });
});
