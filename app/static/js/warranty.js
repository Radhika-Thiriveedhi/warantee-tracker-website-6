/* ClaimMate — Warranty expiry calculator (landing preview & add/extend form) */

document.addEventListener("DOMContentLoaded", () => {
  async function bindExpiryCalculator(startEl, durEl, targetEl) {
    if (!startEl || !durEl || !targetEl || !window.ClaimMateCalculateExpiry) return;
    const render = async () => {
      const data = await window.ClaimMateCalculateExpiry(startEl.value, durEl.value);
      if (!data) return;
      const suffix =
        data.days_remaining >= 0
          ? `${data.days_remaining} days remaining`
          : `${Math.abs(data.days_remaining)} days past expiry`;
      targetEl.innerHTML = "";
      const strong = document.createElement("strong");
      strong.textContent = "Calculated Expiry: ";
      const val = document.createTextNode(`${data.expiry_human} `);
      const muted = document.createElement("span");
      muted.className = "text-muted";
      muted.textContent = `(${suffix})`;
      targetEl.append(strong, val, muted);
    };
    startEl.addEventListener("change", render);
    durEl.addEventListener("input", render);
    durEl.addEventListener("change", render);
    render();
  }

  bindExpiryCalculator(
    document.getElementById("start_date"),
    document.getElementById("duration_months"),
    document.getElementById("cmWarrantyCalcOutput")
  );
  bindExpiryCalculator(
    document.getElementById("cmQuickPurchaseDate"),
    document.getElementById("cmQuickDuration"),
    document.getElementById("cmQuickCalcResult")
  );
});
