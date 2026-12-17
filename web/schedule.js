const el = id => document.getElementById(id);
const date = el("date");
const list = el("list");
const teacher = el("teacher");
let lessons = [];
let weekly = true;
let workload = {};
let section = "calendar";

function renderHours() {
  const data = workload[teacher.value];
  const compare = section === "compare";
  add(list, "h2", "Осенний семестр 2026");
  const totals = add(list, "div", "");
  totals.className = "totals";
  for (const [label, hours] of [["План", data.plan], ["В расписании", data.scheduled]]) {
    const tile = add(totals, "div", label);
    add(tile, "strong", hours === null ? "Нет плана" : hours + " ч");
  }
  const rows = data.rows.filter(row => compare || row.plan !== null);
  if (!rows.length) {
    add(list, "p", "Для выбранного преподавателя нет строк в плане нагрузки.");
    return;
  }
  const table = add(list, "table", "");
  const header = table.createTHead().insertRow();
  const columns = ["Дисциплина", "Группа", "План, ч"];
  if (compare) columns.push("По расписанию, ч", "Разница, ч");
  for (const label of columns) add(header, "th", label).scope = "col";
  const body = table.createTBody();
  for (const row of rows) {
    const tr = body.insertRow();
    const values = [row.subject === "БД" ? "Базы данных" : row.subject, row.group, row.plan ?? "Нет плана"];
    const diff = row.difference;
    if (compare) values.push(row.scheduled ?? "Нет занятий", diff === null ? "" : diff > 0 ? "+" + diff : diff);
    values.forEach((value, i) => {
      const cell = add(tr, "td", value);
      cell.dataset.label = columns[i];
      if (i === 4 && diff) cell.className = "deviation";
    });
  }
  if (compare) add(list, "small", "Разница — часы по расписанию за вычетом плана. Если строка есть только в одном файле, разница не рассчитывается.");
}


// Dates are calendar days. UTC keeps the same date in every local time zone.
function shift(s, delta) {
  const day = new Date(s);
  day.setUTCDate(day.getUTCDate() + delta);
  return day.toISOString().slice(0, 10);
}
function format(s, options) {
  return new Date(s).toLocaleDateString("ru-RU", {timeZone:"UTC", ...options});
}
function range() {
  const offset = (new Date(date.value).getUTCDay() + 6) % 7;
  const start = weekly ? shift(date.value, -offset) : date.value;
  return [start, shift(start, weekly ? 6 : 0)];
}
function add(parent, tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  parent.append(node);
  return node;
}
function render() {
  list.replaceChildren();
  document.querySelector(".bar").hidden = section !== "calendar";
  document.querySelectorAll("nav button").forEach(button =>
    button.setAttribute("aria-pressed", button.id === section));
  if (section !== "calendar") return renderHours();
  el("week").setAttribute("aria-pressed", weekly);
  el("day").setAttribute("aria-pressed", !weekly);
  if (!date.value || !date.validity.valid) {
    el("prev").disabled = el("next").disabled = true;
    add(list, "p", "Выберите дату с 1 сентября по 31 декабря 2026 года.");
    return;
  }
  const [from,to] = range();
  el("prev").disabled = from <= date.min;
  el("next").disabled = to >= date.max;
  const rows = lessons.filter(x => x.teacher === teacher.value && x.date >= from && x.date <= to);
  const summary = add(list,"div","");
  summary.className = "summary";
  const short = s => format(s, {day:"numeric",month:"long"});
  add(summary,"h2", weekly ? short(from) + " — " + short(to) : short(from));
  add(summary,"b","Занятий: " + rows.length + " · " + rows.length * 2 + " ч");
  if (!rows.length) add(list,"p","Занятий нет");
  let last;
  for (const row of rows) {
    if (last !== row.date) {
      add(list,"h3",format(row.date,{weekday:"long",day:"numeric",month:"long"}));
      last = row.date;
    }
    const item = add(list,"article","");
    add(item,"time",row.time);
    add(item,"strong",row.subject === "БД" ? "Базы данных" : row.subject);
    add(item,"span","Группа " + row.group);
    add(item,"span","Ауд. " + row.room);
  }
}
function move(direction) {
  if (!date.value || !date.validity.valid) return;
  const target = shift(date.value, direction * (weekly ? 7 : 1));
  date.value = target < date.min ? date.min : target > date.max ? date.max : target;
  render();
}
async function start() {
  const response = await fetch("/schedule.json");
  if (!response.ok) throw new Error();
  const data = await response.json();
  displayData(data);
  teacher.onchange = date.onchange = render;
  for (const button of document.querySelectorAll("nav button")) {
    button.onclick = () => { section = button.id; render(); };
  }
  el("day").onclick = () => {weekly = false; render();};
  el("week").onclick = () => {weekly = true; render();};
  el("prev").onclick = () => move(-1);
  el("next").onclick = () => move(1);
}
start().catch(() => {list.textContent = "Не удалось загрузить расписание. Обновите страницу.";});

function displayData(data) {
  const previous = teacher.value;
  lessons = data.lessons;
  workload = data.workload;
  teacher.replaceChildren();
  for (const code of data.teachers) teacher.add(new Option(code,code));
  if (data.teachers.includes(previous)) teacher.value = previous;
  render();
}
el("upload").onsubmit = async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const submit = form.querySelector("button");
  const msg = el("message");
  submit.disabled = true;
  msg.textContent = "Читаем файлы…";
  msg.className = "";
  try {
    const response = await fetch("/import", {
      method:"POST", headers:{"X-Kafedra":"S1"}, body:new FormData(form)
    });
    const data = await response.json();
    if (!response.ok) {
      msg.className = "error";
      msg.textContent = data.error + " Данные не изменены.";
      return;
    }
    displayData(data);
    msg.textContent = "Данные обновлены. Строк плана: " + data.plan.length + ". Занятий: " + lessons.length + ".";
  } catch {
    msg.className = "error";
    msg.textContent = "Не удалось получить ответ. Обновите страницу и проверьте расписание.";
  } finally {
    submit.disabled = false;
  }
};
