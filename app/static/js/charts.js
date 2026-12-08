/* ClaimMate — Chart.js 4 Analytics (Warm Forest Sage, Terracotta, Honey Ochre, Walnut) */

window.ClaimMateCharts = {
  palette: [
    "#245943", // Forest Sage
    "#C45D35", // Terracotta
    "#C98223", // Honey Ochre
    "#6E543E", // Walnut
    "#3D7A5E", // Soft Sage
    "#B84032", // Brick Red
    "#8A8276", // Warm Taupe
  ],

  renderDoughnut(canvasId, labels, values, customColors = null) {
    const el = document.getElementById(canvasId);
    if (!el || typeof Chart === "undefined") return;
    new Chart(el, {
      type: "doughnut",
      data: {
        labels,
        datasets: [
          {
            data: values,
            backgroundColor: customColors || this.palette.slice(0, labels.length),
            borderColor: "#FFFFFF",
            borderWidth: 2,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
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
      },
    });
  },

  renderBar(canvasId, labels, values, labelName = "Count", color = "#245943") {
    const el = document.getElementById(canvasId);
    if (!el || typeof Chart === "undefined") return;
    new Chart(el, {
      type: "bar",
      data: {
        labels,
        datasets: [
          {
            label: labelName,
            data: values,
            backgroundColor: color,
            borderRadius: 8,
            maxBarThickness: 42,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
        },
        scales: {
          x: {
            grid: { display: false },
            ticks: { color: "#4F4A42" },
          },
          y: {
            beginAtZero: true,
            ticks: { stepSize: 1, color: "#787166" },
            grid: { color: "#EFEAE0" },
          },
        },
      },
    });
  },
};
