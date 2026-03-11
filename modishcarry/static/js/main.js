// modishcarry/static/js/main.js

function getCsrf() {
  return document.querySelector('[name=csrfmiddlewaretoken]')?.value ||
    document.cookie.split('; ').find(r => r.startsWith('csrftoken='))?.split('=')[1] || '';
}

// ── Add to cart ────────────────────────────────────────────────────────────
function addToCart(variantId, quantity = 1) {
  fetch('/cart/add/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': getCsrf(),
    },
    body: JSON.stringify({ variant_id: variantId, quantity }),
  })
    .then(r => r.json())
    .then(data => {
      if (data.success) {
        // Update badge
        document.querySelectorAll('.navbar__badge').forEach(b => {
          if (b.closest('a[href*="cart"]')) b.textContent = data.cart_count;
        });
        showToast(data.message || 'Added to bag', 'success');
      } else {
        showToast(data.error || 'Could not add item', 'error');
      }
    })
    .catch(() => showToast('Network error', 'error'));
}

// ── Toast notification ─────────────────────────────────────────────────────
function showToast(message, type = 'info') {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    container.style.cssText = 'position:fixed;bottom:24px;right:24px;z-index:9999;display:flex;flex-direction:column;gap:10px;max-width:340px';
    document.body.appendChild(container);
  }

  const toast = document.createElement('div');
  const colors = { success: '#2D6A4F', error: '#C1121F', info: '#8B5E3C', warning: '#E67E22' };
  toast.style.cssText = `
    background:white; border-left:3px solid ${colors[type]||colors.info};
    padding:14px 18px; font-size:13px; font-family:var(--sans);
    box-shadow:0 4px 20px rgba(0,0,0,0.12); animation:fadeUp 0.3s ease;
    display:flex;align-items:center;justify-content:space-between;gap:16px;
  `;
  toast.innerHTML = `<span>${message}</span><button onclick="this.parentNode.remove()" style="background:none;border:none;cursor:pointer;color:#999;font-size:16px">×</button>`;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 4000);
}

// ── Navbar scroll effect ───────────────────────────────────────────────────
const navbar = document.getElementById('navbar');
if (navbar) {
  window.addEventListener('scroll', () => {
    navbar.style.boxShadow = window.scrollY > 20 ? '0 2px 20px rgba(0,0,0,0.1)' : 'none';
  });
}

// ── Auto-dismiss alerts ────────────────────────────────────────────────────
document.querySelectorAll('.alert').forEach(el => {
  setTimeout(() => {
    el.style.transition = 'opacity 0.5s';
    el.style.opacity = '0';
    setTimeout(() => el.remove(), 500);
  }, 4000);
});
