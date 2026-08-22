import { API } from '../api.js';
import { State } from '../state.js';
import { showToast } from '../components/toast.js';
import { showModal } from '../components/modal.js';
import { renderEmptyState } from '../components/empty_state.js';

export async function renderBuilderView(tripId) {
  let trip = null;
  let allCities = [];

  try {
    trip = await API.get(`/api/trips/${tripId}`);
    allCities = await API.get('/api/cities');
    State.setActiveTrip(trip);
  } catch (err) {
    console.error('Error loading trip in builder:', err);
    return `<div class="card">${renderEmptyState({ icon: 'fa-triangle-exclamation', title: 'Trip Not Found', description: 'This trip does not exist or you do not have permission to edit it.', actionText: 'Back to My Trips', actionRoute: '#/trips' })}</div>`;
  }

  return `
    <div>
      <!-- Trip Header Details & Quick Stats -->
      <div class="card" style="margin-bottom: 24px; padding: 24px;">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 20px; flex-wrap: wrap;">
          <div>
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 6px;">
              <h1 style="font-size: 1.6rem; font-weight: 800; letter-spacing: -0.02em;">${trip.name}</h1>
              <span class="badge badge-${trip.status}">${trip.status.toUpperCase()}</span>
              ${trip.is_shared ? `<span class="badge" style="background: var(--accent-emerald-light); color: var(--accent-emerald);"><i class="fa-solid fa-globe"></i> Publicly Shared</span>` : ''}
            </div>
            <p style="color: var(--text-secondary); font-size: 0.9rem; max-width: 700px; margin-bottom: 12px;">
              ${trip.description || 'No description provided.'}
            </p>
            <div style="display: flex; gap: 16px; font-size: 0.85rem; color: var(--text-muted); flex-wrap: wrap;">
              <span><i class="fa-regular fa-calendar"></i> <strong>${trip.start_date}</strong> to <strong>${trip.end_date}</strong></span>
              <span><i class="fa-solid fa-map-pin"></i> <strong>${trip.stops.length}</strong> Destinations</span>
              <span><i class="fa-solid fa-wallet"></i> Currency: <strong>${trip.currency}</strong></span>
              ${trip.budget_threshold ? `<span><i class="fa-solid fa-bullseye"></i> Target: <strong>$${trip.budget_threshold.toLocaleString()}</strong></span>` : ''}
            </div>
          </div>

          <div style="display: flex; gap: 10px; align-items: center;">
            <button class="btn btn-outline btn-sm" id="builder-share-btn">
              <i class="fa-solid fa-share-nodes"></i> Share Itinerary
            </button>
            <a href="#/trips/${trip.id}/budget" class="btn btn-outline btn-sm">
              <i class="fa-solid fa-chart-pie"></i> View Budget
            </a>
            <button class="btn btn-primary btn-sm" id="btn-add-stop-top">
              <i class="fa-solid fa-plus"></i> Add Destination
            </button>
          </div>
        </div>
      </div>

      <!-- Split-Pane Workspace -->
      <div class="builder-workspace">
        <!-- Left: Stops & Activities Timeline -->
        <div class="builder-main">
          <div style="display: flex; justify-content: space-between; align-items: center;">
            <h2 class="section-title">Trip Route & Destinations</h2>
            <span style="font-size: 0.8rem; color: var(--text-muted);">Drag or use arrow buttons to reorder</span>
          </div>

          <div class="stop-timeline-container" id="stops-container">
            ${trip.stops.length === 0 ? renderEmptyState({
              icon: 'fa-map-location-dot',
              title: 'No stops added yet',
              description: 'Add your first destination city to start scheduling daily activities and expenses.',
              actionText: 'Add First Stop',
              actionCallback: true
            }) : trip.stops.map((stop, idx) => renderStopCard(stop, idx, trip.stops.length, trip.currency)).join('')}
          </div>

          <!-- Bottom Add Stop Trigger -->
          <div class="add-stop-zone" id="btn-add-stop-bottom">
            <i class="fa-solid fa-plus-circle" style="font-size: 1.5rem; margin-bottom: 6px;"></i>
            <div style="font-weight: 700; font-size: 1rem;">Add Another Destination / Stop</div>
            <div style="font-size: 0.8rem; color: var(--text-muted);">Add multi-city segments inside your overall trip window (${trip.start_date} to ${trip.end_date})</div>
          </div>
        </div>

        <!-- Right: Live Discovery Drawer / Suggested Activities -->
        <div class="builder-sidebar">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
            <h3 style="font-size: 1.1rem; font-weight: 700;"><i class="fa-solid fa-wand-magic-sparkles" style="color: var(--primary);"></i> Quick Discovery</h3>
          </div>
          <p style="font-size: 0.8rem; color: var(--text-muted); margin-bottom: 14px;">
            Discover popular activities and top-rated experiences for your destination stops.
          </p>

          <div id="quick-discovery-content">
            <!-- Rendered by initBuilderEvents -->
            <div style="text-align: center; padding: 20px; color: var(--text-muted); font-size: 0.85rem;">
              <i class="fa-solid fa-spinner fa-spin"></i> Loading suggestions...
            </div>
          </div>
        </div>
      </div>
    </div>
  `;
}

