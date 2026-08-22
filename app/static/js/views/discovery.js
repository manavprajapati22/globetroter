import { API } from '../api.js';
import { State } from '../state.js';
import { showToast } from '../components/toast.js';
import { showModal } from '../components/modal.js';
import { renderEmptyState } from '../components/empty_state.js';

export async function renderDiscoveryView(queryParams = {}) {
  let activeTab = queryParams.tab || 'cities';
  let cities = [];
  let activities = [];

  try {
    cities = await API.get('/api/cities');
    activities = await API.get('/api/activities');
  } catch (err) {
    console.error('Error loading discovery:', err);
  }

  return `
    <div>
      <div class="section-header" style="margin-bottom: 24px;">
        <div>
          <h1 style="font-size: 1.8rem; font-weight: 800; letter-spacing: -0.02em;">Destination & Activity Discovery</h1>
          <p style="color: var(--text-muted); font-size: 0.9rem;">Explore iconic world cities, culinary hot-spots, and curated excursions</p>
        </div>
        
        <!-- Toggle Tabs: Cities vs Activities -->
        <div style="display: flex; gap: 4px; background: var(--bg-surface); border: 1px solid var(--border-subtle); padding: 4px; border-radius: var(--radius-md);">
          <button class="btn btn-sm ${activeTab === 'cities' ? 'btn-primary' : 'btn-subtle'} disc-tab-btn" data-tab="cities">
            <i class="fa-solid fa-city"></i> Destination Cities (${cities.length})
          </button>
          <button class="btn btn-sm ${activeTab === 'activities' ? 'btn-primary' : 'btn-subtle'} disc-tab-btn" data-tab="activities">
            <i class="fa-solid fa-ticket"></i> Curated Activities (${activities.length})
          </button>
        </div>
      </div>

      <!-- Search & Filters Bar -->
      <div class="card" style="padding: 16px; margin-bottom: 28px;">
        <div style="display: flex; gap: 14px; align-items: center; flex-wrap: wrap;">
          <div style="position: relative; flex: 1; min-width: 240px;">
            <i class="fa-solid fa-magnifying-glass" style="position: absolute; left: 14px; top: 13px; color: var(--text-muted);"></i>
            <input type="text" id="disc-search-input" class="form-input" placeholder="Search by name, country, or keyword..." style="padding-left: 40px;">
          </div>

          <div id="city-filters-row" style="display: ${activeTab === 'cities' ? 'flex' : 'none'}; gap: 10px; flex-wrap: wrap;">
            <select id="filter-region" class="form-select" style="width: 140px;">
              <option value="">All Regions</option>
              <option value="Asia">Asia</option>
              <option value="Europe">Europe</option>
              <option value="North America">North America</option>
              <option value="Africa">Africa</option>
              <option value="Oceania">Oceania</option>
              <option value="South America">South America</option>
            </select>
            <select id="filter-cost" class="form-select" style="width: 130px;">
              <option value="">Cost Index</option>
              <option value="$">$ (Budget)</option>
              <option value="$$">$$ (Moderate)</option>
              <option value="$$$">$$$ (Upscale)</option>
              <option value="$$$$">$$$$ (Luxury)</option>
            </select>
          </div>

          <div id="activity-filters-row" style="display: ${activeTab === 'activities' ? 'flex' : 'none'}; gap: 10px; flex-wrap: wrap;">
            <select id="filter-act-category" class="form-select" style="width: 160px;">
              <option value="">All Categories</option>
              <option value="Sightseeing">Sightseeing</option>
              <option value="Food & Dining">Food & Dining</option>
              <option value="Adventure">Adventure</option>
              <option value="Culture">Culture</option>
              <option value="Nature">Nature</option>
              <option value="Relaxation">Relaxation</option>
            </select>
          </div>
        </div>
      </div>

      <!-- Discovery Results Grid -->
      <div id="discovery-results-container">
        ${activeTab === 'cities' ? renderCitiesGrid(cities) : renderActivitiesGrid(activities)}
      </div>
    </div>
  `;
}

