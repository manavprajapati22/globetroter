import { API } from '../api.js';
import { State } from '../state.js';
import { showToast } from '../components/toast.js';
import { showModal } from '../components/modal.js';
import { renderEmptyState } from '../components/empty_state.js';

export async function renderDiscoveryView(queryParams = {}) {
  let activeTab = queryParams.tab || 'cities';
  const initialQuery = queryParams.q || queryParams.search || '';
  const initialCityId = queryParams.cityId || '';
  const initialState = queryParams.state || '';
  const initialRegion = queryParams.region || '';

  let cities = [];
  let activities = [];

  try {
    cities = await API.get('/api/cities', {
      q: initialQuery,
      state: initialState,
      region: initialRegion
    });
    activities = await API.get('/api/activities', {
      q: initialQuery,
      cityId: initialCityId
    });
  } catch (err) {
    console.error('Error loading discovery data:', err);
  }

  // Extract unique states & regions for dynamic filter dropdowns
  const availableStates = Array.from(new Set(cities.map(c => c.state).filter(Boolean))).sort();

  return `
    <div>
      <div class="section-header" style="margin-bottom: 20px;">
        <div>
          <h1 style="font-size: 1.8rem; font-weight: 800; letter-spacing: -0.02em;">India Destination & Activity Discovery</h1>
          <p style="color: var(--text-muted); font-size: 0.9rem;">Explore incredible Indian destinations, hill stations, royal heritage forts, and curated experiences</p>
        </div>
        
        <!-- Toggle Tabs: Destinations vs Activities -->
        <div style="display: flex; gap: 4px; background: var(--bg-surface); border: 1px solid var(--border-subtle); padding: 4px; border-radius: var(--radius-md);">
          <button class="btn btn-sm ${activeTab === 'cities' ? 'btn-primary' : 'btn-subtle'} disc-tab-btn" data-tab="cities" id="tab-cities-btn">
            <i class="fa-solid fa-map-location-dot"></i> Destinations (<span id="cities-count-badge">${cities.length}</span>)
          </button>
          <button class="btn btn-sm ${activeTab === 'activities' ? 'btn-primary' : 'btn-subtle'} disc-tab-btn" data-tab="activities" id="tab-activities-btn">
            <i class="fa-solid fa-ticket"></i> Curated Activities (<span id="activities-count-badge">${activities.length}</span>)
          </button>
        </div>
      </div>

      <!-- Search, Filter, Sort & Group By Control Bar -->
      <div class="card" style="padding: 20px; margin-bottom: 28px; box-shadow: var(--shadow-sm);">
        <div style="display: flex; flex-direction: column; gap: 14px;">
          <!-- Primary Search Bar -->
          <div style="position: relative; width: 100%;">
            <i class="fa-solid fa-magnifying-glass" style="position: absolute; left: 16px; top: 14px; color: var(--primary); font-size: 1rem;"></i>
            <input type="text" id="disc-search-input" class="form-input" placeholder="Search by destination name, city, state (e.g. Kerala, Rajasthan), or activity (e.g. Tea Plantation, Safari)..." value="${initialQuery}" style="padding-left: 44px; font-size: 0.95rem; height: 44px;">
            ${initialQuery ? `<button id="clear-search-btn" style="position: absolute; right: 12px; top: 12px; background: none; border: none; color: var(--text-muted); cursor: pointer;"><i class="fa-solid fa-xmark"></i></button>` : ''}
          </div>

          <!-- Filters, Sort, and Group By Row -->
          <div style="display: flex; gap: 10px; align-items: center; flex-wrap: wrap;">
            <!-- State Filter -->
            <div style="display: flex; align-items: center; gap: 6px;">
              <label for="filter-state" style="font-size: 0.8rem; font-weight: 700; color: var(--text-muted); white-space: nowrap;"><i class="fa-solid fa-map-pin"></i> State:</label>
              <select id="filter-state" class="form-select" style="min-width: 140px; font-size: 0.85rem;">
                <option value="">All States</option>
                ${availableStates.map(st => `<option value="${st}" ${initialState === st ? 'selected' : ''}>${st}</option>`).join('')}
              </select>
            </div>

            <!-- Region Filter -->
            <div style="display: flex; align-items: center; gap: 6px;">
              <label for="filter-region" style="font-size: 0.8rem; font-weight: 700; color: var(--text-muted); white-space: nowrap;"><i class="fa-solid fa-compass"></i> Region:</label>
              <select id="filter-region" class="form-select" style="min-width: 130px; font-size: 0.85rem;">
                <option value="">All Regions</option>
                <option value="North India" ${initialRegion === 'North India' ? 'selected' : ''}>North India</option>
                <option value="South India" ${initialRegion === 'South India' ? 'selected' : ''}>South India</option>
                <option value="West India" ${initialRegion === 'West India' ? 'selected' : ''}>West India</option>
                <option value="East India" ${initialRegion === 'East India' ? 'selected' : ''}>East India</option>
              </select>
            </div>

            <!-- Cost Index Filter -->
            <div style="display: flex; align-items: center; gap: 6px;">
              <label for="filter-cost" style="font-size: 0.8rem; font-weight: 700; color: var(--text-muted); white-space: nowrap;"><i class="fa-solid fa-wallet"></i> Budget:</label>
              <select id="filter-cost" class="form-select" style="min-width: 120px; font-size: 0.85rem;">
                <option value="">All Budgets</option>
                <option value="₹">₹ (Budget)</option>
                <option value="₹₹">₹₹ (Moderate)</option>
                <option value="₹₹₹">₹₹₹ (Upscale)</option>
                <option value="₹₹₹₹">₹₹₹₹ (Luxury)</option>
              </select>
            </div>

            <!-- Rating Filter -->
            <div style="display: flex; align-items: center; gap: 6px;">
              <label for="filter-rating" style="font-size: 0.8rem; font-weight: 700; color: var(--text-muted); white-space: nowrap;"><i class="fa-solid fa-star" style="color: var(--accent-amber);"></i> Rating:</label>
              <select id="filter-rating" class="form-select" style="min-width: 110px; font-size: 0.85rem;">
                <option value="">Any Rating</option>
                <option value="4.8">4.8+ Stars</option>
                <option value="4.7">4.7+ Stars</option>
                <option value="4.5">4.5+ Stars</option>
              </select>
            </div>

            <!-- Activity Category Filter (Shown on Activities Tab or general) -->
            <div id="activity-category-filter-wrap" style="display: ${activeTab === 'activities' ? 'flex' : 'none'}; align-items: center; gap: 6px;">
              <label for="filter-act-category" style="font-size: 0.8rem; font-weight: 700; color: var(--text-muted); white-space: nowrap;"><i class="fa-solid fa-tags"></i> Category:</label>
              <select id="filter-act-category" class="form-select" style="min-width: 140px; font-size: 0.85rem;">
                <option value="">All Categories</option>
                <option value="Nature">Nature</option>
                <option value="Culture">Culture</option>
                <option value="Sightseeing">Sightseeing</option>
                <option value="Adventure">Adventure</option>
                <option value="Relaxation">Relaxation</option>
                <option value="Food & Dining">Food & Dining</option>
              </select>
            </div>

            <div style="margin-left: auto; display: flex; gap: 10px; flex-wrap: wrap;">
              <!-- Sort Dropdown -->
              <div style="display: flex; align-items: center; gap: 6px;">
                <label for="sort-select" style="font-size: 0.8rem; font-weight: 700; color: var(--text-muted); white-space: nowrap;"><i class="fa-solid fa-arrow-down-short-wide"></i> Sort:</label>
                <select id="sort-select" class="form-select" style="min-width: 150px; font-size: 0.85rem;">
                  <option value="rating_desc">Rating: High → Low</option>
                  <option value="popularity_desc">Popularity Score</option>
                  <option value="name_asc">Name: A → Z</option>
                  <option value="budget_asc">Budget: Low → High</option>
                  <option value="budget_desc">Budget: High → Low</option>
                </select>
              </div>

              <!-- Group By Dropdown -->
              <div style="display: flex; align-items: center; gap: 6px;">
                <label for="group-by-select" style="font-size: 0.8rem; font-weight: 700; color: var(--text-muted); white-space: nowrap;"><i class="fa-solid fa-layer-group"></i> Group By:</label>
                <select id="group-by-select" class="form-select" style="min-width: 130px; font-size: 0.85rem;">
                  <option value="none">None (Grid)</option>
                  <option value="state">By State</option>
                  <option value="region">By Region</option>
                  <option value="cost_index">By Budget Level</option>
                </select>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Active Filters Indicator Bar -->
      <div id="active-filter-chips" style="display: flex; gap: 8px; margin-bottom: 18px; flex-wrap: wrap;"></div>

      <!-- Discovery Results Container -->
      <div id="discovery-results-container">
        ${activeTab === 'cities' ? renderCitiesGrid(cities, 'none') : renderActivitiesGrid(activities)}
      </div>
    </div>
  `;
}

