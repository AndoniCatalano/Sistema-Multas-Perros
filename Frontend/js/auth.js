function loginScreen(message = "") {
  root.innerHTML = `
    <main class="login-wrap">
      <section class="login-aside">
        <div class="brand"><span class="brand-mark">C</span><span>CANIS <span class="brand-context">/ GESTIÓN</span></span></div>
        <div class="login-message">
          <div class="eyebrow">Administración municipal</div>
          <h1>Una gestión clara, para una comunidad más cuidada.</h1>
          <p>Registro de tutores, perros, gatos e infracciones en un único espacio de trabajo.</p>
        </div>
        <div class="aside-foot">Sistema de gestión · Área de zoonosis</div>
      </section>
      <section class="login-panel">
        <button class="theme-toggle login-theme-toggle" id="login-theme-toggle" type="button" aria-label="Cambiar tema" aria-pressed="${document.documentElement.dataset.theme === "dark"}" title="${document.documentElement.dataset.theme === "dark" ? "Cambiar a modo claro" : "Cambiar a modo oscuro"}"><span id="login-theme-icon" aria-hidden="true">${document.documentElement.dataset.theme === "dark" ? "☀" : "☾"}</span><span>Tema ${document.documentElement.dataset.theme === "dark" ? "oscuro" : "claro"}</span></button>
        <form id="login-form" class="login-card" autocomplete="off">
          <div class="section-kicker">Acceso al sistema</div>
          <h2>Bienvenido</h2>
          <p>Ingresá tus credenciales para continuar.</p>
          <div class="field"><label for="username">Usuario</label><input id="username" name="username" autocomplete="off" required placeholder="Tu nombre de usuario"></div>
          <div class="field"><label for="password">Contraseña</label><input id="password" name="password" type="password" autocomplete="off" required placeholder="Tu contraseña"></div>
          <button class="btn btn-block" type="submit">Ingresar al sistema</button>
          <div class="login-error" role="alert">${esc(message)}</div>
        </form>
      </section>
    </main>`;
  document.getElementById("login-theme-toggle").addEventListener("click", () => {
    const nextTheme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    setTheme(nextTheme);
  });
  document.getElementById("login-form").addEventListener("submit", async event => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const button = event.currentTarget.querySelector("button");
    button.disabled = true;
    button.textContent = "Ingresando…";
    try {
      const result = await api("/login", {
        method: "POST",
        auth: false,
        body: { username: form.get("username"), password: form.get("password") }
      });
      state.token = result.token;
      state.user = result.usuario;
      sessionStorage.setItem("canis-token", state.token);
      sessionStorage.setItem("canis-user", JSON.stringify(state.user));
      showApp("tutores");
    } catch (error) {
      document.querySelector(".login-error").textContent = error.message;
      button.disabled = false;
      button.textContent = "Ingresar al sistema";
    }
  });
}

async function logout(showMessage = true) {
  if (state.token) {
    try {
      await api("/logout", { method: "POST" });
    } catch (_) {}
  }
  state.token = null;
  state.user = null;
  sessionStorage.removeItem("canis-token");
  sessionStorage.removeItem("canis-user");
  loginScreen();
  if (showMessage) notify("Sesión cerrada.");
}
