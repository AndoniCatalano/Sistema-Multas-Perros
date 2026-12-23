function showTutorForm() {
  openModal("Registrar tutor", `<form id="quick-tutor-form" class="form-grid" autocomplete="off">
    ${field("Nombre y apellido", "nombretutor", "Nombre completo", "text", "", true)}
    ${field("DNI", "dni", "Número de documento", "text", "", true)}
    ${field("Teléfono", "telefono", "Número de contacto")}
    ${field("Dirección", "direccion", "Calle y altura", "text", "", true)}
    <div class="form-actions span-2"><button class="btn">Guardar tutor</button><button class="btn btn-light" type="button" data-close-modal>Cancelar</button></div>
  </form>`);
  const modal = document.getElementById("record-modal");
  modal.querySelector("[data-close-modal]").addEventListener("click", () => modal.remove());
  modal.querySelector("#quick-tutor-form").addEventListener("submit", async event => {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    try {
      await api("/tutores", { method: "POST", body: values });
      modal.remove();
      notify("Tutor registrado.");
      await renderTutors(document.getElementById("content"));
    } catch (error) { notify(error.message, true); }
  });
}

async function renderTutors(content, current = null) {
  const tutors = current || await api("/tutores");
  state.tutors = tutors;
  const rows = tutors.map(item => `<tr class="clickable-row" data-action="view-tutor" data-id="${esc(item.id)}">
    <td>${esc(item.nombretutor)}</td><td>${esc(item.dni)}</td><td>${esc(item.telefono || "—")}</td><td>${esc(item.direccion || "—")}</td>
    <td><div class="actions"><button class="btn btn-light btn-small" data-action="view-tutor" data-id="${esc(item.id)}">Ficha</button><button class="btn btn-light btn-small" data-action="edit-tutor" data-id="${esc(item.id)}">Editar</button><button class="btn btn-danger btn-small" data-action="delete-tutor" data-id="${esc(item.id)}">Eliminar</button></div></td></tr>`).join("");
  content.innerHTML = `${heading("tutores", `<button class="btn" data-add-tutor>+ Nuevo tutor</button>`)}
    ${card("Buscar tutores", "Filtrá por documento, nombre o teléfono.", `<form id="tutor-search" class="toolbar-form" autocomplete="off">
      ${field("DNI", "dni", "Ej. 30123456")}${field("Nombre", "nombre", "Nombre o apellido")}${field("Teléfono", "telefono", "Número de contacto")}
      <div class="form-actions"><button class="btn" type="submit">Buscar</button><button class="btn btn-light" type="reset">Limpiar</button></div></form>`)}
    ${card("Padrón de tutores", `${tutors.length} registros`, table(["Nombre y apellido", "DNI", "Teléfono", "Dirección", "Acciones"], rows, "No hay tutores que coincidan con la búsqueda."))}
    <div class="notice">Seleccioná un tutor del padrón para ver su perfil y administrar sus perros y multas.</div>`;
  bindTutorPage(content);
  content.querySelector("[data-add-tutor]").addEventListener("click", showTutorForm);
}

function bindTutorPage(content) {
  document.getElementById("tutor-search").addEventListener("submit", async event => {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    try { await renderTutors(content, await api(`/tutores${query(values)}`)); }
    catch (error) { notify(error.message, true); }
  });
  document.getElementById("tutor-search").addEventListener("reset", () => setTimeout(() => renderTutors(content), 0));
  content.querySelectorAll("button[data-action]").forEach(button => button.addEventListener("click", async event => {
    event.stopPropagation();
    const id = button.dataset.id;
    try {
      if (button.dataset.action === "delete-tutor") {
        if (!confirm("¿Eliminar este tutor? La operación no se puede deshacer.")) return;
        await api(`/tutores?id=${encodeURIComponent(id)}`, { method: "DELETE" });
        notify("Tutor eliminado.");
        await renderTutors(content);
      } else if (button.dataset.action === "edit-tutor") {
        const tutor = tutorsFind(id);
        if (!tutor) return;
        showTutorEditForm(tutor);
      } else if (button.dataset.action === "view-tutor") {
        await showTutorDetails(id);
      }
    } catch (error) { notify(error.message, true); }
  }));
  content.querySelectorAll('tr[data-action="view-tutor"]').forEach(row => row.addEventListener("click", () => showTutorDetails(row.dataset.id).catch(error => notify(error.message, true))));
}
function tutorsFind(id) { return state.tutors.find(item => String(item.id) === String(id)); }