export function renderCitiesGrid(cities, groupBy = 'none') {
  if (!cities || cities.length === 0) {
    return renderEmptyState({
      icon: 'fa-compass',
      title: 'No destinations match your search',
      description: 'Try adjusting your search keywords, clearing state filters, or lowering rating criteria.'
    });
  }

  if (groupBy !== 'none') {
    // Grouping logic
    const groups = {};
    cities.forEach(c => {
      let key = 'Other';
      if (groupBy === 'state') key = c.state || 'Other State';
      else if (groupBy === 'region') key = c.region || 'Other Region';
      else if (groupBy === 'cost_index') key = `Budget Level: ${c.cost_index}`;
      
      if (!groups[key]) groups[key] = [];
      groups[key].push(c);
    });

    return Object.entries(groups).map(([groupTitle, groupCities]) => `
      <div style="margin-bottom: 32px;">
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 16px; border-bottom: 2px solid var(--border-subtle); padding-bottom: 8px;">
          <h3 style="font-size: 1.25rem; font-weight: 800; color: var(--text-primary);">${groupTitle}</h3>
          <span class="badge" style="background: var(--bg-subtle); color: var(--text-secondary);">${groupCities.length} Places</span>
        </div>
        <div class="grid-3">
          ${groupCities.map(c => renderCityCard(c)).join('')}
        </div>
      </div>
    `).join('');
  }

  return `
    <div class="grid-3">
      ${cities.map(c => renderCityCard(c)).join('')}
    </div>
  `;
}

