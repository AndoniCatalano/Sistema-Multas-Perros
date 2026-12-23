function showDogForm(tutor, parentModal) {
  openModal("Agregar perro", `<div class="notice">El nuevo perro quedará vinculado a ${esc(tutor.nombretutor)}.</div>
    <form id="add-dog-form" class="form-grid" enctype="multipart/form-data" autocomplete="off">
      ${field("Nombre", "nombreperro", "Nombre del perro", "text", "", true)}
      ${field("Raza", "raza", "Raza", "text", "", true)}
      ${selectField("Género", "genero", `<option value="">Seleccioná</option><option value="Macho">Macho</option><option value="Hembra">Hembra</option>`, true)}
      ${selectField("Color predominante", "colorBase", dogColorOptions(), true)}
      ${selectField("Color secundario (opcional)", "colorSecundario", dogSecondaryColorOptions())}
      ${selectField("Edad", "edad", dogAgeOptions(), true)}
      ${selectField("Tamaño", "tamanio", dogSizeOptions(), true)}
      <div class="field span-2"><label for="new-dog-photo">Foto (JPG o PNG)</label><input id="new-dog-photo" name="foto" type="file" accept=".jpg,.jpeg,.png,image/jpeg,image/png" autocomplete="off" required></div>
      <div class="form-actions span-2"><button class="btn">Guardar perro</button><button class="btn btn-light" type="button" data-cancel>Cancelar</button></div>
    </form>`);
  const modal = document.getElementById("record-modal");
  modal.querySelector("[data-cancel]").addEventListener("click", () => { modal.remove(); parentModal.remove(); showTutorDetails(tutor.id); });
  modal.querySelector("#add-dog-form").addEventListener("submit", async event => {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    const colorBase = values.get("colorBase");
    const colorSecundario = values.get("colorSecundario");
    values.set("color", colorSecundario ? `${colorBase}, ${colorSecundario}` : colorBase);
    values.delete("colorBase");
    values.delete("colorSecundario");
    values.set("tutorid", tutor.id);
    try {
      await api("/perros", { method: "POST", body: values });
      modal.remove();
      parentModal.remove();
      notify("Perro agregado al perfil del tutor.");
      await showTutorDetails(tutor.id);
    } catch (error) { notify(error.message, true); }
  });
}

async function renderDogs(content, filteredDogs = null) {
  const dogs = filteredDogs || await api("/perros");
  state.dogs = dogs;
  const rows = dogs.map(item => {
    const fotoUrl = dogPhotoUrl(item.foto);
    return `<tr class="clickable-row" data-action="view-dog" data-id="${esc(item.id)}">
      <td>${fotoUrl ? `<button class="dog-photo-thumb-button" type="button" data-dog-photo="${esc(fotoUrl)}" data-dog-name="${esc(item.nombreperro)}" aria-label="Ver foto grande de ${esc(item.nombreperro)}"><img class="dog-photo-thumb" src="${esc(fotoUrl)}" alt=""></button>` : "—"}</td>
      <td>${esc(item.nombreperro)}</td><td>${esc(item.raza)}</td><td>${esc(item.genero)}</td><td>${esc(item.color)}</td><td>${esc(item.edad)}</td><td>${esc(item.tamanio)}</td><td>${esc(item.nombretutor || "—")}</td></tr>`;
  }).join("");
  content.innerHTML = `${heading("perros")}
    ${card("Buscar en el padrón", "Combiná filtros para encontrar perros.", `<form id="dog-search" class="toolbar-form" autocomplete="off">
      ${field("Nombre", "nombre", "Nombre del perro")}${field("Raza", "raza", "Raza")}
      ${selectField("Color principal", "colorPrincipal", dogColorOptions())}
      ${selectField("Color secundario", "colorSecundario", dogSecondaryColorOptions())}
      ${selectField("Género", "genero", `<option value="">Todos</option><option value="Macho">Macho</option><option value="Hembra">Hembra</option>`)}
      ${selectField("Edad", "edad", dogAgeFilterOptions())}
      ${selectField("Tamaño", "tamanio", dogSizeFilterOptions())}
      <div class="form-actions"><button class="btn">Buscar</button><button class="btn btn-light" type="reset">Limpiar</button></div></form>`)}
    ${card("Perros registrados", `${dogs.length} registros`, table(["Foto", "Nombre", "Raza", "Género", "Color", "Edad", "Tamaño", "Tutor"], rows, "No hay perros que coincidan con la búsqueda."))}`;
  bindDogPage(content);
}

