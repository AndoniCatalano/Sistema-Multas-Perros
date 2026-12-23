const heading = (page, action = "") => `
  <div class="page-heading"><div><div class="section-kicker">CANIS · Gestión</div><h1>${esc(pages[page][0])}</h1><p>${esc(pages[page][1])}</p></div>${action}</div>`;
let fieldSequence = 0;
const field = (label, name, placeholder = "", type = "text", value = "", required = false) => {
  const id = `${name}-${++fieldSequence}`;
  return `<div class="field"><label for="${esc(id)}">${esc(label)}</label><input id="${esc(id)}" name="${esc(name)}" type="${esc(type)}" value="${esc(value)}" placeholder="${esc(placeholder)}" autocomplete="off" ${required ? "required" : ""}></div>`;
};
const selectField = (label, name, options, required = false) => `
  <div class="field"><label for="${esc(name)}">${esc(label)}</label><select id="${esc(name)}" name="${esc(name)}" autocomplete="off" ${required ? "required" : ""}>${options}</select></div>`;
const dogCoatColors = ["Negro", "Blanco", "Marrón", "Gris", "Chocolate", "Canela", "Beige", "Crema", "Dorado", "Otro"];
const dogLifeStages = ["Cachorro", "Adulto", "Anciano"];
const dogSizes = ["Pequeño", "Mediano", "Grande"];
const dogColorOptions = (selected = "") => {
  const colors = dogCoatColors.includes(selected) || !selected ? dogCoatColors : [selected, ...dogCoatColors];
  return `<option value="">Seleccioná un color</option>${colors.map(color => `<option value="${esc(color)}" ${color === selected ? "selected" : ""}>${esc(color)}</option>`).join("")}`;
};
const dogSecondaryColorOptions = (selected = "") => {
  const colors = dogCoatColors.includes(selected) || !selected ? dogCoatColors : [selected, ...dogCoatColors];
  return `<option value="">Sin color secundario</option>${colors.map(color => `<option value="${esc(color)}" ${color === selected ? "selected" : ""}>${esc(color)}</option>`).join("")}`;
};
const dogAgeOptions = (selected = "") => {
  const stages = dogLifeStages.includes(selected) || !selected ? dogLifeStages : [selected, ...dogLifeStages];
  return `<option value="">Seleccioná una etapa</option>${stages.map(stage => `<option value="${esc(stage)}" ${stage === selected ? "selected" : ""}>${esc(stage)}</option>`).join("")}`;
};
const dogSizeOptions = (selected = "") => {
  return `<option value="">Seleccioná un tamaño</option>${dogSizes.map(size => `<option value="${esc(size)}" ${size === selected ? "selected" : ""}>${esc(size)}</option>`).join("")}`;
};
const dogAgeFilterOptions = () => `<option value="">Todas</option>${dogLifeStages.map(stage => `<option value="${esc(stage)}">${esc(stage)}</option>`).join("")}`;
const dogSizeFilterOptions = () => `<option value="">Todos</option>${dogSizes.map(size => `<option value="${esc(size)}">${esc(size)}</option>`).join("")}`;
const splitDogColor = color => {
  const separator = String(color || "").indexOf(",");
  return separator < 0
    ? { base: String(color || ""), detail: "" }
    : { base: String(color).slice(0, separator).trim(), detail: String(color).slice(separator + 1).trim() };
};
const table = (headers, rows, empty = "No hay registros para mostrar.") => `
  <div class="table-wrap"><table><thead><tr>${headers.map(item => `<th>${esc(item)}</th>`).join("")}</tr></thead><tbody>${rows || `<tr><td class="empty" colspan="${headers.length}">${esc(empty)}</td></tr>`}</tbody></table></div>`;
const statusBadge = status => {
  const cls = String(status || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  return `<span class="badge ${["pendiente", "abierta", "pagada", "resuelta", "cerrada", "anulada"].includes(cls) ? `badge-${cls}` : ""}">${esc(status || "Sin estado")}</span>`;
};
const card = (title, description, content, extra = "") => `
  <section class="card"><div class="card-heading"><div><h2>${title}</h2>${description ? `<p>${description}</p>` : ""}</div>${extra}</div>${content}</section>`;