function renderCityCard(c) {
  const imageUrl = c.image_url || `/static/images/destinations/${c.name.toLowerCase().replace(/\s+/g, '_')}.svg`;
  
  return `
    <div class="card card-hoverable dest-card" data-id="${c.id}" data-name="${c.name}" style="padding: 0; overflow: hidden; display: flex; flex-direction: column; cursor: pointer;">
      <div style="height: 190px; width: 100%; position: relative; overflow: hidden; background: #0f172a;">
        <img src="${imageUrl}" alt="${c.name}" style="width: 100%; height: 100%; object-fit: cover; display: block;" onerror="this.onerror=null; this.src='/static/images/destinations/munnar.svg';">
        <div style="position: absolute; inset: 0; background: linear-gradient(180deg, rgba(0,0,0,0.05) 0%, rgba(0,0,0,0.2) 60%, rgba(0,0,0,0.75) 100%); pointer-events: none;"></div>
        
        <!-- Top Badges & Bookmark -->
        <div style="position: absolute; top: 12px; right: 12px; display: flex; gap: 6px; z-index: 2;">
          <span style="background: rgba(0,0,0,0.75); color: #fff; padding: 3px 8px; border-radius: var(--radius-sm); font-size: 0.75rem; font-weight: 700;">
            ${c.cost_index}
          </span>
          <span style="background: rgba(0,0,0,0.75); color: var(--accent-amber); padding: 3px 8px; border-radius: var(--radius-sm); font-size: 0.75rem; font-weight: 700;">
            <i class="fa-solid fa-star"></i> ${c.rating || 4.8}
          </span>
          <button class="icon-btn btn-save-dest" data-id="${c.id}" style="background: rgba(0,0,0,0.75); color: ${c.is_saved ? 'var(--accent-rose)' : '#fff'}; width: 26px; height: 26px;" title="Bookmark">
            <i class="fa-solid fa-heart"></i>
          </button>
        </div>
        <div style="position: absolute; bottom: 10px; left: 12px; background: rgba(0,0,0,0.8); color: #fff; padding: 3px 8px; border-radius: var(--radius-sm); font-size: 0.75rem; font-weight: 600; z-index: 2;">
          <i class="fa-solid fa-location-dot"></i> ${c.state || c.country}
        </div>
      </div>

      <div style="padding: 18px; display: flex; flex-direction: column; flex: 1;">
        <div style="display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 6px;">
          <h3 style="font-size: 1.2rem; font-weight: 800;">${c.name}</h3>
          <span style="font-size: 0.8rem; color: var(--text-muted);">${c.region || ''}</span>
        </div>
        <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.5; margin-bottom: 12px; flex: 1;">
          ${c.description}
        </p>

        <div style="background: var(--bg-subtle); padding: 8px 10px; border-radius: var(--radius-sm); font-size: 0.75rem; margin-bottom: 14px; display: flex; justify-content: space-between;">
          <span><strong>Best Time:</strong> ${c.best_time || 'Oct – Mar'}</span>
          <span><strong>Avg Budget:</strong> ${c.average_budget || '₹3,500/day'}</span>
        </div>

        <div style="display: flex; justify-content: space-between; align-items: center; border-top: 1px solid var(--border-subtle); padding-top: 12px;">
          <button class="btn btn-outline btn-sm btn-view-city-details" data-id="${c.id}" data-name="${c.name}">
            <i class="fa-solid fa-circle-info"></i> View Details
          </button>
          <button class="btn btn-primary btn-sm btn-add-city-to-trip" data-city-id="${c.id}" data-city-name="${c.name}">
            <i class="fa-solid fa-plus"></i> Add to Trip
          </button>
        </div>
      </div>
    </div>
  `;
}

