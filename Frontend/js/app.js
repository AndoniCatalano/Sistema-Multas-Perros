const pages = {
  tutores: ["Tutores", "Personas responsables y sus datos de contacto"],
  perros: ["Perros", "Padrón, ficha y asignación de cada animal"],
  gatos: ["Gatos", "Padrón, ficha y asignación de cada gato"],
  multas: ["Multas", "Registro y seguimiento de infracciones"],
  usuarios: ["Usuarios", "Accesos y cuentas del sistema"]
};
const navItems = [
  ["tutores", "○", "Tutores"],
  ["perros", "◈", "Perros"], ["gatos", "◇", "Gatos"], ["multas", "≡", "Multas"]
];

function showApp(page = state.page) {
  state.page = page;
  if (!state.token || !state.user) return loginScreen();
  const nav = navItems.map(([id, icon, label]) => `
    <button class="nav-item ${page === id ? "active" : ""}" data-nav="${id}"><span class="nav-icon">${icon}</span>${label}</button>`).join("");
  root.innerHTML = `
    <div class="app">
      <aside class="sidebar" id="sidebar">
        <div class="brand"><span class="brand-mark">C</span><span>CANIS</span></div>
        <div class="workspace-label">Espacio de trabajo</div>
        <nav class="nav-list">${nav}${state.user.rol === "ADMIN" ? `<div class="workspace-label">Administración</div><button class="nav-item ${page === "usuarios" ? "active" : ""}" data-nav="usuarios"><span class="nav-icon">♙</span>Usuarios</button>` : ""}</nav>
        <div class="side-bottom">
          <div class="profile"><div class="avatar">${esc((state.user.username || "U").slice(0, 1).toUpperCase())}</div><div><div class="profile-name">${esc(state.user.username)}</div><div class="profile-role">${state.user.rol === "ADMIN" ? "Administrador" : "Operador"}</div></div></div>
          <button class="theme-toggle" id="theme-toggle" type="button" aria-label="Cambiar tema" aria-pressed="${document.documentElement.dataset.theme === "dark"}" title="${document.documentElement.dataset.theme === "dark" ? "Cambiar a modo claro" : "Cambiar a modo oscuro"}"><span id="theme-icon" aria-hidden="true">${document.documentElement.dataset.theme === "dark" ? "☀" : "☾"}</span><span>Tema ${document.documentElement.dataset.theme === "dark" ? "oscuro" : "claro"}</span></button>
          <button class="logout" id="logout">↗ &nbsp; Cerrar sesión</button>
        </div>
      </aside>
      <main class="main">
        <header class="topbar"><button class="mobile-toggle" id="mobile-menu" aria-label="Abrir menú">☰</button><div class="crumb">Oficina / <strong>${esc(pages[page][0])}</strong></div><div class="top-date">${new Date().toLocaleDateString("es-AR", { weekday: "short", day: "numeric", month: "long", year: "numeric" })}</div></header>
        <section class="content" id="content"><div class="spinner">Cargando información…</div></section>
      </main>
    </div>`;
  root.querySelectorAll("[data-nav]").forEach(button => button.addEventListener("click", () => showApp(button.dataset.nav)));
  document.getElementById("theme-toggle").addEventListener("click", () => {
    const nextTheme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    setTheme(nextTheme);
    const button = document.getElementById("theme-toggle");
    button.querySelector("span:last-child").textContent = `Tema ${nextTheme === "dark" ? "oscuro" : "claro"}`;
  });
  document.getElementById("logout").addEventListener("click", () => logout());
  document.getElementById("mobile-menu").addEventListener("click", () => document.getElementById("sidebar").classList.toggle("open"));
  loadPage(page);
}

async function loadPage(page) {
  const content = document.getElementById("content");
  try {
    if (page === "tutores") await renderTutors(content);
    if (page === "perros") await renderDogs(content);
    if (page === "gatos") await renderCats(content);
    if (page === "multas") await renderFines(content);
    if (page === "usuarios" && state.user.rol === "ADMIN") await renderUsers(content);
  } catch (error) {
    content.innerHTML = `${heading(page)}<div class="notice">No se pudo cargar la información: ${esc(error.message)}<div class="retry-actions"><button class="btn btn-small" id="retry-page">Reintentar</button><span class="retry-message">Si la API está apagada, iniciá el servidor y volvé a intentar.</span></div></div>`;
    document.getElementById("retry-page").addEventListener("click", () => loadPage(page));
  }
}

if (state.token && state.user) showApp("tutores");
else loginScreen();