function renderStopCard(stop, index, totalStops, currency = 'USD') {
  const cityName = stop.city ? stop.city.name : 'Destination';
  const country = stop.city ? stop.city.country : '';
  const costIndex = stop.city ? stop.city.cost_index : '$$';
  const acts = stop.activities || [];

  return `
    <div class="stop-card" data-stop-id="${stop.id}" data-position="${stop.position}">
      <div class="stop-card-header">
        <div class="stop-title-group">
          <div class="stop-number">${index + 1}</div>
          <div>
            <div style="display: flex; align-items: center; gap: 8px;">
              <span class="stop-city-name">${cityName}, ${country}</span>
              <span class="dest-pill">${costIndex}</span>
            </div>
            <div style="font-size: 0.75rem; color: var(--text-muted); margin-top: 2px;">
              ${stop.notes || 'No notes for this stop'}
            </div>
          </div>
        </div>

        <div style="display: flex; align-items: center; gap: 10px;">
          <span class="stop-dates-badge">
            <i class="fa-regular fa-calendar"></i> ${stop.start_date} to ${stop.end_date}
          </span>
          
          <!-- Reorder Buttons -->
          <div style="display: flex; gap: 2px;">
            <button class="icon-btn btn-reorder-stop" data-dir="up" data-id="${stop.id}" ${index === 0 ? 'disabled style="opacity: 0.3;"' : ''} title="Move Up"><i class="fa-solid fa-chevron-up"></i></button>
            <button class="icon-btn btn-reorder-stop" data-dir="down" data-id="${stop.id}" ${index === totalStops - 1 ? 'disabled style="opacity: 0.3;"' : ''} title="Move Down"><i class="fa-solid fa-chevron-down"></i></button>
          </div>

          <button class="icon-btn btn-edit-stop" data-id="${stop.id}" title="Edit Dates / Notes"><i class="fa-solid fa-pen-to-square"></i></button>
          <button class="icon-btn btn-delete-stop" data-id="${stop.id}" title="Remove Stop" style="color: var(--accent-rose);"><i class="fa-solid fa-trash"></i></button>
        </div>
      </div>

      <!-- Activities in Stop -->
      <div class="stop-activities-list">
        ${acts.length === 0 ? `
          <div style="text-align: center; padding: 14px; background: var(--bg-subtle); border-radius: var(--radius-md); color: var(--text-muted); font-size: 0.85rem;">
            No activities scheduled yet for this stop.
          </div>
        ` : acts.map(act => `
          <div class="activity-item-row" data-act-id="${act.id}">
            <div class="activity-item-left">
              <div class="activity-cat-icon">
                <i class="fa-solid ${getActivityIcon(act.category)}"></i>
              </div>
              <div class="activity-item-details">
                <span class="activity-item-title">${act.title}</span>
                <div class="activity-item-meta">
                  <span><i class="fa-regular fa-calendar"></i> ${act.date}</span>
                  ${act.start_time ? `<span><i class="fa-regular fa-clock"></i> ${act.start_time}${act.end_time ? ' - ' + act.end_time : ''}</span>` : ''}
                  <span class="dest-pill">${act.category}</span>
                </div>
              </div>
            </div>

            <div class="activity-item-right">
              <span class="activity-item-cost">${act.estimated_cost > 0 ? (currency === 'INR' ? '₹' : '$') + act.estimated_cost.toFixed(0) : 'Free'}</span>
              <button class="icon-btn btn-edit-act" data-id="${act.id}" title="Edit Activity"><i class="fa-solid fa-pen-to-square"></i></button>
              <button class="icon-btn btn-delete-act" data-id="${act.id}" title="Remove" style="color: var(--accent-rose);"><i class="fa-solid fa-trash-can"></i></button>
            </div>
          </div>
        `).join('')}
      </div>

      <div style="display: flex; justify-content: flex-end;">
        <button class="btn btn-outline btn-sm btn-add-activity" data-stop-id="${stop.id}" data-city-id="${stop.city_id}" data-city-name="${cityName}" data-start="${stop.start_date}" data-end="${stop.end_date}">
          <i class="fa-solid fa-plus"></i> Add Activity to ${cityName}
        </button>
      </div>
    </div>
  `;
}