function renderCitiesGrid(cities) {
  if (!cities || cities.length === 0) {
    return renderEmptyState({ icon: 'fa-compass', title: 'No cities matched', description: 'Try adjusting your search query or filters.' });
  }

  return `
    <div class="grid-3">
      ${cities.map(c => `
        <div class="card card-hoverable" style="padding: 0; overflow: hidden; display: flex; flex-direction: column;">
          <div style="height: 180px; width: 100%; background-image: url('${c.image_url || 'https://images.unsplash.com/photo-1503899036084-c55cdd92da26?auto=format&fit=crop&w=800&q=80'}'); background-size: cover; background-position: center; position: relative;">
            <div style="position: absolute; top: 12px; right: 12px; display: flex; gap: 6px;">
              <span style="background: rgba(0,0,0,0.6); color: #fff; padding: 3px 8px; border-radius: var(--radius-sm); font-size: 0.75rem; font-weight: 600;">
                ${c.cost_index}
              </span>
              <button class="icon-btn btn-save-dest" data-id="${c.id}" style="background: rgba(0,0,0,0.6); color: ${c.is_saved ? 'var(--accent-rose)' : '#fff'}; width: 26px; height: 26px;" title="Bookmark">
                <i class="fa-solid fa-heart"></i>
              </button>
            </div>
          </div>
          <div style="padding: 20px; display: flex; flex-direction: column; flex: 1;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 6px;">
              <h3 style="font-size: 1.2rem; font-weight: 700;">${c.name}</h3>
              <span style="font-size: 0.8rem; color: var(--text-muted);">${c.country}</span>
            </div>
            <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.5; margin-bottom: 16px; flex: 1;">
              ${c.description}
            </p>
            <div style="display: flex; justify-content: space-between; align-items: center; border-top: 1px solid var(--border-subtle); padding-top: 12px;">
              <span style="font-size: 0.8rem; color: var(--text-muted);"><i class="fa-solid fa-earth-americas"></i> ${c.region}</span>
              <button class="btn btn-primary btn-sm btn-add-city-to-trip" data-city-id="${c.id}" data-city-name="${c.name}">
                <i class="fa-solid fa-plus"></i> Add to Trip
              </button>
            </div>
          </div>
        </div>
      `).join('')}
    </div>
  `;
}

function renderActivitiesGrid(activities) {
  if (!activities || activities.length === 0) {
    return renderEmptyState({ icon: 'fa-ticket', title: 'No activities found', description: 'Try expanding your search or selecting a different category.' });
  }

  return `
    <div class="grid-3">
      ${activities.map(a => `
        <div class="card card-hoverable" style="padding: 0; overflow: hidden; display: flex; flex-direction: column;">
          <div style="height: 160px; width: 100%; background-image: url('${a.image_url || 'https://images.unsplash.com/photo-1508739773434-c26b3d09e071?auto=format&fit=crop&w=800&q=80'}'); background-size: cover; background-position: center; position: relative;">
            <span class="dest-pill" style="position: absolute; top: 12px; left: 12px; background: rgba(0,0,0,0.7); color: #fff;">
              ${a.category}
            </span>
          </div>
          <div style="padding: 18px; display: flex; flex-direction: column; flex: 1;">
            <div style="font-size: 0.75rem; color: var(--primary); font-weight: 700; text-transform: uppercase; margin-bottom: 4px;">
              <i class="fa-solid fa-location-dot"></i> ${a.city_name || 'City'}, ${a.country || ''}
            </div>
            <h3 style="font-size: 1.05rem; font-weight: 700; margin-bottom: 8px;">${a.name}</h3>
            <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.5; margin-bottom: 16px; flex: 1;">
              ${a.description || 'Curated travel activity.'}
            </p>
            <div style="display: flex; justify-content: space-between; align-items: center; border-top: 1px solid var(--border-subtle); padding-top: 12px;">
              <div>
                <span style="font-weight: 800; font-size: 1rem; color: var(--text-primary);">$${a.estimated_cost}</span>
                <span style="font-size: 0.75rem; color: var(--text-muted);"> • ${a.estimated_duration_minutes} min</span>
              </div>
              <button class="btn btn-outline btn-sm btn-schedule-activity" data-act-id="${a.id}" data-title="${a.name}" data-cost="${a.estimated_cost}">
                <i class="fa-solid fa-plus"></i> Add
              </button>
            </div>
          </div>
        </div>
      `).join('')}
    </div>
  `;
}

