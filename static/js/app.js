/**
 * Smart Parking Management System – Global JS
 */

// ---- Sidebar Toggle ----
document.addEventListener('DOMContentLoaded', () => {
  const toggleBtn = document.getElementById('sidebarToggle');
  const sidebar   = document.getElementById('sidebar');
  const main      = document.getElementById('main-content');

  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener('click', () => {
      if (window.innerWidth <= 768) {
        sidebar.classList.toggle('show');
      } else {
        const collapsed = sidebar.style.transform === 'translateX(-100%)';
        sidebar.style.transform = collapsed ? '' : 'translateX(-100%)';
        main.style.marginLeft   = collapsed ? '' : '0';
      }
    });
  }

  // Auto-dismiss alerts after 4 seconds
  document.querySelectorAll('.alert.alert-success, .alert.alert-info').forEach(el => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(el);
      if (bsAlert) bsAlert.close();
    }, 4000);
  });

  // Auto-uppercase registration number inputs
  document.querySelectorAll('input[name="registration_number"]').forEach(inp => {
    inp.addEventListener('input', () => { inp.value = inp.value.toUpperCase(); });
  });

  // Pre-fill exit search from query param
  const params = new URLSearchParams(window.location.search);
  const regParam = params.get('reg');
  const exitRegInput = document.getElementById('exitReg');
  if (regParam && exitRegInput) {
    exitRegInput.value = regParam.toUpperCase();
    if (typeof findSession === 'function') findSession();
  }
});