function getActivityIcon(category) {
  const cat = (category || '').toLowerCase();
  if (cat.includes('food') || cat.includes('dining')) return 'fa-utensils';
  if (cat.includes('sight') || cat.includes('monument')) return 'fa-landmark';
  if (cat.includes('adventure') || cat.includes('hike')) return 'fa-person-hiking';
  if (cat.includes('culture') || cat.includes('temple')) return 'fa-torii-gate';
  if (cat.includes('nature') || cat.includes('park')) return 'fa-tree';
  if (cat.includes('relax') || cat.includes('beach')) return 'fa-umbrella-beach';
  return 'fa-ticket';
}

export function initBuilderEvents(container, tripId, router) {
  const refreshBuilder = async () => {
    const html = await renderBuilderView(tripId);
    container.innerHTML = html;
    initBuilderEvents(container, tripId, router);
  };

  // Load Quick Discovery for the first stop's city
  loadSidebarDiscovery(container, tripId, refreshBuilder);

  // Add Stop Triggers
  const openAddStopModal = async () => {
    const trip = State.activeTrip || await API.get(`/api/trips/${tripId}`);
    const cities = await API.get('/api/cities');

    showModal({
      title: 'Add Destination Stop',
      contentHtml: `
        <form id="add-stop-modal-form">
          <div class="form-group">
            <label class="form-label" for="modal-city-select">Select Destination City *</label>
            <select id="modal-city-select" class="form-select" required>
              ${cities.map(c => `<option value="${c.id}">${c.name}, ${c.country} (${c.cost_index})</option>`).join('')}
            </select>
          </div>

          <div class="form-grid-2">
            <div class="form-group">
              <label class="form-label" for="modal-stop-start">Arrival / Start Date *</label>
              <input type="date" id="modal-stop-start" class="form-input" min="${trip.start_date}" max="${trip.end_date}" value="${trip.start_date}" required>
            </div>
            <div class="form-group">
              <label class="form-label" for="modal-stop-end">Departure / End Date *</label>
              <input type="date" id="modal-stop-end" class="form-input" min="${trip.start_date}" max="${trip.end_date}" value="${trip.end_date}" required>
            </div>
          </div>
          <div class="form-hint" style="margin-top: -10px; margin-bottom: 14px;">Must fall within trip range: ${trip.start_date} to ${trip.end_date}</div>

          <div class="form-group">
            <label class="form-label" for="modal-stop-notes">Neighborhood / Accommodation Notes</label>
            <textarea id="modal-stop-notes" class="form-textarea" placeholder="e.g. Staying in Shibuya, booked hotel near central train station..."></textarea>
          </div>
        </form>
      `,
      footerHtml: `
        <button class="btn btn-outline close-modal-btn">Cancel</button>
        <button class="btn btn-primary" id="modal-save-stop-btn">Add Stop</button>
      `,
      onOpen: (modalEl, closeModal) => {
        modalEl.querySelector('#modal-save-stop-btn').addEventListener('click', async () => {
          const cityId = modalEl.querySelector('#modal-city-select').value;
          const startDate = modalEl.querySelector('#modal-stop-start').value;
          const endDate = modalEl.querySelector('#modal-stop-end').value;
          const notes = modalEl.querySelector('#modal-stop-notes').value.trim() || null;

          try {
            await API.post(`/api/trips/${tripId}/stops`, {
              city_id: cityId,
              start_date: startDate,
              end_date: endDate,
              notes
            });
            showToast('Destination stop added!', 'success');
            closeModal();
            refreshBuilder();
          } catch (err) {
            showToast(err.message, 'error');
          }
        });
      }
    });
  };

  const addTopBtn = container.querySelector('#btn-add-stop-top');
  const addBottomBtn = container.querySelector('#btn-add-stop-bottom');
  const emptyAction = container.querySelector('.empty-state-action');
  if (addTopBtn) addTopBtn.addEventListener('click', openAddStopModal);
  if (addBottomBtn) addBottomBtn.addEventListener('click', openAddStopModal);
  if (emptyAction) emptyAction.addEventListener('click', openAddStopModal);

  // Edit Stop
  container.querySelectorAll('.btn-edit-stop').forEach(btn => {
    btn.addEventListener('click', async () => {
      const stopId = btn.getAttribute('data-id');
      const trip = State.activeTrip;
      const stop = trip.stops.find(s => s.id === stopId);
      if (!stop) return;

      showModal({
        title: `Edit Stop: ${stop.city ? stop.city.name : 'Destination'}`,
        contentHtml: `
          <form id="edit-stop-modal-form">
            <div class="form-grid-2">
              <div class="form-group">
                <label class="form-label" for="edit-stop-start">Start Date *</label>
                <input type="date" id="edit-stop-start" class="form-input" min="${trip.start_date}" max="${trip.end_date}" value="${stop.start_date}" required>
              </div>
              <div class="form-group">
                <label class="form-label" for="edit-stop-end">End Date *</label>
                <input type="date" id="edit-stop-end" class="form-input" min="${trip.start_date}" max="${trip.end_date}" value="${stop.end_date}" required>
              </div>
            </div>
            <div class="form-group">
              <label class="form-label" for="edit-stop-notes">Notes</label>
              <textarea id="edit-stop-notes" class="form-textarea">${stop.notes || ''}</textarea>
            </div>
          </form>
        `,
        footerHtml: `
          <button class="btn btn-outline close-modal-btn">Cancel</button>
          <button class="btn btn-primary" id="save-edit-stop-btn">Save Changes</button>
        `,
        onOpen: (modalEl, closeModal) => {
          modalEl.querySelector('#save-edit-stop-btn').addEventListener('click', async () => {
            const start_date = modalEl.querySelector('#edit-stop-start').value;
            const end_date = modalEl.querySelector('#edit-stop-end').value;
            const notes = modalEl.querySelector('#edit-stop-notes').value.trim() || null;

            try {
              await API.patch(`/api/trips/${tripId}/stops/${stopId}`, { start_date, end_date, notes });
              showToast('Stop updated', 'success');
              closeModal();
              refreshBuilder();
            } catch (err) {
              showToast(err.message, 'error');
            }
          });
        }
      });
    });
  });

  // Delete Stop
  container.querySelectorAll('.btn-delete-stop').forEach(btn => {
    btn.addEventListener('click', () => {
      const stopId = btn.getAttribute('data-id');
      showModal({
        title: 'Remove Destination Stop',
        contentHtml: `<p>Are you sure you want to remove this stop and its scheduled activities from your itinerary?</p>`,
        footerHtml: `
          <button class="btn btn-outline close-modal-btn">Cancel</button>
          <button class="btn btn-danger" id="confirm-del-stop-btn">Remove Stop</button>
        `,
        onOpen: (modalEl, closeModal) => {
          modalEl.querySelector('#confirm-del-stop-btn').addEventListener('click', async () => {
            try {
              await API.delete(`/api/trips/${tripId}/stops/${stopId}`);
              showToast('Stop removed from itinerary', 'success');
              closeModal();
              refreshBuilder();
            } catch (err) {
              showToast(err.message, 'error');
            }
          });
        }
      });
    });
  });

  // Reorder Stops Up/Down
  container.querySelectorAll('.btn-reorder-stop').forEach(btn => {
    btn.addEventListener('click', async () => {
      const stopId = btn.getAttribute('data-id');
      const dir = btn.getAttribute('data-dir');
      const trip = State.activeTrip;
      const stops = [...trip.stops];
      const idx = stops.findIndex(s => s.id === stopId);
      if (idx === -1) return;

      if (dir === 'up' && idx > 0) {
        const temp = stops[idx - 1];
        stops[idx - 1] = stops[idx];
        stops[idx] = temp;
      } else if (dir === 'down' && idx < stops.length - 1) {
        const temp = stops[idx + 1];
        stops[idx + 1] = stops[idx];
        stops[idx] = temp;
      } else {
        return;
      }

      const stopIds = stops.map(s => s.id);
      try {
        await API.post(`/api/trips/${tripId}/stops/reorder`, { stop_ids: stopIds });
        showToast('Stop order updated', 'success');
        refreshBuilder();
      } catch (err) {
        showToast(err.message, 'error');
      }
    });
  });

  // Add Activity to Stop Modal
  container.querySelectorAll('.btn-add-activity').forEach(btn => {
    btn.addEventListener('click', async () => {
      const stopId = btn.getAttribute('data-stop-id');
      const cityId = btn.getAttribute('data-city-id');
      const cityName = btn.getAttribute('data-city-name');
      const startDate = btn.getAttribute('data-start');
      const endDate = btn.getAttribute('data-end');

      let curatedActivities = [];
      try {
        curatedActivities = await API.get('/api/activities', { cityId });
      } catch (e) {
        console.warn('Could not fetch activities catalog');
      }

      showModal({
        title: `Add Activity in ${cityName}`,
        contentHtml: `
          <form id="add-activity-modal-form">
            ${curatedActivities.length > 0 ? `
              <div class="form-group">
                <label class="form-label">Pick from Curated Experiences (Optional)</label>
                <select id="curated-act-select" class="form-select">
                  <option value="">-- Or enter custom activity below --</option>
                  ${curatedActivities.map(a => `<option value="${a.id}" data-title="${a.name}" data-cat="${a.category}" data-cost="${a.estimated_cost}" data-desc="${a.description}">${a.name} ($${a.estimated_cost})</option>`).join('')}
                </select>
              </div>
            ` : ''}

            <div class="form-group">
              <label class="form-label" for="act-title">Activity Title *</label>
              <input type="text" id="act-title" class="form-input" placeholder="e.g. Tsukiji Outer Market Food Tour" required>
            </div>

            <div class="form-grid-2">
              <div class="form-group">
                <label class="form-label" for="act-category">Category</label>
                <select id="act-category" class="form-select">
                  <option value="Sightseeing">Sightseeing</option>
                  <option value="Food & Dining">Food & Dining</option>
                  <option value="Adventure">Adventure</option>
                  <option value="Culture">Culture</option>
                  <option value="Nature">Nature</option>
                  <option value="Relaxation">Relaxation</option>
                  <option value="Nightlife">Nightlife</option>
                </select>
              </div>
              <div class="form-group">
                <label class="form-label" for="act-date">Scheduled Date *</label>
                <input type="date" id="act-date" class="form-input" min="${startDate}" max="${endDate}" value="${startDate}" required>
              </div>
            </div>

            <div class="form-grid-2">
              <div class="form-group">
                <label class="form-label" for="act-time-start">Start Time</label>
                <input type="time" id="act-time-start" class="form-input" value="10:00">
              </div>
              <div class="form-group">
                <label class="form-label" for="act-time-end">End Time</label>
                <input type="time" id="act-time-end" class="form-input" value="12:00">
              </div>
            </div>

            <div class="form-group">
              <label class="form-label" for="act-cost">Estimated Cost ($ USD)</label>
              <input type="number" id="act-cost" class="form-input" placeholder="0.00" min="0" step="1" value="0">
            </div>

            <div class="form-group">
              <label class="form-label" for="act-desc">Description / Booking Notes</label>
              <textarea id="act-desc" class="form-textarea" placeholder="Entry ticket details, meeting point..."></textarea>
            </div>
          </form>
        `,
        footerHtml: `
          <button class="btn btn-outline close-modal-btn">Cancel</button>
          <button class="btn btn-primary" id="save-act-btn">Add to Itinerary</button>
        `,
        onOpen: (modalEl, closeModal) => {
          const curatedSelect = modalEl.querySelector('#curated-act-select');
          if (curatedSelect) {
            curatedSelect.addEventListener('change', () => {
              const selectedOpt = curatedSelect.selectedOptions[0];
              if (selectedOpt && selectedOpt.value) {
                modalEl.querySelector('#act-title').value = selectedOpt.getAttribute('data-title');
                modalEl.querySelector('#act-category').value = selectedOpt.getAttribute('data-cat');
                modalEl.querySelector('#act-cost').value = selectedOpt.getAttribute('data-cost');
                modalEl.querySelector('#act-desc').value = selectedOpt.getAttribute('data-desc');
              }
            });
          }

          modalEl.querySelector('#save-act-btn').addEventListener('click', async () => {
            const title = modalEl.querySelector('#act-title').value.trim();
            const category = modalEl.querySelector('#act-category').value;
            const date = modalEl.querySelector('#act-date').value;
            const start_time = modalEl.querySelector('#act-time-start').value || null;
            const end_time = modalEl.querySelector('#act-time-end').value || null;
            const estimated_cost = parseFloat(modalEl.querySelector('#act-cost').value) || 0.0;
            const description = modalEl.querySelector('#act-desc').value.trim() || null;
            const activity_id = curatedSelect && curatedSelect.value ? curatedSelect.value : null;

            if (!title) {
              showToast('Please enter an activity title', 'error');
              return;
            }

            try {
              await API.post(`/api/stops/${stopId}/activities`, {
                title,
                category,
                date,
                start_time,
                end_time,
                estimated_cost,
                description,
                activity_id
              });
              showToast('Activity added to itinerary!', 'success');
              closeModal();
              refreshBuilder();
            } catch (err) {
              showToast(err.message, 'error');
            }
          });
        }
      });
    });
  });

  // Delete Activity
  container.querySelectorAll('.btn-delete-act').forEach(btn => {
    btn.addEventListener('click', async () => {
      const actId = btn.getAttribute('data-id');
      try {
        await API.delete(`/api/itinerary-activities/${actId}`);
        showToast('Activity removed', 'info');
        refreshBuilder();
      } catch (err) {
        showToast(err.message, 'error');
      }
    });
  });

  // Share Modal
  const shareBtn = container.querySelector('#builder-share-btn');
  if (shareBtn) {
    shareBtn.addEventListener('click', async () => {
      try {
        const shareData = await API.post(`/api/trips/${tripId}/share`);
        const fullShareUrl = `${window.location.origin}/#/share/${shareData.share_token}`;

        showModal({
          title: 'Public Read-Only Itinerary Sharing',
          contentHtml: `
            <div style="text-align: center; margin-bottom: 20px;">
              <div style="width: 50px; height: 50px; border-radius: 50%; background: var(--accent-emerald-light); color: var(--accent-emerald); display: flex; align-items: center; justify-content: center; font-size: 1.4rem; margin: 0 auto 10px;">
                <i class="fa-solid fa-globe"></i>
              </div>
              <h4 style="font-size: 1.1rem; font-weight: 700;">Your trip is publicly viewable</h4>
              <p style="color: var(--text-muted); font-size: 0.85rem;">Anyone with the link can view your itinerary, timeline, and copy it into their account.</p>
            </div>

            <div class="form-group">
              <label class="form-label">Public Share URL</label>
              <div style="display: flex; gap: 8px;">
                <input type="text" id="share-link-input" class="form-input" value="${fullShareUrl}" readonly>
                <button class="btn btn-primary" id="copy-share-url-btn"><i class="fa-solid fa-copy"></i> Copy</button>
              </div>
            </div>
          `,
          footerHtml: `
            <button class="btn btn-danger btn-sm" id="btn-revoke-share" style="margin-right: auto;">Revoke Public Access</button>
            <button class="btn btn-outline close-modal-btn">Close</button>
          `,
          onOpen: (modalEl, closeModal) => {
            modalEl.querySelector('#copy-share-url-btn').addEventListener('click', () => {
              const input = modalEl.querySelector('#share-link-input');
              input.select();
              navigator.clipboard.writeText(input.value);
              showToast('Share link copied to clipboard!', 'success');
            });

            modalEl.querySelector('#btn-revoke-share').addEventListener('click', async () => {
              await API.delete(`/api/trips/${tripId}/share`);
              showToast('Public sharing revoked', 'info');
              closeModal();
              refreshBuilder();
            });
          }
        });
      } catch (err) {
        showToast(err.message, 'error');
      }
    });
  }
}

