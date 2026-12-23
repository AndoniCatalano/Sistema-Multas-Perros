function showCatForm(tutor, parentModal) {
  openModal("Agregar gato", `<div class="notice">El nuevo gato quedará vinculado a ${esc(tutor.nombretutor)}.</div>
    <form id="add-cat-form" class="form-grid" enctype="multipart/form-data" autocomplete="off">
      ${field("Nombre", "nombregato", "Nombre del gato", "text", "", true)}
      ${field("Raza", "raza", "Raza", "text", "", true)}
      ${selectField("Género", "genero", `<option value="">Seleccioná</option><option value="Macho">Macho</option><option value="Hembra">Hembra</option>`, true)}
      ${selectField("Color predominante", "colorBase", dogColorOptions(), true)}
      ${selectField("Color secundario (opcional)", "colorSecundario", dogSecondaryColorOptions())}
      ${selectField("Edad", "edad", dogAgeOptions(), true)}
      ${selectField("Tamaño", "tamanio", dogSizeOptions(), true)}
      <div class="field span-2"><label for="new-cat-photo">Foto (JPG o PNG)</label><input id="new-cat-photo" name="foto" type="file" accept=".jpg,.jpeg,.png,image/jpeg,image/png" required></div>
      <div class="form-actions span-2"><button class="btn">Guardar gato</button><button class="btn btn-light" type="button" data-cancel>Cancelar</button></div>
    </form>`);
  const modal = document.getElementById("record-modal");
  modal.querySelector("[data-cancel]").addEventListener("click", () => { modal.remove(); parentModal.remove(); showTutorDetails(tutor.id); });
  modal.querySelector("#add-cat-form").addEventListener("submit", async event => {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    const colorBase = values.get("colorBase");
    const colorSecundario = values.get("colorSecundario");
    values.set("color", colorSecundario ? `${colorBase}, ${colorSecundario}` : colorBase);
    values.delete("colorBase");
    values.delete("colorSecundario");
    values.set("tutorid", tutor.id);
    try {
      await api("/gatos", { method: "POST", body: values });
      modal.remove(); parentModal.remove(); notify("Gato agregado al perfil del tutor."); await showTutorDetails(tutor.id);
    } catch (error) { notify(error.message, true); }
  });
}

async function renderCats(content, filteredCats = null) {
  const cats = filteredCats || await api("/gatos");
  state.cats = cats;
  const rows = cats.map(item => {
    const fotoUrl = catPhotoUrl(item.foto);
    return `<tr class="clickable-row" data-action="view-cat" data-id="${esc(item.id)}">
      <td>${fotoUrl ? `<button class="dog-photo-thumb-button" type="button" data-cat-photo="${esc(fotoUrl)}" data-cat-name="${esc(item.nombregato)}"><img class="dog-photo-thumb" src="${esc(fotoUrl)}" alt=""></button>` : "—"}</td>
      <td>${esc(item.nombregato)}</td><td>${esc(item.raza)}</td><td>${esc(item.genero)}</td><td>${esc(item.color)}</td><td>${esc(item.edad)}</td><td>${esc(item.tamanio)}</td><td>${esc(item.nombretutor || "—")}</td></tr>`;
  }).join("");
  content.innerHTML = `${heading("gatos")}
    ${card("Buscar en el padrón", "Combiná filtros para encontrar gatos.", `<form id="cat-search" class="toolbar-form" autocomplete="off">
      ${field("Nombre", "nombre", "Nombre del gato")}${field("Raza", "raza", "Raza")}
      ${selectField("Color principal", "colorPrincipal", dogColorOptions())}
      ${selectField("Color secundario", "colorSecundario", dogSecondaryColorOptions())}
      ${selectField("Género", "genero", `<option value="">Todos</option><option value="Macho">Macho</option><option value="Hembra">Hembra</option>`)}
      ${selectField("Edad", "edad", dogAgeFilterOptions())}${selectField("Tamaño", "tamanio", dogSizeFilterOptions())}
      <div class="form-actions"><button class="btn">Buscar</button><button class="btn btn-light" type="reset">Limpiar</button></div></form>`)}
    ${card("Gatos registrados", `${cats.length} registros`, table(["Foto", "Nombre", "Raza", "Género", "Color", "Edad", "Tamaño", "Tutor"], rows, "No hay gatos que coincidan con la búsqueda."))}`;
  bindCatPage(content);
}

