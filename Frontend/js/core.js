const root = document.getElementById("root");
const toast = document.getElementById("toast");
const savedTheme = localStorage.getItem("canis-theme");
const preferredTheme = savedTheme === "dark" || savedTheme === "light"
  ? savedTheme
  : (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");

document.documentElement.dataset.theme = preferredTheme;
document.body.dataset.theme = preferredTheme;
document.querySelector('meta[name="theme-color"]')?.setAttribute("content", preferredTheme === "dark" ? "#111915" : "#f5f6f3");

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  document.body.dataset.theme = theme;
  localStorage.setItem("canis-theme", theme);
  document.getElementById("theme-toggle")?.setAttribute("aria-pressed", String(theme === "dark"));
  document.getElementById("theme-toggle")?.setAttribute("title", theme === "dark" ? "Cambiar a modo claro" : "Cambiar a modo oscuro");
  const icon = document.getElementById("theme-icon") || document.getElementById("login-theme-icon");
  if (icon) icon.textContent = theme === "dark" ? "☀" : "☾";
  document.querySelector('meta[name="theme-color"]')?.setAttribute("content", theme === "dark" ? "#111915" : "#f5f6f3");
  const loginButton = document.getElementById("login-theme-toggle");
  if (loginButton) {
    loginButton.setAttribute("aria-pressed", String(theme === "dark"));
    loginButton.setAttribute("title", theme === "dark" ? "Cambiar a modo claro" : "Cambiar a modo oscuro");
    loginButton.querySelector("span:last-child").textContent = `Tema ${theme === "dark" ? "oscuro" : "claro"}`;
  }
}

const state = {
  api: localStorage.getItem("canis-api") || "http://127.0.0.1:8000",
  token: sessionStorage.getItem("canis-token"),
  user: JSON.parse(sessionStorage.getItem("canis-user") || "null"),
  page: "tutores",
  tutors: [],
  dogs: [],
  cats: []
};

const esc = value => String(value ?? "").replace(/[&<>"']/g, char => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
})[char]);
const query = values => {
  const params = new URLSearchParams();
  Object.entries(values).forEach(([key, value]) => {
    if (value !== "" && value !== null && value !== undefined) params.set(key, value);
  });
  const text = params.toString();
  return text ? `?${text}` : "";
};
const money = value => new Intl.NumberFormat("es-AR", { style: "currency", currency: "ARS", maximumFractionDigits: 0 }).format(Number(value) || 0);
const dateText = value => value ? new Date(value).toLocaleString("es-AR", { dateStyle: "medium", timeStyle: "short" }) : "—";

async function api(path, options = {}) {
  const isFormData = options.body instanceof FormData;
  const headers = {
    ...(options.body && !isFormData ? { "Content-Type": "application/json" } : {}),
    ...(options.headers || {})
  };
  if (state.token && options.auth !== false) headers.Authorization = `Bearer ${state.token}`;
  let response;
  try {
    response = await fetch(`${state.api.replace(/\/+$/, "")}${path}`, {
      ...options,
      headers,
      body: options.body
        ? isFormData ? options.body : JSON.stringify(options.body)
        : undefined
    });
  } catch (error) {
    throw new Error(`No se pudo conectar con la API en ${state.api}. Verificá que el servidor esté iniciado y que la dirección sea correcta.`);
  }
  if (response.status === 204) return null;
  const raw = await response.text();
  let result;
  try { result = raw ? JSON.parse(raw) : null; } catch { result = raw; }
  if (!response.ok) {
    if (response.status === 401 && options.auth !== false) logout(false);
    const detail = result && typeof result === "object" ? result.detail || result.mensaje : result;
    throw new Error(detail || `Error ${response.status} en la solicitud.`);
  }
  return result;
}

let toastTimer;
function notify(message, error = false) {
  toast.textContent = message;
  toast.classList.toggle("error", error);
  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("show"), 3600);
}
function openModal(title, body) {
  document.getElementById("record-modal")?.remove();
  const backdrop = document.createElement("div");
  backdrop.className = "modal-backdrop";
  backdrop.id = "record-modal";
  backdrop.innerHTML = `<section class="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title"><header class="modal-head"><h2 id="modal-title">${esc(title)}</h2><button class="modal-close" type="button" aria-label="Cerrar">×</button></header><div class="modal-body">${body}</div></section>`;
  backdrop.addEventListener("click", event => {
    if (event.target === backdrop || event.target.closest(".modal-close")) backdrop.remove();
  });
  document.body.append(backdrop);
}
const detailItem = (label, value) => `<div class="detail-item"><div class="detail-label">${esc(label)}</div><div class="detail-value">${esc(value || "—")}</div></div>`;