function bindDogPage(content) {
  document.getElementById("dog-search").addEventListener("submit", async event => {
    event.preventDefault();
    try {
      const values = Object.fromEntries(new FormData(event.currentTarget));
      const colorPrincipal = values.colorPrincipal;
      const colorSecundario = values.colorSecundario;
      const color = [colorPrincipal, colorSecundario].filter(Boolean).join(", ");
      delete values.colorPrincipal;
      delete values.colorSecundario;
      if (color) values.color = color;
      await renderDogs(content, await api(`/perros${query(values)}`));
    }
    catch (error) { notify(error.message, true); }
  });
  document.getElementById("dog-search").addEventListener("reset", () => setTimeout(() => renderDogs(content), 0));
  content.querySelectorAll("[data-action]").forEach(button => button.addEventListener("click", async event => {
    const photoButton = event.target.closest("[data-dog-photo]");
    if (photoButton) {
      event.stopPropagation();
      openDogPhoto(photoButton.dataset.dogPhoto, photoButton.dataset.dogName);
      return;
    }
    event.stopPropagation();
    const id = button.dataset.id;
    try {
      if (button.dataset.action === "view-dog") {
        await showDogDetails(id);
      }
    } catch (error) { notify(error.message, true); }
  }));
}
async function showDogDetails(id) {
  const [dog, fines] = await Promise.all([
    api(`/perros/buscar?id=${encodeURIComponent(id)}`),
    api(`/multas/perro?id=${encodeURIComponent(id)}`)
  ]);
  const fineRows = fines.map(fine => `<tr class="clickable-row" data-modal-fine="${esc(fine.id)}"><td>${dateText(fine.fechahora)}</td><td>${esc(fine.descripcion)}</td><td>${statusBadge(fine.estado)}</td><td>${money(fine.monto)}</td></tr>`).join("");
  const fotoUrl = dogPhotoUrl(dog.foto);
  openModal(dog.nombreperro, `
    ${fotoUrl ? `<button class="dog-photo-zoom" type="button" data-dog-photo="${esc(fotoUrl)}" data-dog-name="${esc(dog.nombreperro)}" aria-label="Ampliar foto de ${esc(dog.nombreperro)}"><img class="dog-photo" src="${esc(fotoUrl)}" alt="Foto de ${esc(dog.nombreperro)}"></button>` : ""}
    <div class="detail-grid">${detailItem("Raza", dog.raza)}${detailItem("Género", dog.genero)}${detailItem("Color", dog.color)}${detailItem("Edad", dog.edad)}${detailItem("Tamaño", dog.tamanio)}${detailItem("Tutor", dog.nombretutor)}${detailItem("Teléfono", dog.telefono)}${detailItem("Dirección", dog.direccion)}</div>
    <section><div class="card-heading"><div><h2>Multas del perro</h2><p>${fines.length} registros · seleccioná una multa para ver el detalle</p></div><div class="actions"><button class="btn btn-light btn-small" data-edit-dog>Editar perro</button><button class="btn btn-small" data-add-fine>Registrar multa</button></div></div>${table(["Fecha", "Infracción", "Estado", "Importe"], fineRows, "Este perro todavía no tiene multas.")}</section>`);
  const modal = document.getElementById("record-modal");
  modal.querySelector("[data-dog-photo]")?.addEventListener("click", event => {
    openDogPhoto(event.currentTarget.dataset.dogPhoto, event.currentTarget.dataset.dogName);
  });
  modal.querySelectorAll("[data-modal-fine]").forEach(row => row.addEventListener("click", () => showFineDetails(row.dataset.modalFine)));
  modal.querySelector("[data-add-fine]").addEventListener("click", () => showFineForm([dog], dog.tutorid, dog.id, modal));
  modal.querySelector("[data-edit-dog]").addEventListener("click", () => showDogEditForm(dog, modal).catch(error => notify(error.message, true)));
}

