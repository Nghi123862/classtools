/* ============================================
   ClassTools - Chart.js Helper Functions
   ============================================ */

// Color palette matching the design theme
const ChartColors = {
  primary: '#667eea',
  secondary: '#764ba2',
  success: '#10b981',
  warning: '#f59e0b',
  danger: '#ef4444',
  info: '#06b6d4',
  orange: '#f97316',
  pink: '#ec4899',
  indigo: '#6366f1',
  teal: '#14b8a6',

  // Palette array for multiple datasets
  palette: [
    '#667eea', '#764ba2', '#10b981', '#f59e0b',
    '#ef4444', '#06b6d4', '#f97316', '#ec4899',
    '#6366f1', '#14b8a6', '#8b5cf6', '#f43f5e'
  ],

  // Transparent versions for fills
  paletteBg: [
    'rgba(102,126,234,0.15)', 'rgba(118,75,162,0.15)',
    'rgba(16,185,129,0.15)', 'rgba(245,158,11,0.15)',
    'rgba(239,68,68,0.15)', 'rgba(6,182,212,0.15)',
    'rgba(249,115,22,0.15)', 'rgba(236,72,153,0.15)',
    'rgba(99,102,241,0.15)', 'rgba(20,184,166,0.15)',
    'rgba(139,92,246,0.15)', 'rgba(244,63,94,0.15)'
  ],

  // Risk
  riskLow: '#10b981',
  riskMedium: '#f59e0b',
  riskHigh: '#f97316',
  riskCritical: '#ef4444',

  // Grid and text
  gridColor: 'rgba(0,0,0,0.05)',
  textColor: '#64748b'
};

// Default Chart.js global settings
Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.font.size = 13;
Chart.defaults.color = ChartColors.textColor;
Chart.defaults.plugins.legend.labels.usePointStyle = true;
Chart.defaults.plugins.legend.labels.padding = 16;
Chart.defaults.plugins.tooltip.backgroundColor = '#1e293b';
Chart.defaults.plugins.tooltip.cornerRadius = 8;
Chart.defaults.plugins.tooltip.padding = 10;
Chart.defaults.plugins.tooltip.titleFont = { weight: '600' };

/**
 * Create a vertical bar chart.
 * @param {string} canvasId - Canvas element ID
 * @param {string[]} labels - Category labels
 * @param {number[]} data - Data values
 * @param {string} title - Chart title
 * @param {object} [options] - Extra Chart.js options
 * @returns {Chart}
 */
function createBarChart(canvasId, labels, data, title, options = {}) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;

  return new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: title || 'Dữ liệu',
        data: data,
        backgroundColor: ChartColors.palette.slice(0, data.length),
        borderColor: ChartColors.palette.slice(0, data.length),
        borderWidth: 0,
        borderRadius: 6,
        borderSkipped: false,
        maxBarThickness: 50
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        title: {
          display: !!title,
          text: title,
          font: { size: 15, weight: '700' },
          padding: { bottom: 16 }
        }
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: { font: { size: 12 } }
        },
        y: {
          beginAtZero: true,
          grid: { color: ChartColors.gridColor },
          ticks: { font: { size: 12 } }
        }
      },
      ...options
    }
  });
}

/**
 * Create a donut (doughnut) chart.
 * @param {string} canvasId - Canvas element ID
 * @param {string[]} labels - Segment labels
 * @param {number[]} data - Data values
 * @param {string[]} [colors] - Custom colors array
 * @returns {Chart}
 */
function createDonutChart(canvasId, labels, data, colors) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;

  const chartColors = colors || ChartColors.palette.slice(0, data.length);

  return new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: labels,
      datasets: [{
        data: data,
        backgroundColor: chartColors,
        borderWidth: 3,
        borderColor: '#ffffff',
        hoverBorderWidth: 0,
        hoverOffset: 8
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '68%',
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            padding: 16,
            font: { size: 12 }
          }
        }
      }
    }
  });
}

/**
 * Create a line chart (supports multiple datasets).
 * @param {string} canvasId - Canvas element ID
 * @param {string[]} labels - X-axis labels
 * @param {Array<{label: string, data: number[]}>} datasets - Array of dataset objects
 * @param {string} title - Chart title
 * @param {object} [options] - Extra Chart.js options
 * @returns {Chart}
 */