export function initDiscoveryEvents(container, router) {
  let currentTab = 'cities';

  const updateResults = async () => {
    const q = container.querySelector('#disc-search-input').value.trim();
    const region = container.querySelector('#filter-region').value;
    const cost_index = container.querySelector('#filter-cost').value;
    const category = container.querySelector('#filter-act-category').value;
    const resultsContainer = container.querySelector('#discovery-results-container');

    if (currentTab === 'cities') {
      const cities = await API.get('/api/cities', { q, region, cost_index });
      resultsContainer.innerHTML = renderCitiesGrid(cities);
    } else {
      const activities = await API.get('/api/activities', { q, type: category });
      resultsContainer.innerHTML = renderActivitiesGrid(activities);
    }
    bindActions(container, router);
  };

  // Tab switching
  container.querySelectorAll('.disc-tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      container.querySelectorAll('.disc-tab-btn').forEach(b => {
        b.classList.remove('btn-primary');
        b.classList.add('btn-subtle');
      });
      btn.classList.add('btn-primary');
      btn.classList.remove('btn-subtle');

      currentTab = btn.getAttribute('data-tab');
      container.querySelector('#city-filters-row').style.display = currentTab === 'cities' ? 'flex' : 'none';
      container.querySelector('#activity-filters-row').style.display = currentTab === 'activities' ? 'flex' : 'none';
      updateResults();
    });
  });

  // Filter changes
  container.querySelector('#disc-search-input').addEventListener('input', () => {
    clearTimeout(window.discTimer);
    window.discTimer = setTimeout(updateResults, 250);
  });
  container.querySelector('#filter-region').addEventListener('change', updateResults);
  container.querySelector('#filter-cost').addEventListener('change', updateResults);
  container.querySelector('#filter-act-category').addEventListener('change', updateResults);

  bindActions(container, router);
}

function bindActions(container, router) {
  // Bookmark Destination
  container.querySelectorAll('.btn-save-dest').forEach(btn => {
    btn.addEventListener('click', async (e) => {
      e.stopPropagation();
      const cityId = btn.getAttribute('data-id');
      if (!State.user) {
        showToast('Please log in to bookmark destinations', 'info');
        return;
      }
      try {
        const res = await API.post(`/api/me/saved-destinations/${cityId}`);
        btn.style.color = res.is_saved ? 'var(--accent-rose)' : '#fff';
        showToast(res.message, 'success');
      } catch (err) {
        showToast(err.message, 'error');
      }
    });
  });

  // Add City to Trip Modal
  container.querySelectorAll('.btn-add-city-to-trip').forEach(btn => {
    btn.addEventListener('click', async () => {
      const cityId = btn.getAttribute('data-city-id');
      const cityName = btn.getAttribute('data-city-name');

      if (!State.user) {
        showToast('Please log in to add destinations to your trips', 'info');
        return;
      }

      const trips = await API.get('/api/trips');
      if (trips.length === 0) {
        showToast('You do not have any trips yet. Create a trip first!', 'info');
        router.navigate('#/create-trip');
        return;
      }

      showModal({
        title: `Add ${cityName} to Trip`,
        contentHtml: `
          <form id="add-city-trip-form">
            <div class="form-group">
              <label class="form-label" for="select-target-trip">Select Target Trip</label>
              <select id="select-target-trip" class="form-select">
                ${trips.map(t => `<option value="${t.id}" data-start="${t.start_date}" data-end="${t.end_date}">${t.name} (${t.start_date} to ${t.end_date})</option>`).join('')}
              </select>
            </div>
            <div class="form-grid-2">
              <div class="form-group">
                <label class="form-label" for="add-city-start">Stop Start Date</label>
                <input type="date" id="add-city-start" class="form-input" value="${trips[0].start_date}" required>
              </div>
              <div class="form-group">
                <label class="form-label" for="add-city-end">Stop End Date</label>
                <input type="date" id="add-city-end" class="form-input" value="${trips[0].end_date}" required>
              </div>
            </div>
          </form>
        `,
        footerHtml: `
          <button class="btn btn-outline close-modal-btn">Cancel</button>
          <button class="btn btn-primary" id="confirm-add-city-trip-btn">Add to Itinerary</button>
        `,
        onOpen: (modalEl, closeModal) => {
          const tripSelect = modalEl.querySelector('#select-target-trip');
          tripSelect.addEventListener('change', () => {
            const opt = tripSelect.selectedOptions[0];
            modalEl.querySelector('#add-city-start').value = opt.getAttribute('data-start');
            modalEl.querySelector('#add-city-end').value = opt.getAttribute('data-end');
          });

          modalEl.querySelector('#confirm-add-city-trip-btn').addEventListener('click', async () => {
            const tripId = tripSelect.value;
            const start_date = modalEl.querySelector('#add-city-start').value;
            const end_date = modalEl.querySelector('#add-city-end').value;

            try {
              await API.post(`/api/trips/${tripId}/stops`, { city_id: cityId, start_date, end_date });
              showToast(`${cityName} added to your itinerary!`, 'success');
              closeModal();
              router.navigate(`#/trips/${tripId}/builder`);
            } catch (err) {
              showToast(err.message, 'error');
            }
          });
        }
      });
    });
  });
}