function dogPhotoUrl(photo) {
  if (!photo || !(photo.startsWith("/Public/") || /^https?:\/\//i.test(photo))) return "";
  return photo.startsWith("/Public/") ? `${state.api.replace(/\/+$/, "")}${photo}` : photo;
}

function openDogPhoto(photoUrl, dogName) {
  openModal(`Foto de ${dogName}`, `<img class="dog-photo-full" src="${esc(photoUrl)}" alt="Foto ampliada de ${esc(dogName)}">`);
  const backdrop = document.getElementById("record-modal");
  backdrop.classList.add("photo-lightbox-backdrop");
  backdrop.querySelector(".modal").classList.add("photo-lightbox-modal");
  backdrop.querySelector(".modal-body").classList.add("photo-lightbox-body");
}

async function showDogEditForm(dog, parentModal) {
  const tutors = await api("/tutores");
  const tutorOptions = tutors.map(tutor => `<option value="${esc(tutor.id)}" ${String(tutor.id) === String(dog.tutorid) ? "selected" : ""}>${esc(tutor.nombretutor)} · ${esc(tutor.dni)}</option>`).join("");
  const dogColor = splitDogColor(dog.color);
  const fotoActualUrl = dogPhotoUrl(dog.foto);
  openModal("Editar perro", `<form id="edit-dog-form" class="form-grid" enctype="multipart/form-data" autocomplete="off">
    ${selectField("Tutor responsable", "tutorid", tutorOptions, true)}
    ${field("Nombre", "nombreperro", "Nombre del perro", "text", dog.nombreperro, true)}
    ${field("Raza", "raza", "Raza", "text", dog.raza, true)}
    ${selectField("Género", "genero", `<option value="Macho" ${dog.genero === "Macho" ? "selected" : ""}>Macho</option><option value="Hembra" ${dog.genero === "Hembra" ? "selected" : ""}>Hembra</option>`, true)}
    ${selectField("Color predominante", "colorBase", dogColorOptions(dogColor.base), true)}
    ${selectField("Color secundario (opcional)", "colorSecundario", dogSecondaryColorOptions(dogColor.detail))}
    ${selectField("Edad", "edad", dogAgeOptions(dog.edad), true)}
    ${selectField("Tamaño", "tamanio", dogSizeOptions(dog.tamanio), true)}
    ${fotoActualUrl ? `<div class="field span-2"><label>Foto actual</label><img class="dog-photo" src="${esc(fotoActualUrl)}" alt="Foto actual de ${esc(dog.nombreperro)}"></div>` : ""}
    <div class="field span-2"><label for="edit-dog-photo">Nueva foto (opcional, JPG o PNG)</label><input id="edit-dog-photo" name="foto" type="file" accept=".jpg,.jpeg,.png,image/jpeg,image/png" autocomplete="off"></div>
    <div class="form-actions span-2"><button class="btn">Guardar cambios</button><button class="btn btn-danger btn-small" type="button" data-delete-dog>Eliminar perro</button><button class="btn btn-light" type="button" data-cancel>Cancelar</button></div>
  </form>`);
  const modal = document.getElementById("record-modal");
  modal.querySelector("[data-cancel]").addEventListener("click", () => { modal.remove(); parentModal.remove(); showDogDetails(dog.id); });
  modal.querySelector("[data-delete-dog]").addEventListener("click", async () => {
    if (!confirm("¿Eliminar este perro? La operación no se puede deshacer.")) return;
    try {
      await api(`/perros?id=${encodeURIComponent(dog.id)}`, { method: "DELETE" });
      modal.remove();
      parentModal.remove();
      notify("Perro eliminado.");
      await renderDogs(document.getElementById("content"));
    } catch (error) { notify(error.message, true); }
  });
  modal.querySelector("#edit-dog-form").addEventListener("submit", async event => {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    const colorBase = values.get("colorBase");
    const colorSecundario = values.get("colorSecundario");
    values.set("color", colorSecundario ? `${colorBase}, ${colorSecundario}` : colorBase);
    values.delete("colorBase");
    values.delete("colorSecundario");
    values.set("tutorid", values.get("tutorid"));
    try {
      await api(`/perros?id=${encodeURIComponent(dog.id)}`, { method: "PUT", body: values });
      modal.remove();
      parentModal.remove();
      notify("Perro actualizado.");
      await showDogDetails(dog.id);
    } catch (error) { notify(error.message, true); }
  });
}