function createLineChart(canvasId, labels, datasets, title, options = {}) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;

  const chartDatasets = datasets.map((ds, i) => ({
    label: ds.label,
    data: ds.data,
    borderColor: ChartColors.palette[i % ChartColors.palette.length],
    backgroundColor: ChartColors.paletteBg[i % ChartColors.paletteBg.length],
    borderWidth: 2.5,
    fill: true,
    tension: 0.4,
    pointRadius: 4,
    pointHoverRadius: 6,
    pointBackgroundColor: '#fff',
    pointBorderWidth: 2,
    pointBorderColor: ChartColors.palette[i % ChartColors.palette.length],
    ...ds
  }));

  return new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: chartDatasets
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: datasets.length > 1,
          position: 'top'
        },
        title: {
          display: !!title,
          text: title,
          font: { size: 15, weight: '700' },
          padding: { bottom: 16 }
        }
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: { font: { size: 12 } }
        },
        y: {
          beginAtZero: true,
          grid: { color: ChartColors.gridColor },
          ticks: { font: { size: 12 } }
        }
      },
      interaction: {
        intersect: false,
        mode: 'index'
      },
      ...options
    }
  });
}

/**
 * Create a radar chart.
 * @param {string} canvasId - Canvas element ID
 * @param {string[]} labels - Axis labels
 * @param {number[]} data - Data values
 * @param {string} [label] - Dataset label
 * @returns {Chart}
 */
function createRadarChart(canvasId, labels, data, label) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;

  return new Chart(ctx, {
    type: 'radar',
    data: {
      labels: labels,
      datasets: [{
        label: label || 'Điểm số',
        data: data,
        borderColor: ChartColors.primary,
        backgroundColor: 'rgba(102, 126, 234, 0.15)',
        borderWidth: 2.5,
        pointRadius: 4,
        pointHoverRadius: 6,
        pointBackgroundColor: '#fff',
        pointBorderWidth: 2,
        pointBorderColor: ChartColors.primary
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        r: {
          beginAtZero: true,
          max: 10,
          ticks: {
            stepSize: 2,
            font: { size: 11 },
            backdropColor: 'transparent'
          },
          pointLabels: {
            font: { size: 12, weight: '500' }
          },
          grid: {
            color: ChartColors.gridColor
          },
          angleLines: {
            color: ChartColors.gridColor
          }
        }
      },
      plugins: {
        legend: { display: false }
      }
    }
  });
}

/**
 * Create a horizontal bar chart (for feature importance, etc.).
 * @param {string} canvasId - Canvas element ID
 * @param {string[]} labels - Category labels
 * @param {number[]} data - Data values
 * @param {string} title - Chart title
 * @returns {Chart}
 */
function createHorizontalBarChart(canvasId, labels, data, title) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;

  // Create gradient-like colors from high to low importance
  const colors = data.map((val, i) => {
    const ratio = i / Math.max(data.length - 1, 1);
    const r = Math.round(102 + (118 - 102) * ratio);
    const g = Math.round(126 + (75 - 126) * ratio);
    const b = Math.round(234 + (162 - 234) * ratio);
    return `rgb(${r}, ${g}, ${b})`;
  });

  return new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: title || 'Giá trị',
        data: data,
        backgroundColor: colors,
        borderWidth: 0,
        borderRadius: 4,
        borderSkipped: false
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        title: {
          display: !!title,
          text: title,
          font: { size: 15, weight: '700' },
          padding: { bottom: 16 }
        }
      },
      scales: {
        x: {
          beginAtZero: true,
          grid: { color: ChartColors.gridColor },
          ticks: { font: { size: 12 } }
        },
        y: {
          grid: { display: false },
          ticks: { font: { size: 12 } }
        }
      }
    }
  });
}

/**
 * Destroy a chart instance safely.
 * @param {Chart} chartInstance
 */
function destroyChart(chartInstance) {
  if (chartInstance && typeof chartInstance.destroy === 'function') {
    chartInstance.destroy();
  }
}