function showTutorEditForm(tutor) {
  openModal("Editar tutor", `<form id="edit-tutor-form" class="form-grid" autocomplete="off">
    ${field("Nombre y apellido", "nombretutor", "Nombre completo", "text", tutor.nombretutor, true)}
    ${field("DNI", "dni", "Número de documento", "text", tutor.dni, true)}
    ${field("Teléfono", "telefono", "Número de contacto", "text", tutor.telefono || "")}
    ${field("Dirección", "direccion", "Calle y altura", "text", tutor.direccion, true)}
    <div class="form-actions span-2"><button class="btn">Guardar cambios</button><button class="btn btn-light" type="button" data-close-modal>Cancelar</button></div>
  </form>`);
  const modal = document.getElementById("record-modal");
  modal.querySelector("[data-close-modal]").addEventListener("click", () => modal.remove());
  modal.querySelector("#edit-tutor-form").addEventListener("submit", async event => {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    try {
      await api(`/tutores?id=${encodeURIComponent(tutor.id)}`, { method: "PUT", body: values });
      modal.remove();
      notify("Tutor actualizado.");
      await renderTutors(document.getElementById("content"));
    } catch (error) { notify(error.message, true); }
  });
}

async function showTutorDetails(id) {
  const [tutor, dogs, cats, fines] = await Promise.all([
    api(`/tutores/buscar?id=${encodeURIComponent(id)}`),
    api(`/perros/tutor?id=${encodeURIComponent(id)}`),
    api(`/gatos/tutor?id=${encodeURIComponent(id)}`),
    api(`/multas/tutor?id=${encodeURIComponent(id)}`)
  ]);
  const dogRows = dogs.map(dog => `<tr class="clickable-row" data-modal-dog="${esc(dog.id)}"><td>${esc(dog.nombreperro)}</td><td>${esc(dog.raza)}</td><td>${esc(dog.edad)}</td><td>${esc(dog.tamanio)}</td><td>${esc(dog.color)}</td><td>Ver ficha →</td></tr>`).join("");
  const catRows = cats.map(cat => `<tr class="clickable-row" data-modal-cat="${esc(cat.id)}"><td>${esc(cat.nombregato)}</td><td>${esc(cat.raza)}</td><td>${esc(cat.edad)}</td><td>${esc(cat.tamanio)}</td><td>${esc(cat.color)}</td><td>Ver ficha →</td></tr>`).join("");
  const fineRows = fines.map(fine => `<tr class="clickable-row" data-modal-fine="${esc(fine.id)}"><td>${esc(fine.nombreperro)}</td><td>${esc(fine.descripcion)}</td><td>${dateText(fine.fechahora)}</td><td>${statusBadge(fine.estado)}</td><td>${money(fine.monto)}</td></tr>`).join("");
  openModal(tutor.nombretutor, `
    <div class="detail-grid">${detailItem("DNI", tutor.dni)}${detailItem("Teléfono", tutor.telefono)}${detailItem("Dirección", tutor.direccion)}</div>
    <section><div class="card-heading"><div><h2>Perros a su cargo</h2><p>${dogs.length} registrados · seleccioná uno para abrir su ficha</p></div><button class="btn btn-small" data-add-dog>Agregar perro</button></div>${table(["Nombre", "Raza", "Edad", "Tamaño", "Color"], dogRows, "Este tutor todavía no tiene perros.")}</section>
    <section><div class="card-heading"><div><h2>Gatos a su cargo</h2><p>${cats.length} registrados · seleccioná uno para abrir su ficha</p></div><button class="btn btn-small" data-add-cat>Agregar gato</button></div>${table(["Nombre", "Raza", "Edad", "Tamaño", "Color"], catRows, "Este tutor todavía no tiene gatos.")}</section>
    <section><div class="card-heading"><div><h2>Multas asociadas</h2><p>${fines.length} registros</p></div><div class="actions"><button class="btn btn-light btn-small" data-add-dog-fine>Multa de perro</button><button class="btn btn-light btn-small" data-add-cat-fine>Multa de gato</button></div></div>${table(["Animal", "Infracción", "Fecha", "Estado", "Importe"], fineRows, "Este tutor no tiene multas registradas.")}</section>`);
  const modal = document.getElementById("record-modal");
  modal.querySelectorAll("[data-modal-dog]").forEach(row => row.addEventListener("click", () => showDogDetails(row.dataset.modalDog)));
  modal.querySelectorAll("[data-modal-cat]").forEach(row => row.addEventListener("click", () => showCatDetails(row.dataset.modalCat)));
  modal.querySelectorAll("[data-modal-fine]").forEach(row => row.addEventListener("click", () => showFineDetails(row.dataset.modalFine)));
  modal.querySelector("[data-add-dog]").addEventListener("click", () => showDogForm(tutor, modal));
  modal.querySelector("[data-add-cat]").addEventListener("click", () => showCatForm(tutor, modal));
  modal.querySelector("[data-add-dog-fine]").addEventListener("click", () => showFineForm(dogs, id, null, modal, "perro"));
  modal.querySelector("[data-add-cat-fine]").addEventListener("click", () => showFineForm(cats, id, null, modal, "gato"));
}