function bindCatPage(content) {
  document.getElementById("cat-search").addEventListener("submit", async event => {
    event.preventDefault();
    try {
      const values = Object.fromEntries(new FormData(event.currentTarget));
      const color = [values.colorPrincipal, values.colorSecundario].filter(Boolean).join(", ");
      delete values.colorPrincipal; delete values.colorSecundario;
      if (color) values.color = color;
      await renderCats(content, await api(`/gatos${query(values)}`));
    } catch (error) { notify(error.message, true); }
  });
  document.getElementById("cat-search").addEventListener("reset", () => setTimeout(() => renderCats(content), 0));
  content.querySelectorAll("[data-action]").forEach(button => button.addEventListener("click", async event => {
    const photoButton = event.target.closest("[data-cat-photo]");
    if (photoButton) { event.stopPropagation(); openCatPhoto(photoButton.dataset.catPhoto, photoButton.dataset.catName); return; }
    event.stopPropagation();
    try { if (button.dataset.action === "view-cat") await showCatDetails(button.dataset.id); }
    catch (error) { notify(error.message, true); }
  }));
}

async function showCatDetails(id) {
  const [cat, fines] = await Promise.all([
    api(`/gatos/buscar?id=${encodeURIComponent(id)}`),
    api(`/multas/gato?id=${encodeURIComponent(id)}`)
  ]);
  const fineRows = fines.map(fine => `<tr class="clickable-row" data-modal-fine="${esc(fine.id)}"><td>${dateText(fine.fechahora)}</td><td>${esc(fine.descripcion)}</td><td>${statusBadge(fine.estado)}</td><td>${money(fine.monto)}</td></tr>`).join("");
  const fotoUrl = catPhotoUrl(cat.foto);
  openModal(cat.nombregato, `
    ${fotoUrl ? `<button class="dog-photo-zoom" type="button" data-cat-photo="${esc(fotoUrl)}" data-cat-name="${esc(cat.nombregato)}"><img class="dog-photo" src="${esc(fotoUrl)}" alt="Foto de ${esc(cat.nombregato)}"></button>` : ""}
    <div class="detail-grid">${detailItem("Raza", cat.raza)}${detailItem("Género", cat.genero)}${detailItem("Color", cat.color)}${detailItem("Edad", cat.edad)}${detailItem("Tamaño", cat.tamanio)}${detailItem("Tutor", cat.nombretutor)}${detailItem("Teléfono", cat.telefono)}${detailItem("Dirección", cat.direccion)}</div>
    <section><div class="card-heading"><div><h2>Multas del gato</h2><p>${fines.length} registros</p></div><div class="actions"><button class="btn btn-light btn-small" data-edit-cat>Editar gato</button><button class="btn btn-small" data-add-fine>Registrar multa</button></div></div>${table(["Fecha", "Infracción", "Estado", "Importe"], fineRows, "Este gato todavía no tiene multas.")}</section>`);
  const modal = document.getElementById("record-modal");
  modal.querySelector("[data-cat-photo]")?.addEventListener("click", event => openCatPhoto(event.currentTarget.dataset.catPhoto, event.currentTarget.dataset.catName));
  modal.querySelectorAll("[data-modal-fine]").forEach(row => row.addEventListener("click", () => showFineDetails(row.dataset.modalFine)));
  modal.querySelector("[data-add-fine]").addEventListener("click", () => showFineForm([cat], cat.tutorid, cat.id, modal, "gato"));
  modal.querySelector("[data-edit-cat]").addEventListener("click", () => showCatEditForm(cat, modal).catch(error => notify(error.message, true)));
}

