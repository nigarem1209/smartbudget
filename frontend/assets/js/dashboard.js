// Dashboard JS
requireAuth();

let trendChart = null, pieChart = null;
let currentType = 'expense';

// Init
document.addEventListener('DOMContentLoaded', async () => {
  setDateDisplay();
  updateThemeIcon();
  await Promise.all([loadUser(), loadDashboardStats(), loadTrend(6), loadCategoryPie(), loadRecentTxns(), loadGoalsPreview(), loadAIInsight()]);
  setTodayDate();
});

function setDateDisplay() {
  const now = new Date();
  const opts = { weekday:'long', year:'numeric', month:'long', day:'numeric' };
  document.getElementById('topbarDate').textContent = now.toLocaleDateString('uz-UZ', opts);
}

function setTodayDate() {
  const today = new Date().toISOString().split('T')[0];
  const el = document.getElementById('addDate');
  if (el) el.value = today;
}

async function loadUser() {
  try {
    const user = await API.get('/auth/me/');
    const name = user.first_name || user.email.split('@')[0];
    document.getElementById('sidebarName').textContent = name;
    document.getElementById('sidebarAvatar').textContent = name[0].toUpperCase();
    document.getElementById('sidebarPlan').textContent = user.is_premium ? '👑 Premium' : 'Free Plan';
    loadNotifCount();
  } catch(e) {}
}

async function loadNotifCount() {
  try {
    const data = await API.get('/notifications/unread_count/');
    const count = data.unread_count || 0;
    const badge = document.getElementById('navNotifBadge');
    const dot = document.getElementById('notifDot');
    if (count > 0) {
      badge.textContent = count; badge.style.display = 'inline';
      dot.style.display = 'block';
    }
  } catch(e) {}
}

// Use demo data if API not available
async function loadDashboardStats() {
  try {
    const data = await API.get('/analytics/dashboard/');
    document.getElementById('totalBalance').textContent = formatMoneyFull(data.total_balance);
    document.getElementById('monthlyIncome').textContent = formatMoneyFull(data.monthly_income);
    document.getElementById('monthlyExpenses').textContent = formatMoneyFull(data.monthly_expenses);
    document.getElementById('savings').textContent = formatMoneyFull(data.savings);
    setChangeLabel('incomeChange', data.income_change, true);
    setChangeLabel('expenseChange', data.expense_change, false);
  } catch(e) {
    // Demo data
    document.getElementById('totalBalance').textContent = "12,450,000 so'm";
    document.getElementById('monthlyIncome').textContent = "8,500,000 so'm";
    document.getElementById('monthlyExpenses').textContent = "5,230,000 so'm";
    document.getElementById('savings').textContent = "3,270,000 so'm";
    document.getElementById('incomeChange').innerHTML = '<i class="fa fa-arrow-up"></i> +12.3% o\'tgan oyga nisbatan';
    document.getElementById('expenseChange').innerHTML = '<i class="fa fa-arrow-down"></i> -5.1% o\'tgan oyga nisbatan';
  }
}

function setChangeLabel(id, pct, positive) {
  const el = document.getElementById(id);
  const icon = positive ? (pct >= 0 ? 'fa-arrow-up' : 'fa-arrow-down') : (pct <= 0 ? 'fa-arrow-down' : 'fa-arrow-up');
  el.innerHTML = `<i class="fa ${icon}"></i> ${Math.abs(pct)}% o'tgan oyga nisbatan`;
  el.className = 'stat-change ' + (positive ? (pct >= 0 ? 'up' : 'down') : (pct <= 0 ? 'up' : 'down'));
}

async function loadTrend(months = 6) {
  const labels = getLast6MonthLabels(months);
  let incomeData = new Array(months).fill(0);
  let expenseData = new Array(months).fill(0);

  try {
    const data = await API.get(`/analytics/trends/?months=${months}`);
    if (data && data.length > 0) {
      const monthNames = ['Yan','Feb','Mar','Apr','May','Iyn','Iyl','Avg','Sen','Okt','Noy','Dek'];
      const now = new Date();
      
      data.forEach(item => {
        const d = new Date(item.month);
        const label = monthNames[d.getMonth()];
        const idx = labels.indexOf(label);
        if (idx !== -1) {
          if (item.transaction_type === 'income') incomeData[idx] = parseFloat(item.total);
          else expenseData[idx] = parseFloat(item.total);
        }
      });
    }
  } catch(e) {
    console.error("Trend load error:", e);
    // Fallback demo if no data
    incomeData = [3200000, 4100000, 3800000, 5200000, 4900000, 8500000].slice(-months);
    expenseData = [2800000, 3500000, 3100000, 4800000, 4200000, 5230000].slice(-months);
  }

  if (trendChart) trendChart.destroy();
  const ctx = document.getElementById('trendChart').getContext('2d');
  trendChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Daromad',
          data: incomeData,
          borderColor: '#10b981',
          backgroundColor: 'rgba(16,185,129,0.1)',
          fill: true,
          tension: 0.4,
          pointBackgroundColor: '#10b981',
          pointRadius: 5,
          pointHoverRadius: 8,
        },
        {
          label: 'Xarajat',
          data: expenseData,
          borderColor: '#6366f1',
          backgroundColor: 'rgba(99,102,241,0.1)',
          fill: true,
          tension: 0.4,
          pointBackgroundColor: '#6366f1',
          pointRadius: 5,
          pointHoverRadius: 8,
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      interaction: { intersect: false, mode: 'index' },
      plugins: {
        legend: { labels: { color: getComputedStyle(document.documentElement).getPropertyValue('--text-secondary') || '#a0a0c0', usePointStyle: true } },
        tooltip: {
          backgroundColor: 'rgba(15,15,42,0.9)',
          titleColor: '#f0f0ff',
          bodyColor: '#a0a0c0',
          borderColor: 'rgba(255,255,255,0.1)',
          borderWidth: 1,
          padding: 12,
          callbacks: { label: (c) => ` ${c.dataset.label}: ${formatMoneyFull(c.raw)}` }
        }
      },
      scales: {
        x: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#606080' } },
        y: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#606080', callback: (v) => formatMoney(v) } }
      }
    }
  });
}

