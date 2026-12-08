/* ClaimMate — Chart.js 4 Analytics (Warm Forest Sage, Terracotta, Honey Ochre, Walnut) */

window.ClaimMateCharts = {
  palette: ["#245943", "#C45D35", "#C98223", "#6E543E", "#3D7A5E", "#B84032", "#8A8276"],

  _sanitizeValues(values) {
    return (values || []).map((v) => {
      const n = Number(v);
      return Number.isFinite(n) ? n : 0;
    });
  },

  _mountChart(canvasId, type, data, options) {
    const el = document.getElementById(canvasId);
    if (!el || typeof Chart === "undefined") return null;
    return new Chart(el, { type, data, options: { responsive: true, maintainAspectRatio: false, ...options } });
  },

  destroyChart(canvasEl) {
    const existing = canvasEl && typeof Chart !== "undefined" ? Chart.getChart(canvasEl) : null;
    if (existing) existing.destroy();
  },

  renderDoughnut(canvasId, labels, values, customColors = null) {
    const safeLabels = labels && labels.length ? labels : ["No Data"];
    const safeValues = values && values.length ? this._sanitizeValues(values) : [0];
    return this._mountChart(
      canvasId,
      "doughnut",
      {
        labels: safeLabels,
        datasets: [
          {
            data: safeValues,
            backgroundColor: customColors || this.palette.slice(0, safeLabels.length),
            borderColor: "#FFFFFF",
            borderWidth: 2,
          },
        ],
      },
      {
        cutout: "64%",
        plugins: {
          legend: {
            position: "bottom",
            labels: {
              usePointStyle: true,
              padding: 14,
              color: "#4F4A42",
              font: { family: "'Plus Jakarta Sans', sans-serif", size: 12 },
            },
          },
        },
      }
    );
  },

  renderBar(canvasId, labels, values, labelName = "Count", color = "#245943") {
    return this._mountChart(
      canvasId,
      "bar",
      {
        labels: labels && labels.length ? labels : ["None"],
        datasets: [
          {
            label: labelName,
            data: values && values.length ? this._sanitizeValues(values) : [0],
            backgroundColor: color,
            borderRadius: 8,
            maxBarThickness: 42,
          },
        ],
      },
      {
        plugins: { legend: { display: false } },
        scales: {
          x: { grid: { display: false }, ticks: { color: "#4F4A42" } },
          y: { beginAtZero: true, ticks: { stepSize: 1, color: "#787166" }, grid: { color: "#EFEAE0" } },
        },
      }
    );
  },
};
