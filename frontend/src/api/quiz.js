import { http } from "./client.js";

export async function getQuiz(quizId) {
  const { data } = await http.get(`/quiz/${quizId}`);
  return { questions: data.quiz, remaining: data.timestamp };
}

export function submitQuiz(quizId, replyBody) {
  return http.post(`/submit/quiz/${quizId}`, { reply_body: replyBody });
}
