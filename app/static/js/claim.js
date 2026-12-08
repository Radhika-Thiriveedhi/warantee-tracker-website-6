/* ClaimMate — Claim submission warranty coverage indicator (DOM-safe rendering) */

document.addEventListener("DOMContentLoaded", () => {
  const productSelect = document.getElementById("registered_product_id");
  const coverageBanner = document.getElementById("cmClaimWarrantyIndicator");
  const metaNode = document.getElementById("cmProductWarrantyMeta");
  if (!productSelect || !coverageBanner || !metaNode) return;

  let meta = {};
  try {
    meta = JSON.parse(metaNode.textContent || "{}");
  } catch (e) {
    meta = {};
  }

  const renderCoverage = () => {
    const info = meta[productSelect.value];
    if (!info) {
      coverageBanner.classList.add("d-none");
      return;
    }
    coverageBanner.classList.remove("d-none", "cm-alert-success", "cm-alert-warning", "cm-alert-danger");
    coverageBanner.innerHTML = "";
    const icon = document.createElement("i");
    const label = document.createElement("strong");
    const text = document.createElement("span");

    if (info.status === "Active") {
      coverageBanner.classList.add("cm-alert-success");
      icon.className = "bi bi-shield-check me-2";
      label.textContent = "Active Coverage: ";
      text.textContent = `${info.provider} valid until ${info.expiry} (${info.days} days remaining).`;
    } else if (info.status === "Expiring Soon") {
      coverageBanner.classList.add("cm-alert-warning");
      icon.className = "bi bi-clock-history me-2";
      label.textContent = "Expiring Soon: ";
      text.textContent = `${info.provider} ends ${info.expiry} (${info.days} days left) — submitting now secures coverage.`;
    } else {
      coverageBanner.classList.add("cm-alert-danger");
      icon.className = "bi bi-exclamation-triangle me-2";
      label.textContent = `Warranty Expired (${info.expiry}): `;
      text.textContent = "Service centers may quote out-of-warranty diagnostic or repair fees.";
    }
    coverageBanner.append(icon, label, text);
  };

  productSelect.addEventListener("change", renderCoverage);
  renderCoverage();
});
