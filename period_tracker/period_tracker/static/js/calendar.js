/**
 * calendar.js
 * Renders a month grid, colors days based on the /api/calendar-events feed,
 * and handles the symptom-log modal (flow, pain, mood, symptoms, notes).
 */

let currentDate = new Date();
let eventsCache = [];
let selectedDateStr = null;

const grid = document.getElementById("calendarGrid");
const monthLabel = document.getElementById("monthLabel");

async function fetchEvents() {
  const res = await fetch("/api/calendar-events");
  eventsCache = await res.json();
}

function eventsForDay(dateStr) {
  // Returns which event "types" apply to this date (a day can match multiple ranges)
  const matches = [];
  for (const ev of eventsCache) {
    const start = ev.start;
    const end = ev.end || ev.start;
    if (dateStr >= start && dateStr <= end) {
      matches.push(ev.type);
    }
  }
  return matches;
}

function toDateStr(y, m, d) {
  const mm = String(m + 1).padStart(2, "0");
  const dd = String(d).padStart(2, "0");
  return `${y}-${mm}-${dd}`;
}

function renderCalendar() {
  const year = currentDate.getFullYear();
  const month = currentDate.getMonth();

  monthLabel.textContent = currentDate.toLocaleString("default", { month: "long", year: "numeric" });

  const firstDay = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();
  const todayStr = toDateStr(new Date().getFullYear(), new Date().getMonth(), new Date().getDate());

  grid.innerHTML = "";

  // leading blanks
  for (let i = 0; i < firstDay; i++) {
    const blank = document.createElement("div");
    blank.className = "day-cell empty";
    grid.appendChild(blank);
  }

  for (let d = 1; d <= daysInMonth; d++) {
    const dateStr = toDateStr(year, month, d);
    const cell = document.createElement("div");
    cell.className = "day-cell";
    cell.textContent = d;

    const types = eventsForDay(dateStr);
    if (types.includes("period-past")) cell.classList.add("period-past");
    else if (types.includes("period-predicted")) cell.classList.add("period-predicted");
    else if (types.includes("ovulation")) cell.classList.add("ovulation");
    else if (types.includes("fertile-window")) cell.classList.add("fertile-window");

    if (dateStr === todayStr) cell.classList.add("is-today");

    if (types.includes("symptom-marker")) {
      const dot = document.createElement("span");
      dot.className = "symptom-dot";
      cell.appendChild(dot);
    }

    cell.addEventListener("click", () => openModal(dateStr));
    grid.appendChild(cell);
  }
}

document.getElementById("prevMonth").addEventListener("click", () => {
  currentDate.setMonth(currentDate.getMonth() - 1);
  renderCalendar();
});
document.getElementById("nextMonth").addEventListener("click", () => {
  currentDate.setMonth(currentDate.getMonth() + 1);
  renderCalendar();
});

// ---------------------------------------------------------------------
// Symptom modal
// ---------------------------------------------------------------------
const modal = document.getElementById("symptomModal");
const modalDateLabel = document.getElementById("modalDateLabel");
const painRange = document.getElementById("painRange");
const painValue = document.getElementById("painValue");

function openModal(dateStr) {
  selectedDateStr = dateStr;
  modalDateLabel.textContent = new Date(dateStr + "T00:00:00").toLocaleDateString("default", {
    weekday: "long", month: "long", day: "numeric",
  });
  document.querySelectorAll(".flow-btn, .mood-btn, .symptom-btn").forEach(b => b.classList.remove("selected"));
  painRange.value = 0;
  painValue.textContent = 0;
  document.getElementById("notesInput").value = "";
  modal.classList.remove("hidden");
}

document.getElementById("closeModal").addEventListener("click", () => modal.classList.add("hidden"));

painRange.addEventListener("input", () => { painValue.textContent = painRange.value; });

function setupToggleGroup(selector, multi) {
  document.querySelectorAll(selector).forEach(btn => {
    btn.addEventListener("click", () => {
      if (!multi) {
        document.querySelectorAll(selector).forEach(b => b.classList.remove("selected"));
      }
      btn.classList.toggle("selected");
    });
  });
}
setupToggleGroup(".flow-btn", false);
setupToggleGroup(".mood-btn", false);
setupToggleGroup(".symptom-btn", true);

document.getElementById("saveLog").addEventListener("click", async () => {
  const flowBtn = document.querySelector(".flow-btn.selected");
  const moodBtn = document.querySelector(".mood-btn.selected");
  const symptomBtns = document.querySelectorAll(".symptom-btn.selected");

  const payload = {
    date: selectedDateStr,
    flow_intensity: flowBtn ? flowBtn.dataset.value : null,
    pain_level: parseInt(painRange.value, 10),
    mood: moodBtn ? moodBtn.dataset.value : null,
    symptoms: Array.from(symptomBtns).map(b => b.dataset.value),
    notes: document.getElementById("notesInput").value,
  };

  const res = await fetch("/api/log-symptom", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (res.ok) {
    modal.classList.add("hidden");
    await fetchEvents();
    renderCalendar();
  }
});

// ---------------------------------------------------------------------
// Init
// ---------------------------------------------------------------------
(async function init() {
  await fetchEvents();
  renderCalendar();
})();
