import { API } from '../api.js';
import { State } from '../state.js';
import { showToast } from '../components/toast.js';
import { renderEmptyState } from '../components/empty_state.js';

export async function renderPublicShareView(shareToken) {
  let trip = null;
  try {
    trip = await API.get(`/api/public/itineraries/${shareToken}`);
  } catch (err) {
    console.error('Error loading public itinerary:', err);
    return `<div class="card">${renderEmptyState({ icon: 'fa-lock', title: 'Itinerary Not Accessible', description: 'This public itinerary link may have been revoked by the owner or does not exist.', actionText: 'Explore Community Trips', actionRoute: '#/community' })}</div>`;
  }

  return `
    <div style="max-width: 1000px; margin: 20px auto;">
      <!-- Hero Cover & Read-Only Banner -->
      <div class="card" style="padding: 0; overflow: hidden; margin-bottom: 24px;">
        <div style="height: 260px; background-image: url('${trip.cover_photo_url || '/static/images/banners/rajasthan.svg'}'); background-size: cover; background-position: center; position: relative;">
          <div style="position: absolute; inset: 0; background: linear-gradient(to top, rgba(0,0,0,0.8) 0%, transparent 60%);"></div>
          <div style="position: absolute; bottom: 24px; left: 28px; right: 28px; color: #fff; display: flex; justify-content: space-between; align-items: flex-end; flex-wrap: gap: 16px;">
            <div>
              <span class="badge" style="background: rgba(255,255,255,0.2); backdrop-filter: blur(8px); color: #fff; margin-bottom: 8px;">
                <i class="fa-solid fa-globe"></i> Read-Only Public Itinerary
              </span>
              <h1 style="font-size: 2rem; font-weight: 800; letter-spacing: -0.02em;">${trip.name}</h1>
              <div style="font-size: 0.9rem; color: #cbd5e1; margin-top: 4px;">
                Curated by <strong>${trip.owner_name}</strong> • ${trip.total_days} Days (${trip.start_date} to ${trip.end_date})
              </div>
            </div>

            <button class="btn btn-primary btn-lg" id="btn-copy-public-trip" data-token="${shareToken}">
              <i class="fa-solid fa-clone"></i> Copy Trip to My Account
            </button>
          </div>
        </div>
      </div>

      <!-- Quick Summary Overview -->
      <div class="budget-kpi-grid" style="margin-bottom: 28px;">
        <div class="metric-card">
          <span class="metric-label">Destinations</span>
          <span class="metric-value">${trip.stops_count} Cities</span>
          <span class="metric-subtext">${trip.destinations.join(' → ')}</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">Total Activities</span>
          <span class="metric-value">${trip.activities_count}</span>
          <span class="metric-subtext">Planned experiences</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">Estimated Budget</span>
          <span class="metric-value">${trip.currency === 'INR' ? '₹' : '$'}${trip.budget_summary?.total_estimated_cost?.toLocaleString() || 0}</span>
          <span class="metric-subtext">Avg ${trip.currency === 'INR' ? '₹' : '$'}${trip.budget_summary?.average_per_day || 0} / day</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">Shareable Link</span>
          <button class="btn btn-outline btn-sm" id="btn-copy-public-link" style="margin-top: 6px;">
            <i class="fa-solid fa-copy"></i> Copy Link
          </button>
        </div>
      </div>

      <!-- Stops & Day Schedules -->
      <h2 class="section-title" style="margin-bottom: 18px;">Destination Route & Scheduled Activities</h2>
      <div style="display: flex; flex-direction: column; gap: 20px;">
        ${trip.stops.map((stop, idx) => `
          <div class="card" style="padding: 24px;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; border-bottom: 1px solid var(--border-subtle); padding-bottom: 12px;">
              <div style="display: flex; align-items: center; gap: 12px;">
                <div class="stop-number">${idx + 1}</div>
                <div>
                  <h3 style="font-size: 1.2rem; font-weight: 700;">${stop.city_name}, ${stop.country}</h3>
                  <div style="font-size: 0.8rem; color: var(--text-muted);">${stop.notes || 'Destination stop'}</div>
                </div>
              </div>
              <span class="stop-dates-badge"><i class="fa-regular fa-calendar"></i> ${stop.start_date} to ${stop.end_date}</span>
            </div>

            <div style="display: flex; flex-direction: column; gap: 10px;">
              ${(stop.activities || []).map(act => `
                <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px 14px; background: var(--bg-subtle); border-radius: var(--radius-md);">
                  <div>
                    <div style="font-weight: 600; font-size: 0.9rem;">${act.title}</div>
                    <div style="font-size: 0.75rem; color: var(--text-muted);">
                      <i class="fa-regular fa-calendar"></i> ${act.date} ${act.start_time ? '• ' + act.start_time : ''} • <span class="dest-pill">${act.category}</span>
                    </div>
                  </div>
                  <span style="font-weight: 700; font-size: 0.85rem;">${act.estimated_cost > 0 ? '$' + act.estimated_cost.toFixed(2) : 'Free'}</span>
                </div>
              `).join('')}
            </div>
          </div>
        `).join('')}
      </div>
    </div>
  `;
}

export function initPublicShareEvents(container, shareToken, router) {
  const copyBtn = container.querySelector('#btn-copy-public-trip');
  if (copyBtn) {
    copyBtn.addEventListener('click', async () => {
      if (!State.user) {
        showToast('Please log in or create an account to copy this trip', 'info');
        router.navigate('#/login');
        return;
      }

      copyBtn.disabled = true;
      copyBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Copying Trip...';

      try {
        const res = await API.post(`/api/public/itineraries/${shareToken}/copy`);
        showToast('Trip cloned to your account!', 'success');
        router.navigate(`#/trips/${res.new_trip_id}/builder`);
      } catch (err) {
        showToast(err.message, 'error');
        copyBtn.disabled = false;
        copyBtn.innerHTML = '<i class="fa-solid fa-clone"></i> Copy Trip to My Account';
      }
    });
  }

  const linkBtn = container.querySelector('#btn-copy-public-link');
  if (linkBtn) {
    linkBtn.addEventListener('click', () => {
      navigator.clipboard.writeText(window.location.href);
      showToast('Public link copied to clipboard!', 'success');
    });
  }
}
