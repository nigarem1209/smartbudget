// Analytics JS
requireAuth();

document.addEventListener('DOMContentLoaded', async () => {
  await Promise.all([loadUserInfo(), loadForecast(), loadTrendData()]);
  renderHealth();
  renderInsights();
});

async function loadUserInfo() {
  try {
    const u = await API.get('/auth/me/');
    document.getElementById('sidebarName').textContent = u.first_name || u.email.split('@')[0];
    document.getElementById('sidebarAvatar').textContent = (u.first_name || u.email)[0].toUpperCase();
    document.getElementById('sidebarPlan').textContent = u.is_premium ? '👑 Premium' : 'Free Plan';
  } catch(e) {}
}

async function loadForecast() {
  try {
    const data = await API.get('/analytics/forecast/');
    const container = document.getElementById('forecastContent');
    container.innerHTML = `
      <div class="row g-3 mt-2">
        <div class="col-6">
          <div style="font-size:.75rem;color:var(--text-muted)">Bugungacha xarajat</div>
          <div style="font-size:1.2rem;font-weight:700;color:var(--text-primary)">${formatMoney(data.expenses_so_far)}</div>
        </div>
        <div class="col-6">
          <div style="font-size:.75rem;color:var(--text-muted)">Kunlik o'rtacha</div>
          <div style="font-size:1.2rem;font-weight:700;color:var(--text-primary)">${formatMoney(data.daily_average)}</div>
        </div>
        <div class="col-12 mt-3">
          <div style="font-size:.75rem;color:var(--text-muted);margin-bottom:.5rem;">Oy oxirigacha kutilayotgan umumiy xarajat:</div>
          <div class="p-3" style="background:rgba(255,255,255,0.05);border-radius:12px;">
             <div style="font-size:1.5rem;font-weight:800;color:var(--accent-primary)">${formatMoneyFull(data.projected_monthly)}</div>
             <div style="font-size:.8rem;color:var(--accent-warning)" class="mt-1">
                ${data.projected_monthly > 5000000 ? '⚠️ Diqqat: Oylik byudjetingizdan oshib ketish xavfi mavjud!' : '✅ Xarajatlar me\'yorida.'}
             </div>
          </div>
        </div>
      </div>
    `;
  } catch(e) {
    document.getElementById('forecastContent').innerHTML = '<p class="text-muted">Ma\'lumot yetarli emas.</p>';
  }
}

function renderHealth() {
  const score = 78;
  const el = document.getElementById('healthScore');
  el.querySelector('div').textContent = score;
  
  document.getElementById('healthAdvice').innerHTML = `
     <ul class="ps-3 mt-3">
        <li>Tejamkorlik darajangiz yaxshi (38%)</li>
        <li>Kutilmagan xarajatlar uchun zahira shakllangan</li>
        <li>Maqsadlaringizga erishish ehtimoli 85%</li>
     </ul>
  `;
}

async function loadTrendData() {
  const ctx = document.getElementById('balanceTrendChart').getContext('2d');
  const labels = ['Yan', 'Feb', 'Mar', 'Apr', 'May', 'Iyn'];
  const data = [12000000, 14500000, 13800000, 16200000, 15900000, 18500000];

  new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Balans trendi',
        data,
        borderColor: '#06b6d4',
        backgroundColor: 'rgba(6,182,212,0.1)',
        fill: true,
        tension: 0.4,
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        y: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#606080', callback: (v) => formatMoney(v) } },
        x: { grid: { display: false }, ticks: { color: '#606080' } }
      }
    }
  });
}

function renderInsights() {
  const container = document.getElementById('aiInsightsGrid');
  const insights = [
    { title: 'Optimallashtirish', text: 'Transport xarajatlarini 15% ga kamaytirish orqali yiliga 1.2 mln so\'m tejashingiz mumkin.', icon: '💡', color: 'primary' },
    { title: 'Investitsiya', text: 'Bo\'sh qolayotgan 2 mln so\'mni depozitga qo\'yishni tavsiya qilamiz.', icon: '💰', color: 'success' },
    { title: 'Ogohlantirish', text: 'Obunalar uchun oylik xarajat o\'tgan oyga nisbatan 40% oshgan.', icon: '📢', color: 'warning' },
  ];
  
  container.innerHTML = insights.map(i => `
    <div class="col-md-4">
      <div class="card-glass p-4 h-100">
        <div style="font-size:1.5rem;margin-bottom:1rem">${i.icon}</div>
        <div style="font-weight:700;color:var(--text-primary);margin-bottom:.5rem">${i.title}</div>
        <div style="font-size:.85rem;color:var(--text-secondary);line-height:1.6">${i.text}</div>
      </div>
    </div>
  `).join('');
}

function toggleSidebar(){document.getElementById('sidebar').classList.toggle('mobile-open');document.getElementById('sidebarOverlay').classList.toggle('active');}
function closeSidebar(){document.getElementById('sidebar').classList.remove('mobile-open');document.getElementById('sidebarOverlay').classList.remove('active');}
