import { State } from './state.js';
import { API } from './api.js';
import { showToast } from './components/toast.js';

// Views
import { renderLoginView, initLoginEvents, renderRegisterView, initRegisterEvents } from './views/auth.js';
import { renderDashboardView } from './views/dashboard.js';
import { renderCreateTripView, initCreateTripEvents } from './views/create_trip.js';
import { renderMyTripsView, initMyTripsEvents } from './views/my_trips.js';
import { renderBuilderView, initBuilderEvents } from './views/builder.js';
import { renderItineraryView } from './views/itinerary_view.js';
import { renderCalendarView } from './views/calendar.js';
import { renderBudgetView, initBudgetEvents } from './views/budget.js';
import { renderDiscoveryView, initDiscoveryEvents } from './views/discovery.js';
import { renderPublicShareView, initPublicShareEvents } from './views/public_share.js';
import { renderCommunityView, initCommunityEvents } from './views/community.js';
import { renderProfileView, initProfileEvents } from './views/profile.js';
import { renderAdminView, initAdminEvents } from './views/admin.js';

class Router {
  constructor() {
    this.routes = [];
    this.currentRoute = null;
  }

  navigate(hash) {
    window.location.hash = hash;
  }

  getRouteInfo() {
    const hash = window.location.hash || '#/';
    const [path, queryString] = hash.split('?');
    const queryParams = Object.fromEntries(new URLSearchParams(queryString || ''));

    // Route matching
    const tripBuilderMatch = path.match(/^#\/trips\/([^\/]+)\/builder$/);
    const tripItineraryMatch = path.match(/^#\/trips\/([^\/]+)\/itinerary$/);
    const tripCalendarMatch = path.match(/^#\/trips\/([^\/]+)\/calendar$/);
    const tripBudgetMatch = path.match(/^#\/trips\/([^\/]+)\/budget$/);
    const publicShareMatch = path.match(/^#\/share\/([^\/]+)$/);

    if (tripBuilderMatch) return { name: 'trip_builder', tripId: tripBuilderMatch[1], queryParams };
    if (tripItineraryMatch) return { name: 'trip_itinerary', tripId: tripItineraryMatch[1], queryParams };
    if (tripCalendarMatch) return { name: 'trip_calendar', tripId: tripCalendarMatch[1], queryParams };
    if (tripBudgetMatch) return { name: 'trip_budget', tripId: tripBudgetMatch[1], queryParams };
    if (publicShareMatch) return { name: 'public_share', shareToken: publicShareMatch[1], queryParams };

    if (path === '#/login') return { name: 'login', queryParams };
    if (path === '#/register') return { name: 'register', queryParams };
    if (path === '#/create-trip') return { name: 'create_trip', queryParams };
    if (path === '#/trips') return { name: 'trips', queryParams };
    if (path === '#/discovery') return { name: 'discovery', queryParams };
    if (path === '#/community') return { name: 'community', queryParams };
    if (path === '#/profile') return { name: 'profile', queryParams };
    if (path === '#/admin') return { name: 'admin', queryParams };

    return { name: 'dashboard', queryParams };
  }

  async handleRouteChange() {
    const routeInfo = this.getRouteInfo();
    const mainView = document.getElementById('main-view');
    const tripContextBar = document.getElementById('trip-context-bar');

    // Manage Context Bar
    const isTripWorkspace = routeInfo.name.startsWith('trip_');
    if (isTripWorkspace && routeInfo.tripId) {
      tripContextBar.style.display = 'block';
      this.updateTripContextBar(routeInfo);
    } else {
      tripContextBar.style.display = 'none';
    }

    // Render View
    mainView.innerHTML = `<div style="text-align: center; padding: 60px 0; color: var(--text-muted);"><i class="fa-solid fa-spinner fa-spin fa-2x"></i></div>`;

    let html = '';
    let initEvents = null;

    switch (routeInfo.name) {
      case 'login':
        html = renderLoginView();
        initEvents = (c) => initLoginEvents(c, this);
        break;
      case 'register':
        html = renderRegisterView();
        initEvents = (c) => initRegisterEvents(c, this);
        break;
      case 'create_trip':
        if (!State.user) { this.navigate('#/login'); return; }
        html = renderCreateTripView();
        initEvents = (c) => initCreateTripEvents(c, this);
        break;
      case 'trips':
        if (!State.user) { this.navigate('#/login'); return; }
        html = await renderMyTripsView();
        initEvents = (c) => initMyTripsEvents(c, this);
        break;
      case 'trip_builder':
        if (!State.user) { this.navigate('#/login'); return; }
        html = await renderBuilderView(routeInfo.tripId);
        initEvents = (c) => initBuilderEvents(c, routeInfo.tripId, this);
        break;
      case 'trip_itinerary':
        if (!State.user) { this.navigate('#/login'); return; }
        html = await renderItineraryView(routeInfo.tripId);
        break;
      case 'trip_calendar':
        if (!State.user) { this.navigate('#/login'); return; }
        html = await renderCalendarView(routeInfo.tripId);
        break;
      case 'trip_budget':
        if (!State.user) { this.navigate('#/login'); return; }
        html = await renderBudgetView(routeInfo.tripId);
        initEvents = (c) => initBudgetEvents(c, routeInfo.tripId, this);
        break;
      case 'discovery':
        html = await renderDiscoveryView(routeInfo.queryParams);
        initEvents = (c) => initDiscoveryEvents(c, this);
        break;
      case 'community':
        html = await renderCommunityView();
        initEvents = (c) => initCommunityEvents(c, this);
        break;
      case 'public_share':
        html = await renderPublicShareView(routeInfo.shareToken);
        initEvents = (c) => initPublicShareEvents(c, routeInfo.shareToken, this);
        break;
      case 'profile':
        if (!State.user) { this.navigate('#/login'); return; }
        html = await renderProfileView();
        initEvents = (c) => initProfileEvents(c, this);
        break;
      case 'admin':
        if (!State.user || State.user.role !== 'admin') { this.navigate('#/'); return; }
        html = await renderAdminView();
        initEvents = (c) => initAdminEvents(c, this);
        break;
      case 'dashboard':
      default:
        html = await renderDashboardView();
        break;
    }

    mainView.innerHTML = html;
    if (initEvents) initEvents(mainView);

    this.updateNavLinks(routeInfo);
    window.scrollTo(0, 0);
  }

  async updateTripContextBar(routeInfo) {
    const tripId = routeInfo.tripId;
    let trip = State.activeTrip;
    if (!trip || trip.id !== tripId) {
      try {
        trip = await API.get(`/api/trips/${tripId}`);
        State.setActiveTrip(trip);
      } catch (e) {
        return;
      }
    }

    document.getElementById('context-trip-title').innerText = trip.name;
    const statusBadge = document.getElementById('context-trip-status');
    statusBadge.innerText = trip.status.toUpperCase();
    statusBadge.className = `badge badge-${trip.status}`;

    // Update tab links with tripId
    document.querySelectorAll('.trip-context-nav .trip-tab').forEach(tab => {
      const tabType = tab.getAttribute('data-tab');
      tab.href = `#/trips/${tripId}/${tabType}`;
      if (routeInfo.name === `trip_${tabType}`) {
        tab.classList.add('active');
      } else {
        tab.classList.remove('active');
      }
    });

    const shareBtn = document.getElementById('context-share-btn');
    if (shareBtn) {
      shareBtn.onclick = () => {
        window.location.hash = `#/trips/${tripId}/builder`;
      };
    }
  }

  updateNavLinks(routeInfo) {
    // Desktop Nav
    document.querySelectorAll('.desktop-nav .nav-link').forEach(link => {
      const route = link.getAttribute('data-route');
      if (routeInfo.name === route || (route === 'trips' && routeInfo.name.startsWith('trip_'))) {
        link.classList.add('active');
      } else {
        link.classList.remove('active');
      }
    });

    // Mobile Bottom Nav
    document.querySelectorAll('.mobile-bottom-nav .mobile-nav-item').forEach(link => {
      const route = link.getAttribute('data-route');
      if (routeInfo.name === route || (route === 'trips' && routeInfo.name.startsWith('trip_'))) {
        link.classList.add('active');
      } else {
        link.classList.remove('active');
      }
    });

    // Show/Hide Admin Nav Link
    const adminLink = document.querySelector('.admin-only-link');
    if (adminLink) {
      adminLink.style.display = (State.user && State.user.role === 'admin') ? 'flex' : 'none';
    }

    // Render User Menu
    this.renderUserMenu();
  }

  renderUserMenu() {
    const container = document.getElementById('user-menu-container');
    if (!container) return;

    if (State.user) {
      const avatarSrc = State.user.profile_photo_url || '/static/images/avatars/default.svg';
      container.innerHTML = `
        <div style="position: relative;">
          <button class="user-profile-btn" id="user-avatar-btn">
            <img src="${avatarSrc}" onerror="this.src='/static/images/avatars/default.svg'" class="avatar-sm" alt="Avatar">
            <span style="font-weight: 600; font-size: 0.85rem; max-width: 110px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">${State.user.first_name}</span>
            <i class="fa-solid fa-chevron-down" style="font-size: 0.7rem; color: var(--text-muted);"></i>
          </button>
          <div class="dropdown-menu demo-dropdown-menu" id="user-avatar-menu" style="width: 200px;">
            <div class="dropdown-header">Signed in as ${State.user.first_name}</div>
            <a href="#/profile" class="dropdown-item"><i class="fa-solid fa-user"></i> Profile & Settings</a>
            <a href="#/trips" class="dropdown-item"><i class="fa-solid fa-suitcase-rolling"></i> My Trips</a>
            ${State.user.role === 'admin' ? '<a href="#/admin" class="dropdown-item" style="color: var(--accent-rose);"><i class="fa-solid fa-shield-halved"></i> Admin Console</a>' : ''}
            <div style="border-top: 1px solid var(--border-subtle); margin: 4px 0;"></div>
            <button class="dropdown-item" id="btn-user-logout" style="color: var(--accent-rose);"><i class="fa-solid fa-arrow-right-from-bracket"></i> Log Out</button>
          </div>
        </div>
      `;

      const avatarBtn = container.querySelector('#user-avatar-btn');
      const avatarMenu = container.querySelector('#user-avatar-menu');
      if (avatarBtn && avatarMenu) {
        avatarBtn.addEventListener('click', (e) => {
          e.stopPropagation();
          avatarMenu.classList.toggle('show');
        });
      }

      const logoutBtn = container.querySelector('#btn-user-logout');
      if (logoutBtn) {
        logoutBtn.addEventListener('click', () => {
          State.logout();
          showToast('You have been logged out', 'info');
          this.navigate('#/login');
        });
      }
    } else {
      container.innerHTML = `
        <div style="display: flex; gap: 8px;">
          <a href="#/login" class="btn btn-outline btn-sm">Log In</a>
          <a href="#/register" class="btn btn-primary btn-sm">Sign Up</a>
        </div>
      `;
    }
  }
}

// App Initialization
document.addEventListener('DOMContentLoaded', async () => {
  const router = new Router();
  await State.init();

  // Route Listener
  window.addEventListener('hashchange', () => router.handleRouteChange());
  router.handleRouteChange();

  // State change listener
  State.subscribe((event) => {
    if (event === 'auth_changed') {
      router.updateNavLinks(router.getRouteInfo());
    }
  });

  // Global Theme Switcher
  const themeBtn = document.getElementById('theme-toggle-btn');
  if (themeBtn) {
    themeBtn.addEventListener('click', () => State.toggleTheme());
  }

  // Demo Switcher Dropdown Toggle
  const demoBtn = document.getElementById('demo-switcher-btn');
  const demoMenu = document.getElementById('demo-dropdown-menu');
  if (demoBtn && demoMenu) {
    demoBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      demoMenu.classList.toggle('show');
    });

    document.querySelectorAll('.switch-demo-user').forEach(btn => {
      btn.addEventListener('click', async () => {
        const email = btn.getAttribute('data-email');
        const pass = btn.getAttribute('data-pass');
        try {
          await State.login(email, pass);
          showToast(`Switched account to ${email}`, 'success');
          demoMenu.classList.remove('show');
          router.navigate('#/trips');
        } catch (err) {
          showToast(err.message, 'error');
        }
      });
    });
  }

  // Close menus on outside click
  document.addEventListener('click', () => {
    if (demoMenu) demoMenu.classList.remove('show');
    const userMenu = document.getElementById('user-avatar-menu');
    if (userMenu) userMenu.classList.remove('show');
  });

  // Global Shortcut Cmd+K / Ctrl+K
  document.addEventListener('keydown', (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
      e.preventDefault();
      router.navigate('#/discovery');
    }
  });

  const headerSearchBtn = document.getElementById('header-search-btn');
  if (headerSearchBtn) {
    headerSearchBtn.addEventListener('click', () => router.navigate('#/discovery'));
  }
});
