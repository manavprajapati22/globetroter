import { API } from '../api.js';
import { State } from '../state.js';
import { showToast } from '../components/toast.js';
import { showModal } from '../components/modal.js';
import { renderEmptyState } from '../components/empty_state.js';

export async function renderMyTripsView() {
  let trips = [];
  try {
    trips = await API.get('/api/trips');
  } catch (err) {
    console.error('Error fetching trips:', err);
  }

  return `
    <div>
      <div class="section-header" style="margin-bottom: 24px;">
        <div>
          <h1 style="font-size: 1.8rem; font-weight: 800; letter-spacing: -0.02em;">My Trips</h1>
          <p style="color: var(--text-muted); font-size: 0.9rem;">Organize and manage your personal travel workspaces</p>
        </div>
        <a href="#/create-trip" class="btn btn-primary">
          <i class="fa-solid fa-plus"></i> Plan New Trip
        </a>
      </div>

      <!-- Filters & Search Toolbar -->
      <div style="display: flex; justify-content: space-between; align-items: center; gap: 16px; margin-bottom: 24px; flex-wrap: wrap;">
        <div style="display: flex; gap: 6px; background: var(--bg-surface); border: 1px solid var(--border-subtle); padding: 4px; border-radius: var(--radius-md);" id="trip-status-filters">
          <button class="btn btn-sm btn-subtle filter-tab active" data-status="all">All Trips</button>
          <button class="btn btn-sm btn-subtle filter-tab" data-status="planning">Planning</button>
          <button class="btn btn-sm btn-subtle filter-tab" data-status="upcoming">Upcoming</button>
          <button class="btn btn-sm btn-subtle filter-tab" data-status="completed">Completed</button>
        </div>

        <div style="position: relative; width: 280px;">
          <i class="fa-solid fa-magnifying-glass" style="position: absolute; left: 12px; top: 12px; color: var(--text-muted); font-size: 0.85rem;"></i>
          <input type="text" id="trips-search-input" class="form-input" placeholder="Search trips by name..." style="padding-left: 36px;">
        </div>
      </div>

      <!-- Trips Grid Container -->
      <div id="trips-grid-container">
        ${renderTripsGrid(trips)}
      </div>
    </div>
  `;
}

function renderTripsGrid(trips) {
  if (!trips || trips.length === 0) {
    return renderEmptyState({
      icon: 'fa-suitcase-rolling',
      title: 'No trips found',
      description: 'You have no trips matching this criteria. Create a new multi-city adventure to get started.',
      actionText: 'Plan New Trip',
      actionRoute: '#/create-trip'
    });
  }

  return `
    <div class="grid-3">
      ${trips.map(trip => `
        <div class="trip-card" data-trip-id="${trip.id}" data-trip-status="${trip.status}">
          <div class="trip-card-cover" style="position: relative; overflow: hidden; background: #0f172a;">
            <img src="${trip.cover_photo_url || '/static/images/banners/rajasthan.svg'}" alt="${trip.name}" style="width: 100%; height: 100%; object-fit: cover; display: block;" onerror="this.onerror=null; this.src='/static/images/banners/rajasthan.svg';">
            <div class="trip-card-cover-overlay"></div>
            <div class="trip-card-badges">
              <span class="badge badge-${trip.status}">${trip.status.toUpperCase()}</span>
              ${trip.is_shared ? '<span class="badge" style="background: rgba(0,0,0,0.7); color: #fff;"><i class="fa-solid fa-globe"></i> Public</span>' : ''}
            </div>
          </div>
          <div class="trip-card-body">
            <h3 class="trip-card-title">${trip.name}</h3>
            <div class="trip-card-dates">
              <i class="fa-regular fa-calendar"></i> ${trip.start_date} — ${trip.end_date}
            </div>
            <div class="trip-card-destinations">
              ${(trip.destinations || []).map(d => `<span class="dest-pill"><i class="fa-solid fa-location-dot"></i> ${d}</span>`).join('')}
            </div>
            <div class="trip-card-footer">
              <div class="trip-metric-item">
                <i class="fa-solid fa-wallet"></i>
                <span>${trip.currency === 'INR' || !trip.currency ? '₹' : '$'}${(trip.total_estimated_cost || 0).toLocaleString()}</span>
              </div>
              <div class="trip-card-actions">
                <a href="#/trips/${trip.id}/builder" class="btn btn-outline btn-sm" title="Edit Itinerary"><i class="fa-solid fa-pen-to-square"></i></a>
                <button class="btn btn-outline btn-sm delete-trip-btn" data-id="${trip.id}" data-name="${trip.name}" title="Delete Trip" style="color: var(--accent-rose);"><i class="fa-solid fa-trash-can"></i></button>
                <a href="#/trips/${trip.id}/builder" class="btn btn-primary btn-sm">Open</a>
              </div>
            </div>
          </div>
        </div>
      `).join('')}
    </div>
  `;
}

export function initMyTripsEvents(container, router) {
  // Filter tabs
  container.querySelectorAll('.filter-tab').forEach(tab => {
    tab.addEventListener('click', async () => {
      container.querySelectorAll('.filter-tab').forEach(t => t.classList.remove('active'));
      tab.classList.add('active');
      const status = tab.getAttribute('data-status');
      const search = container.querySelector('#trips-search-input').value.trim();

      const trips = await API.get('/api/trips', { status, search });
      container.querySelector('#trips-grid-container').innerHTML = renderTripsGrid(trips);
      bindDeleteButtons(container, router);
    });
  });

  // Search input debounced
  const searchInput = container.querySelector('#trips-search-input');
  let searchTimer;
  if (searchInput) {
    searchInput.addEventListener('input', () => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(async () => {
        const activeTab = container.querySelector('.filter-tab.active');
        const status = activeTab ? activeTab.getAttribute('data-status') : 'all';
        const search = searchInput.value.trim();

        const trips = await API.get('/api/trips', { status, search });
        container.querySelector('#trips-grid-container').innerHTML = renderTripsGrid(trips);
        bindDeleteButtons(container, router);
      }, 250);
    });
  }

  bindDeleteButtons(container, router);
}

function bindDeleteButtons(container, router) {
  container.querySelectorAll('.delete-trip-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      const tripId = btn.getAttribute('data-id');
      const tripName = btn.getAttribute('data-name');

      showModal({
        title: 'Delete Trip',
        contentHtml: `
          <p style="font-size: 0.95rem; color: var(--text-primary); margin-bottom: 12px;">
            Are you sure you want to delete <strong>${tripName}</strong>?
          </p>
          <p style="font-size: 0.85rem; color: var(--text-muted);">
            This will permanently remove all associated stops, scheduled activities, and budget expenses. This action cannot be undone.
          </p>
        `,
        footerHtml: `
          <button class="btn btn-outline close-modal-btn">Cancel</button>
          <button class="btn btn-danger" id="confirm-delete-trip-btn">Delete Permanently</button>
        `,
        onOpen: (modalEl, closeModal) => {
          modalEl.querySelector('#confirm-delete-trip-btn').addEventListener('click', async () => {
            try {
              await API.delete(`/api/trips/${tripId}`);
              showToast('Trip deleted successfully', 'success');
              closeModal();
              // Reload trips view
              const trips = await API.get('/api/trips');
              container.querySelector('#trips-grid-container').innerHTML = renderTripsGrid(trips);
              bindDeleteButtons(container, router);
            } catch (err) {
              showToast(err.message, 'error');
            }
          });
        }
      });
    });
  });
}
