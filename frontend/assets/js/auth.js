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
