/* ============================================
   ClassTools - Main JavaScript
   ============================================ */

document.addEventListener('DOMContentLoaded', function () {

  // ---- Sidebar Toggle ----
  initSidebar();

  // ---- Flash Messages Auto-dismiss ----
  initFlashMessages();

  // ---- Confirm Delete Dialogs ----
  initConfirmDelete();

  // ---- Form Validation ----
  initFormValidation();

  // ---- Auto-calculate Grade Averages ----
  initGradeCalculation();

  // ---- Tooltips ----
  initTooltips();
});

/* ---------- Sidebar ---------- */
function initSidebar() {
  const toggleBtn = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebarOverlay');

  if (!toggleBtn || !sidebar) return;

  toggleBtn.addEventListener('click', function () {
    sidebar.classList.toggle('show');
    if (overlay) overlay.classList.toggle('show');
  });

  if (overlay) {
    overlay.addEventListener('click', function () {
      sidebar.classList.remove('show');
      overlay.classList.remove('show');
    });
  }

  // Close sidebar on window resize to desktop
  window.addEventListener('resize', function () {
    if (window.innerWidth >= 992) {
      sidebar.classList.remove('show');
      if (overlay) overlay.classList.remove('show');
    }
  });
}

/* ---------- Flash Messages ---------- */
function initFlashMessages() {
  const alerts = document.querySelectorAll('.flash-container .alert');
  alerts.forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 5000);
  });
}

/* ---------- Confirm Delete ---------- */
function initConfirmDelete() {
  document.addEventListener('click', function (e) {
    const btn = e.target.closest('[data-confirm]');
    if (!btn) return;

    e.preventDefault();
    const message = btn.getAttribute('data-confirm') || 'Bạn có chắc chắn muốn xóa?';

    if (confirm(message)) {
      const form = btn.closest('form');
      if (form) {
        form.submit();
      } else {
        const href = btn.getAttribute('href');
        if (href) window.location.href = href;
      }
    }
  });
}

/* ---------- Form Validation ---------- */
function initFormValidation() {
  const forms = document.querySelectorAll('.needs-validation');
  forms.forEach(function (form) {
    form.addEventListener('submit', function (event) {
      if (!form.checkValidity()) {
        event.preventDefault();
        event.stopPropagation();
      }
      form.classList.add('was-validated');
    });
  });
}

/* ---------- Grade Calculation ---------- */
function initGradeCalculation() {
  const scoreInputs = document.querySelectorAll('.score-input');
  if (scoreInputs.length === 0) return;

  scoreInputs.forEach(function (input) {
    input.addEventListener('input', function () {
      calculateAverage(this.closest('tr') || this.closest('.grade-row'));
    });
  });
}

function calculateAverage(row) {
  if (!row) return;

  const inputs = row.querySelectorAll('.score-input');
  let total = 0;
  let count = 0;

  inputs.forEach(function (input) {
    const val = parseFloat(input.value);
    if (!isNaN(val) && val >= 0 && val <= 10) {
      total += val;
      count++;
    }
  });

  const avgEl = row.querySelector('.score-average');
  if (avgEl && count > 0) {
    avgEl.textContent = (total / count).toFixed(2);
  } else if (avgEl) {
    avgEl.textContent = '-';
  }
}

/* ---------- Tooltips ---------- */
function initTooltips() {
  const tooltipTriggers = document.querySelectorAll('[data-bs-toggle="tooltip"]');
  tooltipTriggers.forEach(function (el) {
    new bootstrap.Tooltip(el);
  });
}

/* ---------- Loading Spinner ---------- */
function showLoading() {
  let overlay = document.getElementById('loadingOverlay');
  if (!overlay) {
    overlay = document.createElement('div');
    overlay.id = 'loadingOverlay';
    overlay.className = 'loading-overlay';
    overlay.innerHTML = '<div class="spinner-gradient"></div>';
    document.body.appendChild(overlay);
  }
  overlay.style.display = 'flex';
}

function hideLoading() {
  const overlay = document.getElementById('loadingOverlay');
  if (overlay) {
    overlay.style.display = 'none';
  }
}

/* ---------- AJAX Grade Editing ---------- */
function saveGradeInline(studentId, subjectId, field, value, csrfToken) {
  showLoading();

  fetch('/grades/update-inline', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': csrfToken
    },
    body: JSON.stringify({
      student_id: studentId,
      subject_id: subjectId,
      field: field,
      value: parseFloat(value)
    })
  })
  .then(function (response) { return response.json(); })
  .then(function (data) {
    hideLoading();
    if (data.success) {
      showToast('Đã lưu điểm thành công!', 'success');
    } else {
      showToast(data.message || 'Có lỗi xảy ra!', 'danger');
    }
  })
  .catch(function (error) {
    hideLoading();
    showToast('Không thể kết nối server!', 'danger');
    console.error('Grade save error:', error);
  });
}

/* ---------- Toast Notification ---------- */
function showToast(message, type) {
  type = type || 'info';
  const container = document.querySelector('.flash-container') || createFlashContainer();

  const alertDiv = document.createElement('div');
  alertDiv.className = 'alert alert-' + type + ' alert-dismissible fade show';
  alertDiv.setAttribute('role', 'alert');
  alertDiv.innerHTML = message +
    '<button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>';

  container.appendChild(alertDiv);

  setTimeout(function () {
    const bsAlert = bootstrap.Alert.getOrCreateInstance(alertDiv);
    if (bsAlert) bsAlert.close();
  }, 5000);
}

function createFlashContainer() {
  const container = document.createElement('div');
  container.className = 'flash-container';
  document.body.appendChild(container);
  return container;
}

/* ---------- Search/Filter Table ---------- */
function filterTable(inputId, tableId) {
  const input = document.getElementById(inputId);
  const table = document.getElementById(tableId);
  if (!input || !table) return;

  const filter = input.value.toLowerCase();
  const rows = table.querySelectorAll('tbody tr');

  rows.forEach(function (row) {
    const text = row.textContent.toLowerCase();
    row.style.display = text.includes(filter) ? '' : 'none';
  });
}

/* ---------- Run Prediction with Loading ---------- */
function runPrediction(formId) {
  const form = document.getElementById(formId);
  if (!form) return;

  showLoading();
  form.submit();
}
