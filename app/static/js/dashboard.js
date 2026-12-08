/* ClaimMate — Dashboard enhancements and role quick actions */

document.addEventListener("DOMContentLoaded", () => {
  // Interactive quick search filtering on dashboard tables if present
  const quickSearch = document.getElementById("cmDashboardFilter");
  if (quickSearch) {
    quickSearch.addEventListener("input", () => {
      const term = quickSearch.value.trim().toLowerCase();
      document.querySelectorAll("[data-filter-row]").forEach((row) => {
        const text = (row.textContent || "").toLowerCase();
        row.classList.toggle("d-none", term.length > 0 && !text.includes(term));
      });
    });
  }
});

  const filterCountBadge = document.getElementById("cmDashboardVisibleCount");
  if (quickSearch && filterCountBadge) {
    const refreshCount = () => {
      const visible = document.querySelectorAll("[data-filter-row]:not(.d-none)").length;
      filterCountBadge.textContent = String(visible);
    };
    quickSearch.addEventListener("input", refreshCount);
    refreshCount();
  }
