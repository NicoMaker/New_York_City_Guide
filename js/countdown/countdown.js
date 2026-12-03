// ==========================================================================
// countdown.js — conto alla rovescia alla mezzanotte di Times Square
// ==========================================================================

// 1 gennaio 2027, 00:00 ora di New York (UTC-5)
const MIDNIGHT = Date.parse("2027-01-01T00:00:00-05:00");

export function renderCountdown() {
  const el = document.getElementById("countdownSection");
  const units = ["giorni", "ore", "minuti", "secondi"];
  el.innerHTML = `
    <h2>La Ball scende a Times Square tra</h2>
    <div class="cd-board" role="timer">
      ${units.map((u) => `<div class="cd-unit"><span class="cd-num">00</span><span class="cd-label">${u}</span></div>`).join("")}
    </div>
    <p>Mezzanotte del 1° gennaio 2027, ora di New York (06:00 in Italia)</p>`;

  const nums = el.querySelectorAll(".cd-num");
  let timer;
  function tick() {
    const s = Math.max(0, Math.floor((MIDNIGHT - Date.now()) / 1000));
    [s / 86400, (s % 86400) / 3600, (s % 3600) / 60, s % 60].forEach((v, i) => {
      nums[i].textContent = String(Math.floor(v)).padStart(2, "0");
    });
    if (s === 0) {
      el.querySelector("h2").textContent = "Happy New Year! La Ball è scesa";
      clearInterval(timer);
    }
  }
  timer = setInterval(tick, 1000);
  tick();
}
