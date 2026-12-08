/* ClaimMate — Global UI behavior: sidebar drawer, flash dismissal, copy serial, notification badge */

document.addEventListener("DOMContentLoaded", () => {
  // Mobile sidebar drawer
  const sidebar = document.getElementById("cmSidebar");
  const backdrop = document.getElementById("cmSidebarBackdrop");
  const toggleBtn = document.getElementById("cmSidebarToggle");

  if (toggleBtn && sidebar && backdrop) {
    const toggleDrawer = (open) => {
      sidebar.classList.toggle("open", open);
      backdrop.classList.toggle("show", open);
    };
    toggleBtn.addEventListener("click", () => toggleDrawer(!sidebar.classList.contains("open")));
    backdrop.addEventListener("click", () => toggleDrawer(false));
  }

  // Auto-fade non-error alerts after 5.5s
  document.querySelectorAll(".cm-alert[data-autohide='true']").forEach((el) => {
    setTimeout(() => {
      el.style.transition = "opacity 0.4s ease";
      el.style.opacity = "0";
      setTimeout(() => el.remove(), 420);
    }, 5500);
  });

  // Copy serial number buttons
  document.querySelectorAll("[data-copy-text]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const value = btn.getAttribute("data-copy-text") || "";
      if (!value) return;
      try {
        await navigator.clipboard.writeText(value);
        const orig = btn.innerHTML;
        btn.innerHTML = '<i class="bi bi-check2"></i> Copied';
        setTimeout(() => {
          btn.innerHTML = orig;
        }, 1500);
      } catch (e) {
        // Ignore clipboard errors in restricted browsers
      }
    });
  });

  // Refresh notification badge count subtly when logged in
  const badgeEl = document.getElementById("cmNotifBadge");
  if (badgeEl) {
    fetch("/notifications/unread-count")
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data && typeof data.unread === "number") {
          badgeEl.textContent = data.unread;
          badgeEl.classList.toggle("d-none", data.unread === 0);
        }
      })
      .catch(() => {});
  }
});

/** Shared warranty expiration preview helper calling /warranties/api/calculate cleanly. */
window.ClaimMateCalculateExpiry = async function (startDate, months) {
  const m = parseInt(months || "12", 10);
  if (!startDate || isNaN(m) || m < 1) return null;
  try {
    const res = await fetch(
      `/warranties/api/calculate?start_date=${encodeURIComponent(startDate)}&months=${m}`
    );
    return res.ok ? await res.json() : null;
  } catch (err) {
    return null;
  }
};

/** Bind global Escape key to close mobile navigation drawer cleanly. */
document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  const sidebar = document.getElementById("cmSidebar");
  const backdrop = document.getElementById("cmSidebarBackdrop");
  if (sidebar && sidebar.classList.contains("open")) {
    sidebar.classList.remove("open");
    if (backdrop) backdrop.classList.remove("show");
  }
});
