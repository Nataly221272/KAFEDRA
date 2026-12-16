const el = id => document.getElementById(id);
const date = el("date");
const list = el("list");
const teacher = el("teacher");
let lessons = [];
let weekly = true;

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
  lessons = data.lessons;
  for (const code of data.teachers) teacher.add(new Option(code,code));
  teacher.onchange = date.onchange = render;
  el("day").onclick = () => {weekly = false; render();};
  el("week").onclick = () => {weekly = true; render();};
  el("prev").onclick = () => move(-1);
  el("next").onclick = () => move(1);
  render();
}
start().catch(() => {list.textContent = "Не удалось загрузить расписание. Обновите страницу.";});
