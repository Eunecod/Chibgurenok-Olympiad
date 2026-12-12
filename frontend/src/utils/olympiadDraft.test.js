import { describe, expect, it } from "vitest";

import {
  buildOlympiadPayload,
  newOlympiad,
  newOption,
  newQuestion,
  totalScore,
  validateDraft,
} from "./olympiadDraft.js";

function readyOlympiad() {
  return { ...newOlympiad(), title: "Тест", discipline: 1 };
}

function choiceQuestion(type) {
  const question = { ...newQuestion(), type, issue: "Вопрос?", score: 40 };
  question.options = [
    { ...newOption(), text: "A" },
    { ...newOption(), text: "B" },
    { ...newOption(), text: "C" },
  ];
  return question;
}

describe("validateDraft", () => {
  it("требует заполнить основные поля и добавить вопросы", () => {
    const problems = validateDraft(newOlympiad(), []);
    expect(problems.length).toBeGreaterThanOrEqual(3);
  });

  it("требует правильный ответ у вопросов с выбором", () => {
    const question = choiceQuestion("single");
    expect(validateDraft(readyOlympiad(), [question])).toContain(
      "Вопрос 1: отметьте правильный ответ.",
    );

    question.correct = question.options[1].key;
    expect(validateDraft(readyOlympiad(), [question])).toEqual([]);
  });

  it("требует минимум два непустых варианта", () => {
    const question = choiceQuestion("multiple");
    question.options = [question.options[0]];
    question.correct = [question.options[0].key];
    expect(
      validateDraft(readyOlympiad(), [question]).some((text) =>
        text.includes("два варианта"),
      ),
    ).toBe(true);
  });
});

describe("buildOlympiadPayload", () => {
  it("заменяет key вариантов позициями, даже после удаления варианта", () => {
    const question = choiceQuestion("multiple");
    const [a, , c] = question.options;
    question.options = [a, c]; // второй вариант удалён
    question.correct = [c.key, a.key];

    const { questions } = buildOlympiadPayload(readyOlympiad(), [question]);
    expect(questions[0].options).toEqual([
      { id: 0, text: "A" },
      { id: 1, text: "C" },
    ]);
    expect(questions[0].correct).toEqual([0, 1]);
  });

  it("передаёт номер правильного варианта для одиночного выбора", () => {
    const question = choiceQuestion("single");
    question.correct = question.options[2].key;
    expect(
      buildOlympiadPayload(readyOlympiad(), [question]).questions[0].correct,
    ).toBe(2);
  });

  it("очищает допустимые ответы текстового вопроса и переводит дату в число", () => {
    const question = {
      ...newQuestion(),
      type: "text",
      issue: "Q",
      accepted: [" да ", "", "Да"],
    };
    const olympiad = { ...readyOlympiad(), accessDate: "2025-03-09" };
    const payload = buildOlympiadPayload(olympiad, [question]);

    expect(payload.questions[0].correct).toEqual(["да", "Да"]);
    expect(payload.olympiad.access_date).toBe(20250309);
  });

  it("считает сумму баллов", () => {
    expect(totalScore([{ score: 40 }, { score: "60" }, { score: "" }])).toBe(
      100,
    );
  });
});
