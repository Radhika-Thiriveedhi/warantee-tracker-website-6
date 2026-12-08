/* ClaimMate — Claim submission warranty coverage indicator & provider status form */

document.addEventListener("DOMContentLoaded", () => {
  const productSelect = document.getElementById("registered_product_id");
  const coverageBanner = document.getElementById("cmClaimWarrantyIndicator");
  const metaNode = document.getElementById("cmProductWarrantyMeta");

  if (productSelect && coverageBanner && metaNode) {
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
      if (info.status === "Active") {
        coverageBanner.classList.add("cm-alert-success");
        coverageBanner.innerHTML = `<i class="bi bi-shield-check me-2"></i><strong>Active Coverage:</strong> ${info.provider} valid until <strong>${info.expiry}</strong> (${info.days} days remaining).`;
      } else if (info.status === "Expiring Soon") {
        coverageBanner.classList.add("cm-alert-warning");
        coverageBanner.innerHTML = `<i class="bi bi-clock-history me-2"></i><strong>Expiring Soon:</strong> ${info.provider} ends <strong>${info.expiry}</strong> (${info.days} days left) — submitting now secures coverage.`;
      } else {
        coverageBanner.classList.add("cm-alert-danger");
        coverageBanner.innerHTML = `<i class="bi bi-exclamation-triangle me-2"></i><strong>Warranty Expired (${info.expiry}):</strong> Service centers may quote out-of-warranty diagnostic or repair fees.`;
      }
    };

    productSelect.addEventListener("change", renderCoverage);
    renderCoverage();
  }
});
