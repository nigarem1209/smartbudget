// Expenses JS
requireAuth();

document.addEventListener('DOMContentLoaded', async () => {
  await Promise.all([loadUserInfo(), loadCategoryData()]);
});

async function loadUserInfo() {
  try {
    const u = await API.get('/auth/me/');
    document.getElementById('sidebarName').textContent = u.first_name || u.email.split('@')[0];
    document.getElementById('sidebarAvatar').textContent = (u.first_name || u.email)[0].toUpperCase();
    document.getElementById('sidebarPlan').textContent = u.is_premium ? '👑 Premium' : 'Free Plan';
  } catch(e) {}
}

async function loadCategoryData() {
  try {
    const data = await API.get('/analytics/categories/');
    renderChart(data);
    renderStats(data);
    renderGrid(data);
  } catch(e) {
    // Demo data if API fails
    const demo = [
      { category__name: 'Oziq-ovqat', total: 1850000, category__icon: '🍕', category__color: '#6366f1', count: 12 },
      { category__name: 'Transport', total: 980000, category__icon: '🚗', category__color: '#8b5cf6', count: 24 },
      { category__name: 'Ko\'ngil ochar', total: 650000, category__icon: '🎮', category__color: '#06b6d4', count: 5 },
      { category__name: 'Salomatlik', total: 420000, category__icon: '💊', category__color: '#10b981', count: 3 },
    ];
    renderChart(demo);
    renderStats(demo);
    renderGrid(demo);
  }
}

function renderChart(data) {
  const ctx = document.getElementById('expensesChart').getContext('2d');
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: data.map(d => d.category__name),
      datasets: [{
        label: 'Summa',
        data: data.map(d => d.total),
        backgroundColor: data.map(d => d.category__color || '#6366f1'),
        borderRadius: 10,
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        y: { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#606080' } },
        x: { grid: { display: false }, ticks: { color: '#606080' } }
      }
    }
  });
}

function renderStats(data) {
  const container = document.getElementById('categoryStats');
  const total = data.reduce((a, b) => a + b.total, 0);
  
  container.innerHTML = `
    <div class="mb-4">
      <div style="font-size:.85rem;color:var(--text-muted)">Jami xarajat</div>
      <div style="font-size:1.8rem;font-weight:800;color:var(--text-primary)">${formatMoneyFull(total)}</div>
    </div>
    ${data.map(d => {
      const pct = ((d.total / total) * 100).toFixed(1);
      return `
        <div class="mb-3">
          <div class="d-flex justify-content-between mb-1" style="font-size:.8rem">
            <span style="color:var(--text-secondary)">${d.category__name}</span>
            <span style="color:var(--text-primary);font-weight:600">${pct}%</span>
          </div>
          <div class="progress" style="height:6px;background:rgba(255,255,255,0.05);border-radius:10px;">
            <div class="progress-bar" style="width:${pct}%;background:${d.category__color || 'var(--accent-primary)'};border-radius:10px;"></div>
          </div>
        </div>
      `;
    }).join('')}
  `;
}

function renderGrid(data) {
  const container = document.getElementById('categoriesGrid');
  container.innerHTML = data.map(d => `
    <div class="col-md-4 col-lg-3">
      <div class="category-card p-4 text-center">
        <div style="font-size:2.5rem;margin-bottom:1rem">${d.category__icon || '📦'}</div>
        <div style="font-weight:700;color:var(--text-primary);margin-bottom:.25rem">${d.category__name}</div>
        <div style="font-size:.8rem;color:var(--text-muted);margin-bottom:1rem">${d.count} ta tranzaksiya</div>
        <div style="font-size:1.1rem;font-weight:800;color:var(--accent-primary)">${formatMoney(d.total)}</div>
      </div>
    </div>
  `).join('');
}

function toggleSidebar(){document.getElementById('sidebar').classList.toggle('mobile-open');document.getElementById('sidebarOverlay').classList.toggle('active');}
function closeSidebar(){document.getElementById('sidebar').classList.remove('mobile-open');document.getElementById('sidebarOverlay').classList.remove('active');}