async function loadCategoryPie() {
  let categories = [
    { name: 'Oziq-ovqat', total: 1850000, icon: '🍕', color: '#6366f1' },
    { name: 'Transport', total: 980000, icon: '🚗', color: '#8b5cf6' },
    { name: 'Ko\'ngil ochar', total: 650000, icon: '🎮', color: '#06b6d4' },
    { name: 'Salomatlik', total: 420000, icon: '💊', color: '#10b981' },
    { name: 'Boshqa', total: 330000, icon: '📦', color: '#f59e0b' },
  ];

  try {
    const data = await API.get('/analytics/categories/');
    if (data && data.length > 0) {
      categories = data.map(item => ({
        name: item.category__name || 'Kategoriyasiz',
        total: parseFloat(item.total),
        icon: item.category__icon || '📦',
        color: item.category__color || '#6366f1'
      }));
    }
  } catch(e) {
    console.error("Categories load error:", e);
  }

  if (pieChart) pieChart.destroy();
  const ctx = document.getElementById('pieChart').getContext('2d');
  pieChart = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: categories.map(c => c.name),
      datasets: [{
        data: categories.map(c => c.total),
        backgroundColor: categories.map(c => c.color),
        borderWidth: 3,
        borderColor: 'rgba(10,10,26,0.8)',
        hoverOffset: 8
      }]
    },
    options: {
      responsive: true,
      cutout: '70%',
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: 'rgba(15,15,42,0.9)',
          titleColor: '#f0f0ff',
          bodyColor: '#a0a0c0',
          callbacks: { label: (c) => ` ${formatMoneyFull(c.raw)}` }
        }
      }
    }
  });

  // Labels
  const labelsEl = document.getElementById('pieLabels');
  labelsEl.innerHTML = categories.map(c => `
    <div class="d-flex align-items-center justify-content-between mb-2">
      <div class="d-flex align-items-center gap-2">
        <div style="width:10px;height:10px;border-radius:50%;background:${c.color};flex-shrink:0"></div>
        <span style="font-size:.8rem;color:var(--text-secondary)">${c.icon} ${c.name}</span>
      </div>
      <span style="font-size:.8rem;font-weight:600;color:var(--text-primary)">${formatMoney(c.total)}</span>
    </div>
  `).join('');
}

async function loadRecentTxns() {
  const container = document.getElementById('recentTxns');
  let txns = [];
  try {
    const data = await API.get('/transactions/?page_size=8');
    txns = data.results || [];
  } catch(e) {
    // Fallback only on network error, not on empty list
    txns = [
      { title: 'Korzinka', amount: -125000, category_icon: '🍕', category_name: 'Oziq-ovqat', transaction_date: new Date().toISOString(), payment_method: 'card', transaction_type: 'expense' },
      { title: 'Maosh', amount: 8500000, category_icon: '💰', category_name: 'Daromad', transaction_date: new Date().toISOString(), payment_method: 'card', transaction_type: 'income' },
    ];
  }

  if (txns.length === 0) {
    container.innerHTML = '<div class="text-center py-4 text-muted">Tranzaksiyalar mavjud emas.</div>';
    return;
  }

  container.innerHTML = txns.map(t => `
    <div class="txn-item">
      <div class="txn-icon" style="background:rgba(99,102,241,.1)">${t.category_icon || '💳'}</div>
      <div class="txn-info">
        <div class="txn-title">${t.title}</div>
        <div class="txn-sub">${t.category_name || 'Kategoriyasiz'} · ${t.payment_method === 'card' ? '💳' : '💵'} · ${timeAgo(t.transaction_date)}</div>
      </div>
      <div class="txn-amount ${t.transaction_type === 'income' ? 'income' : 'expense'}">
        ${t.transaction_type === 'income' ? '+' : '-'}${formatMoney(Math.abs(t.amount))}
      </div>
    </div>
  `).join('');
}