function catPhotoUrl(photo) { return dogPhotoUrl(photo); }
function openCatPhoto(photoUrl, catName) { openDogPhoto(photoUrl, catName); }

async function showCatEditForm(cat, parentModal) {
  const tutors = await api("/tutores");
  const tutorOptions = tutors.map(tutor => `<option value="${esc(tutor.id)}" ${String(tutor.id) === String(cat.tutorid) ? "selected" : ""}>${esc(tutor.nombretutor)} · ${esc(tutor.dni)}</option>`).join("");
  const catColor = splitDogColor(cat.color);
  const fotoActualUrl = catPhotoUrl(cat.foto);
  openModal("Editar gato", `<form id="edit-cat-form" class="form-grid" enctype="multipart/form-data" autocomplete="off">
    ${selectField("Tutor responsable", "tutorid", tutorOptions, true)}
    ${field("Nombre", "nombregato", "Nombre del gato", "text", cat.nombregato, true)}
    ${field("Raza", "raza", "Raza", "text", cat.raza, true)}
    ${selectField("Género", "genero", `<option value="Macho" ${cat.genero === "Macho" ? "selected" : ""}>Macho</option><option value="Hembra" ${cat.genero === "Hembra" ? "selected" : ""}>Hembra</option>`, true)}
    ${selectField("Color predominante", "colorBase", dogColorOptions(catColor.base), true)}
    ${selectField("Color secundario (opcional)", "colorSecundario", dogSecondaryColorOptions(catColor.detail))}
    ${selectField("Edad", "edad", dogAgeOptions(cat.edad), true)}
    ${selectField("Tamaño", "tamanio", dogSizeOptions(cat.tamanio), true)}
    ${fotoActualUrl ? `<div class="field span-2"><label>Foto actual</label><img class="dog-photo" src="${esc(fotoActualUrl)}" alt="Foto actual de ${esc(cat.nombregato)}"></div>` : ""}
    <div class="field span-2"><label for="edit-cat-photo">Nueva foto (opcional, JPG o PNG)</label><input id="edit-cat-photo" name="foto" type="file" accept=".jpg,.jpeg,.png,image/jpeg,image/png"></div>
    <div class="form-actions span-2"><button class="btn">Guardar cambios</button><button class="btn btn-danger btn-small" type="button" data-delete-cat>Eliminar gato</button><button class="btn btn-light" type="button" data-cancel>Cancelar</button></div>
  </form>`);
  const modal = document.getElementById("record-modal");
  modal.querySelector("[data-cancel]").addEventListener("click", () => { modal.remove(); parentModal.remove(); showCatDetails(cat.id); });
  modal.querySelector("[data-delete-cat]").addEventListener("click", async () => {
    if (!confirm("¿Eliminar este gato? La operación no se puede deshacer.")) return;
    try { await api(`/gatos?id=${encodeURIComponent(cat.id)}`, { method: "DELETE" }); modal.remove(); parentModal.remove(); notify("Gato eliminado."); await renderCats(document.getElementById("content")); }
    catch (error) { notify(error.message, true); }
  });
  modal.querySelector("#edit-cat-form").addEventListener("submit", async event => {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    const colorBase = values.get("colorBase");
    const colorSecundario = values.get("colorSecundario");
    values.set("color", colorSecundario ? `${colorBase}, ${colorSecundario}` : colorBase);
    values.delete("colorBase"); values.delete("colorSecundario");
    try { await api(`/gatos?id=${encodeURIComponent(cat.id)}`, { method: "PUT", body: values }); modal.remove(); parentModal.remove(); notify("Gato actualizado."); await showCatDetails(cat.id); }
    catch (error) { notify(error.message, true); }
  });
}
