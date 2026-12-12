import { http } from "./client.js";

export async function createDiscipline(subject, level) {
  const { data } = await http.post("/admin/create/discipline", {
    subject,
    level,
  });
  return data.disciplines;
}

export function createOlympiad(payload) {
  return http.post("/admin/create/olympiad", payload);
}

export async function getAdminResults({ subject = "", level = "" } = {}) {
  const { data } = await http.get("/admin/result", {
    params: { subject, level },
  });
  return data.results;
}

export async function getReply(resultId) {
  const { data } = await http.get(`/admin/get/reply/${resultId}`);
  return { quiz: data.quiz_body, reply: data.reply_body };
}

export function updateReply(resultId, assessed, replyBody) {
  return http.post(`/admin/update/reply/${resultId}`, {
    assessed,
    reply_body: replyBody,
  });
}

export function createAdministrator({ fullname, login, password }) {
  return http.post("/admin/create/administrator", {
    fullname,
    login,
    password,
  });
}

export function uploadFiles(files) {
  const body = new FormData();
  files.forEach((file) => body.append("File", file));
  return http.post("/admin/upload/file", body);
}