export function renderActivitiesGrid(activities) {
  if (!activities || activities.length === 0) {
    return renderEmptyState({
      icon: 'fa-ticket',
      title: 'No activities found',
      description: 'Try searching for experiences like "Tea Plantation", "Boat Cruise", "Safari", or "Amber Fort".'
    });
  }

  return `
    <div class="grid-3">
      ${activities.map(a => {
        const imageUrl = a.image_url || '/static/images/activities/tea_plantation.svg';
        return `
          <div class="card card-hoverable" style="padding: 0; overflow: hidden; display: flex; flex-direction: column;">
            <div style="height: 170px; width: 100%; position: relative; overflow: hidden; background: #0f172a;">
              <img src="${imageUrl}" alt="${a.name}" style="width: 100%; height: 100%; object-fit: cover; display: block;" onerror="this.onerror=null; this.src='/static/images/activities/tea_plantation.svg';">
              <div style="position: absolute; inset: 0; background: linear-gradient(180deg, rgba(0,0,0,0.05) 0%, rgba(0,0,0,0.2) 60%, rgba(0,0,0,0.75) 100%); pointer-events: none;"></div>
              
              <span class="dest-pill" style="position: absolute; top: 12px; left: 12px; background: rgba(0,0,0,0.8); color: #fff; font-weight: 700; z-index: 2;">
                ${a.category}
              </span>
              <span style="position: absolute; top: 12px; right: 12px; background: rgba(0,0,0,0.8); color: #fff; padding: 2px 8px; border-radius: var(--radius-sm); font-size: 0.75rem; z-index: 2;">
                <i class="fa-regular fa-clock"></i> ${a.estimated_duration_minutes} min
              </span>
            </div>
            <div style="padding: 18px; display: flex; flex-direction: column; flex: 1;">
              <div style="font-size: 0.75rem; color: var(--primary); font-weight: 700; text-transform: uppercase; margin-bottom: 4px;">
                <i class="fa-solid fa-location-dot"></i> ${a.city_name || 'Destination'}
              </div>
              <h3 style="font-size: 1.05rem; font-weight: 700; margin-bottom: 8px;">${a.name}</h3>
              <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.5; margin-bottom: 16px; flex: 1;">
                ${a.description || 'Curated Indian travel experience.'}
              </p>
              <div style="display: flex; justify-content: space-between; align-items: center; border-top: 1px solid var(--border-subtle); padding-top: 12px;">
                <div>
                  <span style="font-weight: 800; font-size: 1.1rem; color: var(--text-primary);">${a.estimated_cost > 0 ? (a.currency === 'INR' ? '₹' : '$') + a.estimated_cost : 'Free'}</span>
                </div>
                <button class="btn btn-primary btn-sm btn-schedule-activity" data-act-id="${a.id}" data-title="${a.name}" data-cost="${a.estimated_cost}" data-city-id="${a.city_id}">
                  <i class="fa-solid fa-plus"></i> Add to Trip
                </button>
              </div>
            </div>
          </div>
        `;
      }).join('')}
    </div>
  `;
}