async function loadGoalsPreview() {
  const container = document.getElementById('goalsPreview');
  const demoGoals = [
    { title: 'Yangi iPhone', icon: '📱', current_amount: 3500000, target_amount: 8000000, color: '#6366f1' },
    { title: 'Mashina', icon: '🚗', current_amount: 15000000, target_amount: 80000000, color: '#10b981' },
  ];

  let goals = demoGoals;
  try {
    const data = await API.get('/goals/?page_size=3');
    if (data.results && data.results.length > 0) goals = data.results;
  } catch(e) {}

  container.innerHTML = goals.slice(0,2).map(g => {
    const pct = Math.min(100, (g.current_amount / g.target_amount * 100)).toFixed(0);
    return `
      <div class="mb-3">
        <div class="d-flex align-items-center justify-content-between mb-1">
          <span style="font-size:.9rem;font-weight:600;color:var(--text-primary)">${g.icon || '🎯'} ${g.title}</span>
          <span style="font-size:.75rem;color:var(--text-muted)">${pct}%</span>
        </div>
        <div class="progress-custom">
          <div class="progress-fill" style="width:${pct}%;background:${g.color || 'var(--gradient-primary)'}"></div>
        </div>
        <div class="d-flex justify-content-between mt-1">
          <span style="font-size:.7rem;color:var(--text-muted)">${formatMoney(g.current_amount)} so'm</span>
          <span style="font-size:.7rem;color:var(--text-muted)">${formatMoney(g.target_amount)} so'm</span>
        </div>
      </div>
    `;
  }).join('');
}

async function loadAIInsight() {
  const insights = [
    "Bu oy transport xarajatlaringiz 25% oshgan. Ommaviy transportdan foydalaning — yiliga 2 mln so'm tejashingiz mumkin! 🚌",
    "Kafelarga bu oy 850 ming so'm sarfladingiz. Agar 20% kamaytisangiz, yiliga 2 mln so'm tejaysiz! ☕",
    "Ajoyib! Bu oy daromadingiz xarajatlardan 38% yuqori. Tejamkorlik maqsadlaringiz yaxshi bormoqda 🎉",
  ];
  document.getElementById('aiInsight').textContent = insights[Math.floor(Math.random() * insights.length)];
}

function getLast6MonthLabels(n = 6) {
  const months = ['Yan','Feb','Mar','Apr','May','Iyn','Iyl','Avg','Sen','Okt','Noy','Dek'];
  const result = [];
  const now = new Date();
  for (let i = n - 1; i >= 0; i--) {
    const d = new Date(now.getFullYear(), now.getMonth() - i, 1);
    result.push(months[d.getMonth()]);
  }
  return result;
}

// Quick Add
function showQuickAdd() {
  new bootstrap.Modal(document.getElementById('quickAddModal')).show();
}

function setType(type) {
  currentType = type;
  document.getElementById('typeExpense').className = type === 'expense' ? 'btn-gradient type-btn' : 'btn-ghost type-btn';
  document.getElementById('typeIncome').className = type === 'income' ? 'btn-gradient type-btn' : 'btn-ghost type-btn';
}

async function quickAddTransaction() {
  const title = document.getElementById('addTitle').value;
  const amount = document.getElementById('addAmount').value;
  const date = document.getElementById('addDate').value;
  const payment = document.getElementById('addPayment').value;
  const note = document.getElementById('addNote').value;

  if (!title || !amount) return alert("Sarlavha va summani kiriting!");

  try {
    await API.post('/transactions/', {
      title, amount, transaction_type: currentType,
      payment_method: payment, transaction_date: date + 'T00:00:00Z',
      description: note,
    });
    bootstrap.Modal.getInstance(document.getElementById('quickAddModal')).hide();
    await loadDashboardStats();
    await loadRecentTxns();
    await loadTrend(6);
    await loadCategoryPie();
    alert('✅ Tranzaksiya qo\'shildi!');
  } catch(e) {
    alert('Xatolik: ' + e.message);
  }
}

// Sidebar mobile
function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('mobile-open');
  document.getElementById('sidebarOverlay').classList.toggle('active');
}
function closeSidebar() {
  document.getElementById('sidebar').classList.remove('mobile-open');
  document.getElementById('sidebarOverlay').classList.remove('active');
}

function updateThemeIcon() {
  const theme = localStorage.getItem('theme') || 'dark';
  document.getElementById('themeIcon').className = theme === 'dark' ? 'fa fa-sun' : 'fa fa-moon';
}

const origToggleTheme = toggleTheme;
window.toggleTheme = function() { origToggleTheme(); updateThemeIcon(); };

function setLang(lang) { localStorage.setItem('lang', lang); location.reload(); }
