import { http } from "./client.js";

export async function login(username, password) {
  const { data } = await http.post(
    "/login",
    new URLSearchParams({ username, password }),
    { silent401: true },
  );
  // Поле называется «autorized» на стороне сервера.
  return { authorized: data.autorized, administrator: data.grand };
}

export function logout() {
  return http.get("/logout", { silent401: true });
}

/** Есть ли действующая сессия и является ли пользователь администратором. */
export async function checkSession() {
  try {
    await http.get("/protected", { silent401: true });
  } catch (error) {
    if (error.response?.status === 401)
      return { authorized: false, administrator: false };
    throw error;
  }

  const { data } = await http.get("/admin/verification", { silent401: true });
  return { authorized: true, administrator: data.session === true };
}

export async function signup({ school, level, fullname, subscribers }) {
  const { data } = await http.post("/signup", {
    school,
    level,
    fullname,
    subscribers,
  });
  return data.signup_csv;
}

export async function signupCsv({ rows, subscribers }) {
  const { data } = await http.post("/signup/csv", { CSV: rows, subscribers });
  return data.signup_csv;
}
