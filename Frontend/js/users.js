async function renderUsers(content) {
  const users = await api("/usuarios");
  const rows = users.map(user => `
    <tr class="clickable-row" data-user-id="${esc(user.id)}">
      <td>${esc(user.username)}</td>
      <td>${statusBadge(user.rol === "ADMIN" ? "Administrador" : "Usuario")}</td>
      <td>${user.username === state.user.username ? `<span class="badge">Sesión actual</span>` : "Ver opciones →"}</td>
    </tr>`).join("");

  content.innerHTML = `${heading("usuarios", `<button class="btn" data-add-user>Crear usuario</button>`)}
    <div class="notice users-notice">La administración de cuentas está disponible solo para el rol administrador. Las cuentas nuevas se crean con perfil de operador.</div>
    ${card("Usuarios del sistema", `${users.length} cuentas`, table(["Usuario", "Perfil", "Acciones"], rows))}`;

  content.querySelector("[data-add-user]").addEventListener("click", showCreateUserForm);
  content.querySelectorAll("[data-user-id]").forEach(row => {
    row.addEventListener("click", () => {
      const user = users.find(item => String(item.id) === row.dataset.userId);
      if (user) showUserOptions(user, content);
    });
  });
}

function showCreateUserForm() {
  openModal("Crear usuario", `<form id="user-form" class="form-grid" autocomplete="off">
    ${field("Nombre de usuario", "username", "Identificador de acceso", "text", "", true)}
    ${field("Contraseña inicial", "password", "Mínimo 12 caracteres", "password", "", true)}
    <div class="form-actions span-2"><button class="btn">Crear usuario</button><button class="btn btn-light" type="button" data-cancel>Cancelar</button></div>
  </form>`);

  const modal = document.getElementById("record-modal");
  modal.querySelector("[data-cancel]").addEventListener("click", () => modal.remove());
  modal.querySelector("#user-form").addEventListener("submit", async event => {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    const button = event.currentTarget.querySelector('button[type="submit"]') || event.currentTarget.querySelector(".btn");
    button.disabled = true;
    try {
      await api("/usuarios", { method: "POST", body: values });
      modal.remove();
      notify("Usuario creado.");
      await renderUsers(document.getElementById("content"));
    } catch (error) {
      button.disabled = false;
      notify(error.message, true);
    }
  });
}

function showUserOptions(user, content) {
  const isCurrentUser = user.username === state.user.username;
  openModal(`Usuario: ${user.username}`, `<div class="detail-grid">
      ${detailItem("Nombre de usuario", user.username)}
      ${detailItem("Perfil", user.rol === "ADMIN" ? "Administrador" : "Usuario")}
    </div>
    <form id="user-password-form" class="form-grid" autocomplete="off">
      ${field("Nueva contraseña", "nuevaPassword", "Ingresá la nueva contraseña", "password", "", true)}
      <div class="form-actions span-2">
        <button class="btn">Cambiar contraseña</button>
        ${isCurrentUser ? "" : `<button class="btn btn-danger" type="button" data-delete-user="${esc(user.id)}">Eliminar usuario</button>`}
      </div>
    </form>`);

  const modal = document.getElementById("record-modal");
  modal.querySelector("#user-password-form").addEventListener("submit", async event => {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    const button = event.currentTarget.querySelector(".btn");
    button.disabled = true;
    try {
      await api(`/usuarios/${encodeURIComponent(user.id)}/password`, {
        method: "PUT",
        body: values
      });
      modal.remove();
      notify("Contraseña actualizada.");
    } catch (error) {
      button.disabled = false;
      notify(error.message, true);
    }
  });

  modal.querySelector("[data-delete-user]")?.addEventListener("click", async event => {
    const button = event.currentTarget;
    if (!confirm(`¿Eliminar la cuenta de ${user.username}?`)) return;
    button.disabled = true;
    try {
      await api(`/usuarios/${encodeURIComponent(user.id)}`, { method: "DELETE" });
      modal.remove();
      notify("Usuario eliminado.");
      await renderUsers(content);
    } catch (error) {
      button.disabled = false;
      notify(error.message, true);
    }
  });
}
