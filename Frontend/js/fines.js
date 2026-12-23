function showFineForm(animals, tutorId, selectedAnimalId = null, parentModal = null, animalType = "perro") {
  if (!animals.length) {
    notify(`Primero agregá un ${animalType} al perfil del tutor.`, true);
    return;
  }
  const animalOptions = `<option value="">Seleccioná un ${animalType}</option>${animals.map(animal => {
    const name = animal.nombreperro || animal.nombregato;
    return `<option value="${esc(animal.id)}" ${String(animal.id) === String(selectedAnimalId) ? "selected" : ""}>${esc(name)} · ${esc(animal.raza)}</option>`;
  }).join("")}`;
  openModal("Registrar multa", `<form id="add-fine-form" class="form-grid" autocomplete="off">
    ${selectField(animalType === "gato" ? "Gato" : "Perro", animalType === "gato" ? "gatoid" : "perroid", animalOptions, true)}
    ${field("Importe (ARS)", "monto", "Ej. 15000", "number", "", true)}
    ${field("Fecha y hora", "fechahora", "", "datetime-local")}
    <div class="field span-2"><label for="new-fine-description">Descripción de la infracción</label><textarea id="new-fine-description" name="descripcion" autocomplete="off" required placeholder="Detalle de la infracción"></textarea></div>
    <div class="form-actions span-2"><button class="btn">Registrar multa</button><button class="btn btn-light" type="button" data-cancel>Cancelar</button></div>
  </form>`);
  const modal = document.getElementById("record-modal");
  modal.querySelector("[data-cancel]").addEventListener("click", () => {
    modal.remove();
    if (parentModal) showTutorDetails(tutorId).catch(error => notify(error.message, true));
  });
  const form = modal.querySelector("#add-fine-form");
  if (selectedAnimalId) {
    const fieldName = animalType === "gato" ? "gatoid" : "perroid";
    form.elements[fieldName].value = selectedAnimalId;
  }
  form.addEventListener("submit", async event => {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    if (animalType === "gato") {
      values.gatoid = Number(values.gatoid);
      delete values.perroid;
    } else {
      values.perroid = Number(values.perroid);
      delete values.gatoid;
    }
    values.tutorid = Number(tutorId);
    values.monto = Number(values.monto);
    values.estado = "Pendiente";
    if (values.fechahora) values.fechahora = new Date(values.fechahora).toISOString();
    else delete values.fechahora;
    try {
      await api("/multas", { method: "POST", body: values });
      modal.remove();
      parentModal?.remove();
      notify("Multa registrada.");
      if (parentModal) await showTutorDetails(tutorId);
      else if (animalType === "gato") await showCatDetails(selectedAnimalId);
      else await showDogDetails(selectedAnimalId);
    } catch (error) { notify(error.message, true); }
  });
}

