import { todayIso, toDatestamp } from "./dates.js";

let keyCounter = 0;
const nextKey = () => `k${++keyCounter}`;

/**
 * Черновик вопроса в редакторе. У вариантов стабильный key, а не индекс:
 * удаление варианта не ломает отметки правильных ответов.
 *   single   - correct: key варианта или null
 *   multiple - correct: массив key
 *   text     - accepted: допустимые ответы (строки)
 */
export function newQuestion() {
  return {
    key: nextKey(),
    type: "",
    issue: "",
    score: 10,
    image: null, // { file, name, preview }
    options: [],
    correct: null,
    accepted: [""],
  };
}

export function newOption() {
  return { key: nextKey(), text: "" };
}

export function newOlympiad() {
  return {
    title: "",
    describe: "",
    discipline: null,
    passageTime: 60,
    accessDate: todayIso(),
    image: null,
    document: null,
  };
}

export function totalScore(questions) {
  return questions.reduce(
    (sum, question) => sum + (Number(question.score) || 0),
    0,
  );
}

/** Возвращает список проблем; пустой список - черновик готов к публикации. */
export function validateDraft(olympiad, questions) {
  const problems = [];

  if (!olympiad.title.trim()) problems.push("Укажите название олимпиады.");
  if (!olympiad.discipline) problems.push("Выберите дисциплину.");
  if (!(olympiad.passageTime >= 1 && olympiad.passageTime <= 1440))
    problems.push("Время прохождения — от 1 до 1440 минут.");
  if (!olympiad.accessDate) problems.push("Укажите дату проведения.");
  if (questions.length === 0) problems.push("Добавьте хотя бы один вопрос.");

  questions.forEach((question, index) => {
    const name = `Вопрос ${index + 1}`;
    if (!question.type) return problems.push(`${name}: выберите тип вопроса.`);
    if (!question.issue.trim())
      problems.push(`${name}: введите текст вопроса.`);
    if (!(question.score >= 0 && question.score <= 100))
      problems.push(`${name}: баллы — от 0 до 100.`);

    if (question.type === "single" || question.type === "multiple") {
      const filled = question.options.filter((option) => option.text.trim());
      if (filled.length < 2)
        problems.push(`${name}: добавьте минимум два варианта ответа.`);
      if (filled.length !== question.options.length)
        problems.push(`${name}: есть пустые варианты ответа.`);
      const hasCorrect =
        question.type === "single"
          ? question.correct !== null
          : question.correct?.length > 0;
      if (!hasCorrect) problems.push(`${name}: отметьте правильный ответ.`);
    }

    if (
      question.type === "text" &&
      !question.accepted.some((text) => text.trim())
    ) {
      problems.push(`${name}: укажите хотя бы один правильный ответ.`);
    }
  });

  return problems;
}

/** Собирает тело запроса создания олимпиады в формате сервера. */
export function buildOlympiadPayload(olympiad, questions) {
  return {
    olympiad: {
      title: olympiad.title.trim(),
      describe: olympiad.describe.trim(),
      discipline: olympiad.discipline,
      passage_time: olympiad.passageTime,
      access_date: toDatestamp(olympiad.accessDate),
      image: { name: olympiad.image?.name ?? "" },
      document: { name: olympiad.document?.name ?? "" },
    },
    questions: questions.map((question, index) => ({
      id: index,
      type: question.type,
      score: question.score,
      issue: question.issue.trim(),
      image: { name: question.image?.name ?? "" },
      ...serializeAnswers(question),
    })),
  };
}

// На сервере id варианта - его позиция в списке, поэтому key заменяются индексами.
function serializeAnswers(question) {
  if (question.type === "single" || question.type === "multiple") {
    const options = question.options.map((option, id) => ({
      id,
      text: option.text.trim(),
    }));
    const indexOf = (key) =>
      question.options.findIndex((option) => option.key === key);

    const correct =
      question.type === "single"
        ? indexOf(question.correct)
        : question.correct.map(indexOf).sort((a, b) => a - b);
    return { options, correct };
  }

  if (question.type === "text") {
    return {
      options: [],
      correct: question.accepted.map((text) => text.trim()).filter(Boolean),
    };
  }

  // Развёрнутый ответ проверяет администратор вручную.
  return { options: [], correct: [] };
}
