/* ClaimMate — Warranty expiry calculator (both landing preview & add/extend form) */

document.addEventListener("DOMContentLoaded", () => {
  // Warranty Add / Extend form preview
  const startInput = document.getElementById("start_date");
  const monthsInput = document.getElementById("duration_months");
  const outEl = document.getElementById("cmWarrantyCalcOutput");

  async function updateCalc(startEl, durEl, targetEl) {
    if (!startEl || !durEl || !targetEl) return;
    const s = startEl.value;
    const m = parseInt(durEl.value || "12", 10);
    if (!s || isNaN(m) || m < 1) return;
    try {
      const res = await fetch(
        `/warranties/api/calculate?start_date=${encodeURIComponent(s)}&months=${m}`
      );
      if (!res.ok) return;
      const data = await res.json();
      targetEl.innerHTML = `<strong>Calculated Expiry:</strong> ${data.expiry_human} <span class="text-muted">(${data.days_remaining >= 0 ? data.days_remaining + " days remaining" : Math.abs(data.days_remaining) + " days past expiry"})</span>`;
    } catch (e) {}
  }

  if (startInput && monthsInput && outEl) {
    startInput.addEventListener("change", () => updateCalc(startInput, monthsInput, outEl));
    monthsInput.addEventListener("input", () => updateCalc(startInput, monthsInput, outEl));
    updateCalc(startInput, monthsInput, outEl);
  }

  // Landing page interactive quick calculator
  const heroStart = document.getElementById("cmQuickPurchaseDate");
  const heroDur = document.getElementById("cmQuickDuration");
  const heroResult = document.getElementById("cmQuickCalcResult");
  if (heroStart && heroDur && heroResult) {
    heroStart.addEventListener("change", () => updateCalc(heroStart, heroDur, heroResult));
    heroDur.addEventListener("change", () => updateCalc(heroStart, heroDur, heroResult));
    updateCalc(heroStart, heroDur, heroResult);
  }
});
