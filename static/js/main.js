/* ============================================================
   HMS — main.js   (Client-side interactivity)
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {

  // ── Sidebar toggle (mobile) ──────────────────────────────
  const sidebar  = document.getElementById('sidebar');
  const overlay  = document.getElementById('sidebarOverlay');
  const toggle   = document.getElementById('sidebarToggle');

  function openSidebar() {
    sidebar?.classList.add('open');
    overlay?.classList.add('show');
  }

  function closeSidebar() {
    sidebar?.classList.remove('open');
    overlay?.classList.remove('show');
  }

  toggle?.addEventListener('click', openSidebar);
  overlay?.addEventListener('click', closeSidebar);

  // ── Auto-dismiss flash alerts ────────────────────────────
  document.querySelectorAll('.flash-alert').forEach(el => {
    setTimeout(() => {
      el.style.transition = 'opacity .4s, transform .4s';
      el.style.opacity    = '0';
      el.style.transform  = 'translateX(30px)';
      setTimeout(() => el.remove(), 400);
    }, 4000);
  });

  // ── Live table search ────────────────────────────────────
  const searchInput = document.getElementById('tableSearch');
  if (searchInput) {
    searchInput.addEventListener('input', () => {
      const q = searchInput.value.toLowerCase();
      document.querySelectorAll('.hms-table tbody tr').forEach(row => {
        row.style.display = row.textContent.toLowerCase().includes(q) ? '' : 'none';
      });
    });
  }

  // ── Set today's date on date inputs ─────────────────────
  const todayInputs = document.querySelectorAll('[data-today]');
  const today = new Date().toISOString().split('T')[0];
  todayInputs.forEach(el => { if (!el.value) el.value = today; });

  // ── Room rate preview on admission form ──────────────────
  const roomSelect   = document.getElementById('room_number');
  const rateDisplay  = document.getElementById('rateDisplay');
  const rateValue    = document.getElementById('rateValue');

  if (roomSelect && rateDisplay) {
    roomSelect.addEventListener('change', () => {
      const opt  = roomSelect.options[roomSelect.selectedIndex];
      const rate = opt.dataset.rate;
      const type = opt.dataset.type;
      if (rate) {
        rateValue.textContent = `₹${parseFloat(rate).toLocaleString('en-IN')} / day  ·  ${type}`;
        rateDisplay.style.display = 'block';
      } else {
        rateDisplay.style.display = 'none';
      }
    });
  }

  // ── Confirm discharge modal ──────────────────────────────
  document.querySelectorAll('.btn-discharge').forEach(btn => {
    btn.addEventListener('click', e => {
      const name = btn.dataset.patient || 'this patient';
      if (!confirm(`Are you sure you want to discharge ${name}?\nThis will generate the billing invoice.`)) {
        e.preventDefault();
      }
    });
  });

  // ── Update topbar date ───────────────────────────────────
  const dateEl = document.getElementById('topbarDate');
  if (dateEl) {
    const now = new Date();
    dateEl.textContent = now.toLocaleDateString('en-IN', {
      weekday: 'short', year: 'numeric', month: 'short', day: 'numeric'
    });
  }

  // ── Print invoice ────────────────────────────────────────
  const printBtn = document.getElementById('printInvoice');
  printBtn?.addEventListener('click', () => window.print());

  // ── Animate stats on dashboard ───────────────────────────
  document.querySelectorAll('.stat-value[data-target]').forEach(el => {
    const target = parseInt(el.dataset.target, 10);
    let current  = 0;
    const step   = Math.ceil(target / 30);
    const timer  = setInterval(() => {
      current = Math.min(current + step, target);
      el.textContent = current.toLocaleString('en-IN');
      if (current >= target) clearInterval(timer);
    }, 30);
  });

});
