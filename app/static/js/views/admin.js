import { API } from '../api.js';
import { State } from '../state.js';
import { showToast } from '../components/toast.js';
import { renderEmptyState } from '../components/empty_state.js';

let platformActivityChartInstance = null;

export async function renderAdminView() {
  const user = State.user;
  if (!user || user.role !== 'admin') {
    return `<div class="card">${renderEmptyState({ icon: 'fa-shield-halved', title: 'Administrator Access Required', description: 'You need administrative credentials to access the analytics and management console.' })}</div>`;
  }

  let analytics = null;
  let users = [];

  try {
    analytics = await API.get('/api/admin/analytics/overview');
    users = await API.get('/api/admin/users');
  } catch (err) {
    console.error('Error fetching admin data:', err);
  }

  const kpis = analytics?.kpis || { total_users: 0, total_trips: 0, total_stops: 0, total_activities: 0, total_shared_trips: 0, total_planned_budget: 0 };

  return `
    <div>
      <div class="section-header" style="margin-bottom: 24px;">
        <div>
          <h1 style="font-size: 1.8rem; font-weight: 800; letter-spacing: -0.02em;">Operations & Analytics Console</h1>
          <p style="color: var(--text-muted); font-size: 0.9rem;">Platform KPIs, destination popularity rankings, and user accounts</p>
        </div>
      </div>

      <!-- KPI Metrics Grid -->
      <div class="budget-kpi-grid">
        <div class="metric-card">
          <span class="metric-label">Registered Travelers</span>
          <span class="metric-value">${kpis.total_users}</span>
          <span class="metric-subtext">Active explorer accounts</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">Total Itineraries</span>
          <span class="metric-value">${kpis.total_trips}</span>
          <span class="metric-subtext">${kpis.total_stops} Multi-City stops</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">Scheduled Activities</span>
          <span class="metric-value">${kpis.total_activities}</span>
          <span class="metric-subtext">Experiences planned</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">Platform Planned Budget</span>
          <span class="metric-value">$${kpis.total_planned_budget.toLocaleString()}</span>
          <span class="metric-subtext">${kpis.total_shared_trips} Community shared</span>
        </div>
      </div>

      <!-- Popular Destinations & Activity Rankings -->
      <div class="grid-2" style="margin-bottom: 32px;">
        <div class="card" style="padding: 24px;">
          <h3 style="font-size: 1.15rem; font-weight: 700; margin-bottom: 16px;"><i class="fa-solid fa-trophy" style="color: var(--accent-amber);"></i> Top Destination Cities</h3>
          <div style="display: flex; flex-direction: column; gap: 12px;">
            ${(analytics?.top_cities || []).map((city, idx) => `
              <div style="display: flex; align-items: center; justify-content: space-between; padding: 8px 12px; background: var(--bg-subtle); border-radius: var(--radius-md);">
                <div style="display: flex; align-items: center; gap: 10px;">
                  <span style="font-weight: 800; font-size: 0.9rem; color: var(--text-muted); width: 20px;">#${idx + 1}</span>
                  <img src="${city.image_url || '/static/images/destinations/munnar.svg'}" onerror="this.src='/static/images/destinations/munnar.svg'" style="width: 36px; height: 36px; border-radius: var(--radius-sm); object-fit: cover;">
                  <div>
                    <div style="font-weight: 700; font-size: 0.9rem;">${city.name}, ${city.country}</div>
                  </div>
                </div>
                <div style="text-align: right; font-size: 0.8rem;">
                  <strong>${city.trip_count}</strong> trips planned • <strong>${city.saved_count}</strong> saves
                </div>
              </div>
            `).join('')}
          </div>
        </div>

        <div class="card" style="padding: 24px;">
          <h3 style="font-size: 1.15rem; font-weight: 700; margin-bottom: 16px;"><i class="fa-solid fa-chart-pie" style="color: var(--accent-purple);"></i> Activity Category Distribution</h3>
          <div class="chart-container">
            <canvas id="admin-category-canvas"></canvas>
          </div>
        </div>
      </div>

      <!-- User Management Table -->
      <div class="card" style="padding: 24px;">
        <h3 style="font-size: 1.2rem; font-weight: 700; margin-bottom: 16px;">Platform Users Management</h3>
        <div class="data-table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>Traveler</th>
                <th>Email</th>
                <th>Location</th>
                <th>Role</th>
                <th>Status</th>
                <th style="text-align: right;">Action</th>
              </tr>
            </thead>
            <tbody>
              ${users.map(u => `
                <tr>
                  <td>
                    <div style="display: flex; align-items: center; gap: 8px;">
                      <img src="${u.profile_photo_url || '/static/images/avatars/default.svg'}" onerror="this.src='/static/images/avatars/default.svg'" class="avatar-sm" alt="Avatar">
                      <strong>${u.first_name} ${u.last_name}</strong>
                    </div>
                  </td>
                  <td>${u.email}</td>
                  <td>${u.city ? u.city + ', ' : ''}${u.country || 'Global'}</td>
                  <td><span class="dest-pill" style="text-transform: uppercase;">${u.role}</span></td>
                  <td><span class="badge badge-ongoing">${u.status}</span></td>
                  <td style="text-align: right;">
                    <button class="btn btn-outline btn-sm btn-toggle-role" data-id="${u.id}" data-role="${u.role}">
                      ${u.role === 'admin' ? 'Demote to User' : 'Promote to Admin'}
                    </button>
                  </td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  `;
}

export function initAdminEvents(container, router) {
  // Render Activity Distribution Chart
  const canvas = container.querySelector('#admin-category-canvas');
  if (canvas) {
    if (platformActivityChartInstance) platformActivityChartInstance.destroy();
    platformActivityChartInstance = new Chart(canvas, {
      type: 'doughnut',
      data: {
        labels: ['Sightseeing', 'Food & Dining', 'Adventure', 'Culture', 'Nature'],
        datasets: [{
          data: [42, 28, 16, 10, 4],
          backgroundColor: ['#0284c7', '#f59e0b', '#10b981', '#8b5cf6', '#38bdf8'],
          borderWidth: 2,
          borderColor: 'transparent'
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { position: 'bottom' } }
      }
    });
  }

  // Toggle user role
  container.querySelectorAll('.btn-toggle-role').forEach(btn => {
    btn.addEventListener('click', async () => {
      const userId = btn.getAttribute('data-id');
      const currentRole = btn.getAttribute('data-role');
      const newRole = currentRole === 'admin' ? 'user' : 'admin';

      try {
        await API.patch(`/api/admin/users/${userId}`, { role: newRole });
        showToast(`User role updated to ${newRole}`, 'success');
        router.navigate('#/admin');
      } catch (err) {
        showToast(err.message, 'error');
      }
    });
  });
}
