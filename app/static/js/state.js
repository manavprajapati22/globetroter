// Reactive Application State & Auth Management
import { API } from './api.js';

class StateStore {
  constructor() {
    this.user = null;
    this.token = API.getToken();
    this.theme = localStorage.getItem('gt_theme') || 'light';
    this.activeTrip = null;
    this.listeners = [];
  }

  subscribe(listener) {
    this.listeners.push(listener);
    return () => {
      this.listeners = this.listeners.filter(l => l !== listener);
    };
  }

  notify(event, payload) {
    this.listeners.forEach(fn => fn(event, payload));
  }

  async init() {
    this.applyTheme(this.theme);
    if (this.token) {
      try {
        this.user = await API.get('/api/auth/me');
      } catch (e) {
        console.warn('Session expired or invalid, clearing credentials.');
        this.logout();
      }
    }
    this.notify('auth_changed', this.user);
  }

  async login(email, password) {
    const data = await API.post('/api/auth/login', { email, password });
    this.token = data.access_token;
    API.setToken(this.token);
    this.user = data.user;
    this.notify('auth_changed', this.user);
    return data.user;
  }

  async register(formData) {
    const data = await API.post('/api/auth/register', formData);
    this.token = data.access_token;
    API.setToken(this.token);
    this.user = data.user;
    this.notify('auth_changed', this.user);
    return data.user;
  }

  logout() {
    this.token = null;
    this.user = null;
    API.setToken(null);
    this.notify('auth_changed', null);
  }

  toggleTheme() {
    this.theme = this.theme === 'light' ? 'dark' : 'light';
    localStorage.setItem('gt_theme', this.theme);
    this.applyTheme(this.theme);
    this.notify('theme_changed', this.theme);
  }

  applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
  }

  setActiveTrip(trip) {
    this.activeTrip = trip;
    this.notify('active_trip_changed', trip);
  }
}

export const State = new StateStore();