async function loadSidebarDiscovery(container, tripId, refreshBuilder) {
  const contentEl = container.querySelector('#quick-discovery-content');
  if (!contentEl) return;

  const trip = State.activeTrip;
  if (!trip || !trip.stops || trip.stops.length === 0) {
    contentEl.innerHTML = `
      <div style="text-align: center; padding: 20px 10px; color: var(--text-muted); font-size: 0.85rem;">
        Add a destination stop on the left to see recommended activities here.
      </div>
    `;
    return;
  }

  const firstStop = trip.stops[0];
  const cityId = firstStop.city_id;
  const activities = await API.get('/api/activities', { cityId, limit: 5 });

  if (activities.length === 0) {
    contentEl.innerHTML = `<div style="text-align: center; color: var(--text-muted); font-size: 0.85rem;">No recommendations for this city yet.</div>`;
    return;
  }

  contentEl.innerHTML = `
    <div style="display: flex; flex-direction: column; gap: 10px;">
      <div style="font-size: 0.75rem; font-weight: 700; color: var(--text-muted); text-transform: uppercase;">
        Top Sights in ${firstStop.city ? firstStop.city.name : 'Destination'}:
      </div>
      ${activities.map(act => `
        <div class="card" style="padding: 12px; display: flex; gap: 12px; align-items: center;">
          <img src="${act.image_url || '/static/images/activities/tea_plantation.svg'}" onerror="this.src='/static/images/activities/tea_plantation.svg'" style="width: 52px; height: 52px; border-radius: var(--radius-sm); object-fit: cover;">
          <div style="flex: 1; min-width: 0;">
            <div style="font-weight: 600; font-size: 0.85rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">${act.name}</div>
            <div style="font-size: 0.75rem; color: var(--text-muted);">${act.category} • ${trip.currency === 'INR' ? '₹' : '$'}${act.estimated_cost}</div>
          </div>
          <button class="btn btn-outline btn-sm quick-add-btn" data-act-id="${act.id}" data-title="${act.name}" data-cat="${act.category}" data-cost="${act.estimated_cost}" data-desc="${act.description}" title="Quick Add">
            <i class="fa-solid fa-plus"></i>
          </button>
        </div>
      `).join('')}
    </div>
  `;

  contentEl.querySelectorAll('.quick-add-btn').forEach(btn => {
    btn.addEventListener('click', async () => {
      try {
        await API.post(`/api/stops/${firstStop.id}/activities`, {
          title: btn.getAttribute('data-title'),
          category: btn.getAttribute('data-cat'),
          date: firstStop.start_date,
          estimated_cost: parseFloat(btn.getAttribute('data-cost')) || 0.0,
          description: btn.getAttribute('data-desc'),
          activity_id: btn.getAttribute('data-act-id')
        });
        showToast('Activity added to first stop!', 'success');
        refreshBuilder();
      } catch (err) {
        showToast(err.message, 'error');
      }
    });
  });
}