export function initDiscoveryEvents(container, router) {
  let currentTab = 'cities';

  const updateResults = async () => {
    const q = container.querySelector('#disc-search-input').value.trim();
    const state = container.querySelector('#filter-state').value;
    const region = container.querySelector('#filter-region').value;
    const cost_index = container.querySelector('#filter-cost').value;
    const min_rating = parseFloat(container.querySelector('#filter-rating').value) || null;
    const category = container.querySelector('#filter-act-category').value;
    const sort_by = container.querySelector('#sort-select').value;
    const group_by = container.querySelector('#group-by-select').value;
    const resultsContainer = container.querySelector('#discovery-results-container');

    resultsContainer.innerHTML = `<div style="text-align: center; padding: 40px; color: var(--text-muted);"><i class="fa-solid fa-spinner fa-spin fa-2x"></i></div>`;

    try {
      if (currentTab === 'cities') {
        const cities = await API.get('/api/cities', { q, state, region, cost_index, min_rating, sort_by });
        resultsContainer.innerHTML = renderCitiesGrid(cities, group_by);
        const countBadge = container.querySelector('#cities-count-badge');
        if (countBadge) countBadge.innerText = cities.length;
      } else {
        const activities = await API.get('/api/activities', { q, type: category });
        resultsContainer.innerHTML = renderActivitiesGrid(activities);
        const countBadge = container.querySelector('#activities-count-badge');
        if (countBadge) countBadge.innerText = activities.length;
      }
    } catch (err) {
      console.error('Search error:', err);
      resultsContainer.innerHTML = renderEmptyState({ icon: 'fa-triangle-exclamation', title: 'Error loading results', description: err.message });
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
      const actFilterWrap = container.querySelector('#activity-category-filter-wrap');
      if (actFilterWrap) actFilterWrap.style.display = currentTab === 'activities' ? 'flex' : 'none';
      updateResults();
    });
  });

  // Search input debounced
  const searchInput = container.querySelector('#disc-search-input');
  let searchTimer;
  if (searchInput) {
    searchInput.addEventListener('input', () => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(updateResults, 150);
    });
  }

  const clearBtn = container.querySelector('#clear-search-btn');
  if (clearBtn) {
    clearBtn.addEventListener('click', () => {
      searchInput.value = '';
      clearBtn.remove();
      updateResults();
    });
  }

  // Filter change listeners
  container.querySelector('#filter-state').addEventListener('change', updateResults);
  container.querySelector('#filter-region').addEventListener('change', updateResults);
  container.querySelector('#filter-cost').addEventListener('change', updateResults);
  container.querySelector('#filter-rating').addEventListener('change', updateResults);
  container.querySelector('#filter-act-category').addEventListener('change', updateResults);
  container.querySelector('#sort-select').addEventListener('change', updateResults);
  container.querySelector('#group-by-select').addEventListener('change', updateResults);

  bindActions(container, router);
}

