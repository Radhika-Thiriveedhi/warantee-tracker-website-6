/* ClaimMate — Product registration catalog quick-fill & live warranty expiry preview */

document.addEventListener("DOMContentLoaded", () => {
  const catalogSelect = document.getElementById("catalog_product_id");
  const categorySelect = document.getElementById("category_id");
  const nameInput = document.getElementById("product_name");
  const brandInput = document.getElementById("brand");
  const modelInput = document.getElementById("model_number");
  const durationInput = document.getElementById("warranty_duration_months");
  const purchaseDateInput = document.getElementById("purchase_date");
  const previewBox = document.getElementById("cmRegExpiryPreview");

  async function refreshExpiryPreview() {
    if (!previewBox || !purchaseDateInput || !durationInput) return;
    const startDate = purchaseDateInput.value;
    const months = parseInt(durationInput.value || "12", 10);
    if (!startDate || isNaN(months) || months < 1) return;

    try {
      const res = await fetch(
        `/warranties/api/calculate?start_date=${encodeURIComponent(startDate)}&months=${months}`
      );
      if (!res.ok) return;
      const data = await res.json();
      previewBox.textContent = `Coverage ends ${data.expiry_human} (${data.days_remaining >= 0 ? data.days_remaining + " days from today" : "expired"})`;
    } catch (err) {
      // Ignore transient network errors
    }
  }

  if (catalogSelect) {
    catalogSelect.addEventListener("change", async () => {
      const val = parseInt(catalogSelect.value || "0", 10);
      if (!val) return;
      try {
        const res = await fetch(`/products/api/catalog/${val}`);
        if (!res.ok) return;
        const item = await res.json();
        if (categorySelect && item.category_id) categorySelect.value = item.category_id;
        if (nameInput && item.name) nameInput.value = item.name;
        if (brandInput && item.brand) brandInput.value = item.brand;
        if (modelInput && item.model_number) modelInput.value = item.model_number;
        if (durationInput && item.default_warranty_months) {
          durationInput.value = item.default_warranty_months;
        }
        refreshExpiryPreview();
      } catch (err) {
        // Ignore errors
      }
    });
  }

  if (purchaseDateInput) purchaseDateInput.addEventListener("change", refreshExpiryPreview);
  if (durationInput) durationInput.addEventListener("input", refreshExpiryPreview);
  refreshExpiryPreview();
});
