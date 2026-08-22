import { API } from '../api.js';
import { State } from '../state.js';
import { showToast } from '../components/toast.js';
import { renderEmptyState } from '../components/empty_state.js';

export async function renderCommunityView() {
  let itineraries = [];
  try {
    itineraries = await API.get('/api/community/itineraries');
  } catch (err) {
    console.error('Error loading community itineraries:', err);
  }

  return `
    <div>
      <div class="section-header" style="margin-bottom: 24px;">
        <div>
          <h1 style="font-size: 1.8rem; font-weight: 800; letter-spacing: -0.02em;">Community Itineraries</h1>
          <p style="color: var(--text-muted); font-size: 0.9rem;">Browse and clone curated travel itineraries shared by fellow explorers worldwide</p>
        </div>
      </div>

      <!-- Search Bar -->
      <div class="card" style="padding: 16px; margin-bottom: 28px;">
        <div style="display: flex; gap: 14px; align-items: center; flex-wrap: wrap;">
          <div style="position: relative; flex: 1; min-width: 240px;">
            <i class="fa-solid fa-magnifying-glass" style="position: absolute; left: 14px; top: 13px; color: var(--text-muted);"></i>
            <input type="text" id="comm-search-input" class="form-input" placeholder="Search community itineraries by destination or title..." style="padding-left: 40px;">
          </div>
        </div>
      </div>

      <!-- Community Grid -->
      <div id="community-results-container">
        ${renderCommunityGrid(itineraries)}
      </div>
    </div>
  `;
}

function renderCommunityGrid(itineraries) {
  if (!itineraries || itineraries.length === 0) {
    return renderEmptyState({ icon: 'fa-globe', title: 'No community trips found', description: 'Be the first to share an itinerary with the global community!' });
  }

  return `
    <div class="grid-3">
      ${itineraries.map(trip => `
        <div class="trip-card">
          <div class="trip-card-cover" style="position: relative; overflow: hidden; background: #0f172a;">
            <img src="${trip.cover_photo_url || '/static/images/banners/kerala.svg'}" alt="${trip.name}" style="width: 100%; height: 100%; object-fit: cover; display: block;" onerror="this.onerror=null; this.src='/static/images/banners/kerala.svg';">
            <div class="trip-card-cover-overlay"></div>
            <div class="trip-card-badges">
              <span class="badge" style="background: rgba(0,0,0,0.6); color: #fff;"><i class="fa-solid fa-user"></i> ${trip.owner_name}</span>
              <span class="badge badge-upcoming">${trip.total_days} Days</span>
            </div>
          </div>
          <div class="trip-card-body">
            <h3 class="trip-card-title">${trip.name}</h3>
            <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.4; margin-bottom: 12px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;">
              ${trip.description || 'Public multi-city itinerary.'}
            </p>
            <div class="trip-card-destinations">
              ${(trip.destinations || []).map(d => `<span class="dest-pill"><i class="fa-solid fa-location-dot"></i> ${d}</span>`).join('')}
            </div>
            <div class="trip-card-footer">
              <div class="trip-metric-item">
                <i class="fa-solid fa-wallet"></i>
                <span>${trip.currency === 'INR' || !trip.currency ? '₹' : '$'}${(trip.total_estimated_cost || 0).toLocaleString()}</span>
              </div>
              <div class="trip-card-actions">
                <a href="#/share/${trip.share_token}" class="btn btn-outline btn-sm">View Plan</a>
                <button class="btn btn-primary btn-sm btn-copy-comm-trip" data-token="${trip.share_token}">
                  <i class="fa-solid fa-clone"></i> Copy
                </button>
              </div>
            </div>
          </div>
        </div>
      `).join('')}
    </div>
  `;
}

export function initCommunityEvents(container, router) {
  const searchInput = container.querySelector('#comm-search-input');
  if (searchInput) {
    searchInput.addEventListener('input', () => {
      clearTimeout(window.commTimer);
      window.commTimer = setTimeout(async () => {
        const q = searchInput.value.trim();
        const trips = await API.get('/api/community/itineraries', { q });
        container.querySelector('#community-results-container').innerHTML = renderCommunityGrid(trips);
        bindCopyButtons(container, router);
      }, 250);
    });
  }

  bindCopyButtons(container, router);
}

function bindCopyButtons(container, router) {
  container.querySelectorAll('.btn-copy-comm-trip').forEach(btn => {
    btn.addEventListener('click', async () => {
      const token = btn.getAttribute('data-token');
      if (!State.user) {
        showToast('Please log in to copy trips to your account', 'info');
        router.navigate('#/login');
        return;
      }

      btn.disabled = true;
      btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i>';

      try {
        const res = await API.post(`/api/public/itineraries/${token}/copy`);
        showToast('Trip cloned to your account!', 'success');
        router.navigate(`#/trips/${res.new_trip_id}/builder`);
      } catch (err) {
        showToast(err.message, 'error');
        btn.disabled = false;
        btn.innerHTML = '<i class="fa-solid fa-clone"></i> Copy';
      }
    });
  });
}
