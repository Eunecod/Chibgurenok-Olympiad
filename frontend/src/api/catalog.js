import { http } from "./client.js";

export async function getOlympiads() {
  const { data } = await http.get("/get/olympiads");
  return data.olympiads;
}

export async function getDisciplines() {
  const { data } = await http.get("/get/disciplines");
  return data.disciplines;
}

export async function getProfile() {
  const { data } = await http.get("/profile");
  return {
    fullname: data.payload?.usr?.fullname ?? "",
    olympiads: data.olympiads,
  };
}

export async function getResults() {
  const { data } = await http.get("/result");
  return data.results;
}

/** Шаблон CSV для массовой регистрации. */
export async function getCsvTemplate() {
  const { data } = await http.get("/download/file/csv-student", {
    responseType: "blob",
  });
  return data;
}
