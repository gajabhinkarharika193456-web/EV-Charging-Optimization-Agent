/**
 * VoltAssist – EV Charging Optimization Agent
 * Main Application JavaScript
 */

// ── Sidebar Toggle ───────────────────────────────────────────
(function () {
  const toggle  = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('sidebar');
  const overlay = document.createElement('div');

  overlay.style.cssText = `
    position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:999;
    display:none;backdrop-filter:blur(2px);transition:opacity .3s;
  `;
  document.body.appendChild(overlay);

  function openSidebar()  { sidebar?.classList.add('open');    overlay.style.display = 'block'; }
  function closeSidebar() { sidebar?.classList.remove('open'); overlay.style.display = 'none';  }

  toggle?.addEventListener('click', () =>
    sidebar?.classList.contains('open') ? closeSidebar() : openSidebar()
  );
  overlay.addEventListener('click', closeSidebar);
})();

// ── Tooltip Initialization ───────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const tooltips = document.querySelectorAll('[data-bs-toggle="tooltip"]');
  tooltips.forEach(el => new bootstrap.Tooltip(el));
});

// ── Active Nav Highlight ─────────────────────────────────────
(function () {
  const path  = window.location.pathname;
  const items = document.querySelectorAll('.nav-item');
  items.forEach(item => {
    const href = item.getAttribute('href');
    if (href && href !== '/' && path.startsWith(href)) {
      item.classList.add('active');
    }
  });
})();

// ── Auto-dismiss Alerts ──────────────────────────────────────
setTimeout(() => {
  document.querySelectorAll('.alert').forEach(alert => {
    const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
    bsAlert?.close();
  });
}, 5000);

// ── Format AI Response Text ───────────────────────────────────
function formatAIResponse(text) {
  if (!text) return '';
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/`(.*?)`/g, '<code>$1</code>')
    .replace(/^### (.+)$/gm, '<h6 class="fw-700 mt-2 mb-1">$1</h6>')
    .replace(/^## (.+)$/gm,  '<h5 class="fw-700 mt-3 mb-1">$1</h5>')
    .replace(/^- (.+)$/gm,   '<li>$1</li>')
    .replace(/(<li>.*<\/li>)/s, '<ul class="mt-1 mb-1">$1</ul>')
    .replace(/\n{2,}/g, '</p><p>')
    .replace(/\n/g, '<br>');
}

// ── Utility: Show Toast Notification ─────────────────────────
function showToast(message, type = 'success') {
  const container = document.getElementById('toastContainer') || (() => {
    const el = document.createElement('div');
    el.id = 'toastContainer';
    el.style.cssText = 'position:fixed;bottom:24px;right:24px;z-index:9999;';
    document.body.appendChild(el);
    return el;
  })();

  const toast = document.createElement('div');
  toast.className = `toast align-items-center text-bg-${type} border-0 show`;
  toast.setAttribute('role', 'alert');
  toast.innerHTML = `
    <div class="d-flex">
      <div class="toast-body fw-500">${message}</div>
      <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
    </div>`;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 4000);
}

// ── Utility: Debounce ────────────────────────────────────────
function debounce(fn, delay = 300) {
  let t;
  return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), delay); };
}

// ── Battery SoC Color ────────────────────────────────────────
function socColor(pct) {
  if (pct >= 60) return '#22c55e';
  if (pct >= 30) return '#f59e0b';
  return '#ef4444';
}

// ── Copy to Clipboard ────────────────────────────────────────
function copyText(text) {
  navigator.clipboard.writeText(text).then(() => showToast('Copied!'));
}
