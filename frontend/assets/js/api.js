const API_BASE = 'http://localhost:8000/api/v1';

const API = {
  getHeaders() {
    const token = localStorage.getItem('access_token');
    return {
      'Content-Type': 'application/json',
      ...(token ? { 'Authorization': `Bearer ${token}` } : {})
    };
  },

  async request(method, endpoint, data = null, isFormData = false) {
    const options = {
      method,
      headers: isFormData ? { 'Authorization': `Bearer ${localStorage.getItem('access_token')}` } : this.getHeaders(),
    };
    if (data) options.body = isFormData ? data : JSON.stringify(data);

    try {
      const res = await fetch(`${API_BASE}${endpoint}`, options);
      if (res.status === 401) {
        const refreshed = await this.refreshToken();
        if (refreshed) return this.request(method, endpoint, data, isFormData);
        else { this.logout(); return; }
      }
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(JSON.stringify(err));
      }
      if (res.status === 204) return null;
      return res.json();
    } catch (e) {
      throw e;
    }
  },

  async refreshToken() {
    const refresh = localStorage.getItem('refresh_token');
    if (!refresh) return false;
    try {
      const res = await fetch(`${API_BASE}/auth/token/refresh/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh })
      });
      if (res.ok) {
        const data = await res.json();
        localStorage.setItem('access_token', data.access);
        return true;
      }
      return false;
    } catch { return false; }
  },

  logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    window.location.href = '../pages/login.html';
  },

  get: (endpoint) => API.request('GET', endpoint),
  post: (endpoint, data) => API.request('POST', endpoint, data),
  put: (endpoint, data) => API.request('PUT', endpoint, data),
  patch: (endpoint, data) => API.request('PATCH', endpoint, data),
  delete: (endpoint) => API.request('DELETE', endpoint),
  upload: (endpoint, formData) => API.request('POST', endpoint, formData, true),
};

const Auth = {
  async login(email, password) {
    try {
      const res = await API.post('/auth/login/', { email, password });
      localStorage.setItem('access_token', res.access);
      localStorage.setItem('refresh_token', res.refresh);
      return res;
    } catch (e) {
      throw e;
    }
  },

  async register(data) {
    try {
      const res = await API.post('/auth/register/', data);
      localStorage.setItem('access_token', res.tokens.access);
      localStorage.setItem('refresh_token', res.tokens.refresh);
      return res;
    } catch (e) {
      throw e;
    }
  },

  logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    window.location.href = 'login.html';
  },

  isLoggedIn() {
    return !!localStorage.getItem('access_token');
  }
};

// Format currency
function formatMoney(amount, currency = 'UZS') {
  const num = parseFloat(amount) || 0;
  if (num >= 1000000) return (num / 1000000).toFixed(1) + ' mln';
  if (num >= 1000) return (num / 1000).toFixed(0) + ' ming';
  return num.toLocaleString('ru-RU');
}

function formatMoneyFull(amount) {
  return parseFloat(amount || 0).toLocaleString('ru-RU') + " so'm";
}

// Format date
function formatDate(dateStr) {
  if (!dateStr) return '';
  const d = new Date(dateStr);
  return d.toLocaleDateString('uz-UZ', { day: '2-digit', month: 'short', year: 'numeric' });
}

function timeAgo(dateStr) {
  const now = new Date();
  const d = new Date(dateStr);
  const diff = Math.floor((now - d) / 1000);
  if (diff < 60) return 'Hozir';
  if (diff < 3600) return Math.floor(diff/60) + ' daq. oldin';
  if (diff < 86400) return Math.floor(diff/3600) + ' soat oldin';
  return Math.floor(diff/86400) + ' kun oldin';
}

// Auth guard
function requireAuth() {
  if (!localStorage.getItem('access_token')) {
    window.location.href = 'login.html';
    return false;
  }
  return true;
}

// Theme
function initTheme() {
  const theme = localStorage.getItem('theme') || 'dark';
  document.documentElement.setAttribute('data-theme', theme);
}

function toggleTheme() {
  const current = document.documentElement.getAttribute('data-theme');
  const next = current === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  localStorage.setItem('theme', next);
}

// Language
const LANG = {
  uz: {
    dashboard: 'Bosh sahifa', transactions: 'Tranzaksiyalar', expenses: 'Xarajatlar',
    goals: 'Maqsadlar', analytics: 'Tahlil', ai_chat: 'AI Chat',
    family: 'Oila', notifications: 'Bildirishnomalar', settings: 'Sozlamalar',
    balance: 'Umumiy balans', income: 'Daromad', expense: 'Xarajat',
    savings: 'Tejamkorlik', add: "Qo'shish", edit: 'Tahrirlash', delete: "O'chirish",
  },
  ru: {
    dashboard: 'Главная', transactions: 'Транзакции', expenses: 'Расходы',
    goals: 'Цели', analytics: 'Аналитика', ai_chat: 'AI Chat',
    family: 'Семья', notifications: 'Уведомления', settings: 'Настройки',
    balance: 'Общий баланс', income: 'Доход', expense: 'Расход',
    savings: 'Сбережения', add: 'Добавить', edit: 'Изменить', delete: 'Удалить',
  },
  en: {
    dashboard: 'Dashboard', transactions: 'Transactions', expenses: 'Expenses',
    goals: 'Goals', analytics: 'Analytics', ai_chat: 'AI Chat',
    family: 'Family', notifications: 'Notifications', settings: 'Settings',
    balance: 'Total Balance', income: 'Income', expense: 'Expense',
    savings: 'Savings', add: 'Add', edit: 'Edit', delete: 'Delete',
  }
};

function t(key) {
  const lang = localStorage.getItem('lang') || 'uz';
  return (LANG[lang] || LANG.uz)[key] || key;
}

initTheme();