async function showFineDetails(id) {
  const fine = await api(`/multas/buscar?id=${encodeURIComponent(id)}`);
  const isPending = String(fine.estado || "").toLowerCase() === "pendiente";
  openModal("Detalle de multa", `<div class="detail-grid">${detailItem("Tutor responsable", fine.nombretutor)}${detailItem("Perro", fine.nombreperro)}${detailItem("Fecha y hora", dateText(fine.fechahora))}${detailItem("Importe", money(fine.monto))}${detailItem("Estado", fine.estado)}${detailItem("Teléfono", fine.telefono)}${detailItem("Dirección", fine.direccion)}</div><div class="notice">${esc(fine.descripcion)}</div>${isPending ? `<div class="form-actions fine-paid-actions"><button class="btn" data-mark-fine-paid>Marcar como pagada</button></div>` : ""}`);
  if (isPending) {
    document.querySelector("#record-modal [data-mark-fine-paid]").addEventListener("click", async event => {
      const button = event.currentTarget;
      button.disabled = true;
      try {
        await api(`/multas?id=${encodeURIComponent(fine.id)}&estado=Pagada`, { method: "PATCH" });
        notify("Multa marcada como pagada.");
        await showFineDetails(fine.id);
        const content = document.getElementById("content");
        if (state.page === "multas") await renderFines(content);
      } catch (error) {
        button.disabled = false;
        notify(error.message, true);
      }
    });
  }
}
async function renderFines(content) {
  const fines = await api("/multas");
  const rows = fines.map(item => `<tr class="clickable-row" data-open-fine="${esc(item.id)}"><td><button class="btn btn-light btn-small" data-action="view-fine" data-id="${esc(item.id)}">Ver detalle</button></td><td>${esc(item.nombretutor || "—")}</td><td>${dateText(item.fechahora)}</td><td>${esc(item.descripcion || "—")}</td><td>${statusBadge(item.estado)}</td><td>${money(item.monto)}</td><td><button class="btn btn-danger btn-small" data-action="delete-fine" data-id="${esc(item.id)}">Eliminar</button></td></tr>`).join("");
  content.innerHTML = `${heading("multas")}
    ${card("Filtrar multas", "Filtrá por período y estado; podés combinar varios criterios.", `<form id="fine-search" class="toolbar-form" autocomplete="off">
      ${field("Año", "anio", "2026", "number")}${field("Mes", "mes", "1–12", "number")}${field("Día", "dia", "1–31", "number")}${field("Hora", "hora", "0–23", "number")}
      ${selectField("Estado", "estado", `<option value="">Todos</option><option>Pendiente</option><option>Pagada</option><option>Anulada</option>`)}
      <div class="form-actions"><button class="btn">Buscar</button><button class="btn btn-light" type="reset">Limpiar</button></div></form>`)}
    ${card("Registro de multas", `${fines.length} registros`, table(["Ficha", "Tutor", "Fecha y hora", "Infracción", "Estado", "Importe", "Acciones"], rows, "No hay multas que coincidan con la búsqueda."))}
    <div class="notice">Para registrar una multa, abrí el perfil del tutor o del perro y elegí «Registrar multa».</div>`;
  bindFines(content);
}

function bindFines(content) {
  document.getElementById("fine-search").addEventListener("submit", async event => {
    event.preventDefault();
    try { const values = Object.fromEntries(new FormData(event.currentTarget)); const items = await api(`/multas${query(values)}`); await renderFineTable(content, items); }
    catch (error) { notify(error.message, true); }
  });
  document.getElementById("fine-search").addEventListener("reset", () => setTimeout(() => renderFines(content), 0));
  bindFineActions(content);
  bindFineRows(content);
}
async function renderFineTable(content, fines) {
  const rows = fines.map(item => `<tr class="clickable-row" data-open-fine="${esc(item.id)}"><td><button class="btn btn-light btn-small" data-action="view-fine" data-id="${esc(item.id)}">Ver detalle</button></td><td>${esc(item.nombretutor || "—")}</td><td>${dateText(item.fechahora)}</td><td>${esc(item.descripcion || "—")}</td><td>${statusBadge(item.estado)}</td><td>${money(item.monto)}</td><td><button class="btn btn-danger btn-small" data-action="delete-fine" data-id="${esc(item.id)}">Eliminar</button></td></tr>`).join("");
  const tableElement = content.querySelector(".table-wrap");
  if (tableElement) tableElement.outerHTML = table(["Ficha", "Tutor", "Fecha y hora", "Infracción", "Estado", "Importe", "Acciones"], rows, "No hay multas que coincidan.");
  const count = content.querySelector(".card .card-heading p");
  if (count) count.textContent = `${fines.length} registros`;
  bindFineActions(content);
  bindFineRows(content);
}
function bindFineRows(content) {
  content.querySelectorAll("[data-open-fine]").forEach(row => {
    if (row.dataset.bound) return;
    row.dataset.bound = "true";
    row.addEventListener("click", () => showFineDetails(row.dataset.openFine).catch(error => notify(error.message, true)));
  });
}
function bindFineActions(content) {
  content.querySelectorAll('[data-action="view-fine"], [data-action="delete-fine"]').forEach(button => {
    if (button.dataset.bound) return;
    button.dataset.bound = "true";
    button.addEventListener("click", async event => {
      event.stopPropagation();
      const id = button.dataset.id;
      try {
        if (button.dataset.action === "view-fine") {
          await showFineDetails(id);
        } else if (button.dataset.action === "delete-fine") {
          if (!confirm("¿Eliminar esta multa? La operación no se puede deshacer.")) return;
          await api(`/multas?id=${encodeURIComponent(id)}`, { method: "DELETE" });
          notify("Multa eliminada.");
        }
        if (button.dataset.action === "delete-fine") await renderFines(content);
      } catch (error) { notify(error.message, true); }
    });
  });
}