function bindActions(container, router) {
  // Bookmark / Save Destination
  container.querySelectorAll('.btn-save-dest').forEach(btn => {
    btn.onclick = async (e) => {
      e.stopPropagation();
      const cityId = btn.getAttribute('data-id');
      if (!State.user) {
        showToast('Please log in to bookmark destinations', 'info');
        router.navigate('#/login');
        return;
      }
      try {
        const res = await API.post(`/api/me/saved-destinations/${cityId}`);
        btn.style.color = res.is_saved ? 'var(--accent-rose)' : '#fff';
        showToast(res.message, 'success');
      } catch (err) {
        showToast(err.message, 'error');
      }
    };
  });

  // View Destination Details Modal
  container.querySelectorAll('.btn-view-city-details, .dest-card').forEach(el => {
    el.onclick = async (e) => {
      if (e.target.closest('.btn-save-dest') || e.target.closest('.btn-add-city-to-trip')) {
        return; // Don't trigger if clicked save or add to trip directly
      }

      const cityId = el.getAttribute('data-id');
      if (!cityId) return;

      try {
        const city = await API.get(`/api/cities/${cityId}`);
        const activities = await API.get('/api/activities', { cityId });

        showModal({
          title: `${city.name} — ${city.state || city.country}`,
          contentHtml: `
            <div>
              <div style="height: 200px; border-radius: var(--radius-md); position: relative; overflow: hidden; margin-bottom: 20px; background: #0f172a;">
                <img src="${city.image_url || '/static/images/destinations/munnar.svg'}" alt="${city.name}" style="width: 100%; height: 100%; object-fit: cover; display: block;" onerror="this.onerror=null; this.src='/static/images/destinations/munnar.svg';">
                <div style="position: absolute; inset: 0; background: linear-gradient(180deg, rgba(0,0,0,0.1) 0%, rgba(0,0,0,0.4) 60%, rgba(0,0,0,0.85) 100%); pointer-events: none;"></div>
                <div style="position: absolute; bottom: 12px; left: 16px; background: rgba(0,0,0,0.75); color: #fff; padding: 4px 12px; border-radius: var(--radius-sm); font-size: 0.85rem; font-weight: 700; z-index: 2;">
                  <i class="fa-solid fa-star" style="color: var(--accent-amber);"></i> ${city.rating || 4.8} / 5.0 • Cost: ${city.cost_index}
                </div>
              </div>

              <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 18px; text-align: center;">
                <div style="background: var(--bg-subtle); padding: 10px; border-radius: var(--radius-sm);">
                  <div style="font-size: 0.75rem; color: var(--text-muted); font-weight: 700;">REGION</div>
                  <div style="font-weight: 700; font-size: 0.9rem;">${city.region || 'India'}</div>
                </div>
                <div style="background: var(--bg-subtle); padding: 10px; border-radius: var(--radius-sm);">
                  <div style="font-size: 0.75rem; color: var(--text-muted); font-weight: 700;">BEST TIME</div>
                  <div style="font-weight: 700; font-size: 0.9rem;">${city.best_time || 'Oct – Mar'}</div>
                </div>
                <div style="background: var(--bg-subtle); padding: 10px; border-radius: var(--radius-sm);">
                  <div style="font-size: 0.75rem; color: var(--text-muted); font-weight: 700;">AVG BUDGET</div>
                  <div style="font-weight: 700; font-size: 0.9rem;">${city.average_budget || '₹3,500/day'}</div>
                </div>
              </div>

              <p style="font-size: 0.9rem; color: var(--text-secondary); line-height: 1.6; margin-bottom: 24px;">
                ${city.description}
              </p>

              <h4 style="font-size: 1.1rem; font-weight: 800; margin-bottom: 12px;">Top Curated Activities in ${city.name} (${activities.length})</h4>
              <div style="display: flex; flex-direction: column; gap: 10px; max-height: 240px; overflow-y: auto;">
                ${activities.length === 0 ? '<div style="color: var(--text-muted); font-size: 0.85rem;">No activities listed yet.</div>' : activities.map(act => `
                  <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px 14px; background: var(--bg-subtle); border-radius: var(--radius-md);">
                    <div>
                      <div style="font-weight: 700; font-size: 0.9rem;">${act.name}</div>
                      <div style="font-size: 0.75rem; color: var(--text-muted);"><span class="dest-pill">${act.category}</span> • ${act.estimated_duration_minutes} mins</div>
                    </div>
                    <div style="font-weight: 800; font-size: 0.95rem; color: var(--primary);">
                      ${act.estimated_cost > 0 ? (act.currency === 'INR' ? '₹' : '$') + act.estimated_cost : 'Free'}
                    </div>
                  </div>
                `).join('')}
              </div>
            </div>
          `,
          footerHtml: `
            <button class="btn btn-outline close-modal-btn">Close</button>
            <button class="btn btn-primary" id="modal-details-add-trip-btn"><i class="fa-solid fa-plus"></i> Add ${city.name} to Trip</button>
          `,
          onOpen: (modalEl, closeModal) => {
            modalEl.querySelector('#modal-details-add-trip-btn').onclick = () => {
              closeModal();
              openAddCityToTripModal(city.id, city.name, router);
            };
          }
        });
      } catch (err) {
        showToast(err.message, 'error');
      }
    };
  });

  // Add City to Trip Button Action
  container.querySelectorAll('.btn-add-city-to-trip').forEach(btn => {
    btn.onclick = (e) => {
      e.stopPropagation();
      const cityId = btn.getAttribute('data-city-id');
      const cityName = btn.getAttribute('data-city-name');
      openAddCityToTripModal(cityId, cityName, router);
    };
  });

  // Add Activity to Trip Button Action
  container.querySelectorAll('.btn-schedule-activity').forEach(btn => {
    btn.onclick = async (e) => {
      e.stopPropagation();
      const actId = btn.getAttribute('data-act-id');
      const actTitle = btn.getAttribute('data-title');
      const cost = parseFloat(btn.getAttribute('data-cost')) || 0.0;
      const cityId = btn.getAttribute('data-city-id');

      if (!State.user) {
        showToast('Please log in to add activities to your trip', 'info');
        router.navigate('#/login');
        return;
      }

      const trips = await API.get('/api/trips');
      if (trips.length === 0) {
        showToast('You do not have any trips yet. Create a trip first!', 'info');
        router.navigate('#/create-trip');
        return;
      }

      // Fetch stops for first trip
      const firstTripDetail = await API.get(`/api/trips/${trips[0].id}`);
      const stops = firstTripDetail.stops || [];

      showModal({
        title: `Add "${actTitle}" to Itinerary`,
        contentHtml: `
          <form id="schedule-act-form">
            <div class="form-group">
              <label class="form-label" for="act-target-trip">Select Target Trip</label>
              <select id="act-target-trip" class="form-select">
                ${trips.map(t => `<option value="${t.id}">${t.name} (${t.start_date} to ${t.end_date})</option>`).join('')}
              </select>
            </div>
            <div class="form-group">
              <label class="form-label" for="act-target-stop">Select Stop</label>
              <select id="act-target-stop" class="form-select">
                ${stops.length === 0 ? '<option value="">No stops in this trip yet</option>' : stops.map(s => `<option value="${s.id}" data-start="${s.start_date}" data-end="${s.end_date}">${s.city ? s.city.name : 'Stop'} (${s.start_date} to ${s.end_date})</option>`).join('')}
              </select>
            </div>
            <div class="form-grid-2">
              <div class="form-group">
                <label class="form-label" for="act-target-date">Scheduled Date</label>
                <input type="date" id="act-target-date" class="form-input" value="${stops.length > 0 ? stops[0].start_date : trips[0].start_date}" required>
              </div>
              <div class="form-group">
                <label class="form-label" for="act-target-time">Time</label>
                <input type="time" id="act-target-time" class="form-input" value="10:00">
              </div>
            </div>
          </form>
        `,
        footerHtml: `
          <button class="btn btn-outline close-modal-btn">Cancel</button>
          <button class="btn btn-primary" id="confirm-schedule-act-btn">Add Activity</button>
        `,
        onOpen: (modalEl, closeModal) => {
          const tripSelect = modalEl.querySelector('#act-target-trip');
          const stopSelect = modalEl.querySelector('#act-target-stop');

          tripSelect.onchange = async () => {
            const tDetail = await API.get(`/api/trips/${tripSelect.value}`);
            const tStops = tDetail.stops || [];
            stopSelect.innerHTML = tStops.length === 0 ? '<option value="">No stops in this trip</option>' : tStops.map(s => `<option value="${s.id}" data-start="${s.start_date}" data-end="${s.end_date}">${s.city ? s.city.name : 'Stop'} (${s.start_date} to ${s.end_date})</option>`).join('');
            if (tStops.length > 0) {
              modalEl.querySelector('#act-target-date').value = tStops[0].start_date;
            }
          };

          modalEl.querySelector('#confirm-schedule-act-btn').onclick = async () => {
            const stopId = stopSelect.value;
            const tripId = tripSelect.value;
            const date = modalEl.querySelector('#act-target-date').value;
            const start_time = modalEl.querySelector('#act-target-time').value || '10:00';

            if (!stopId) {
              showToast('Please add a destination stop to this trip first!', 'error');
              return;
            }

            try {
              await API.post(`/api/stops/${stopId}/activities`, {
                title: actTitle,
                category: 'Sightseeing',
                date,
                start_time,
                estimated_cost: cost,
                activity_id: actId
              });
              showToast(`"${actTitle}" added to your trip!`, 'success');
              closeModal();
              router.navigate(`#/trips/${tripId}/builder`);
            } catch (err) {
              showToast(err.message, 'error');
            }
          };
        }
      });
    };
  });
}

async function openAddCityToTripModal(cityId, cityName, router) {
  if (!State.user) {
    showToast('Please log in to add destinations to your trips', 'info');
    router.navigate('#/login');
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
            <label class="form-label" for="add-city-start">Stop Arrival Date</label>
            <input type="date" id="add-city-start" class="form-input" value="${trips[0].start_date}" required>
          </div>
          <div class="form-group">
            <label class="form-label" for="add-city-end">Stop Departure Date</label>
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
}
