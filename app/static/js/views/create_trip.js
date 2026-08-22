import { API } from '../api.js';
import { State } from '../state.js';
import { showToast } from '../components/toast.js';

export function renderCreateTripView() {
  const defaultCovers = [
    { name: "Tokyo Skyline", url: "https://images.unsplash.com/photo-1503899036084-c55cdd92da26?auto=format&fit=crop&w=800&q=80" },
    { name: "Paris Eiffel", url: "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?auto=format&fit=crop&w=800&q=80" },
    { name: "Rome Colosseum", url: "https://images.unsplash.com/photo-1552832230-c0197dd311b5?auto=format&fit=crop&w=800&q=80" },
    { name: "Bali Paradise", url: "https://images.unsplash.com/photo-1537996194471-e657df975ab4?auto=format&fit=crop&w=800&q=80" },
    { name: "Banff Glacial", url: "https://images.unsplash.com/photo-1503614472-8c93d56e92ce?auto=format&fit=crop&w=800&q=80" },
  ];

  return `
    <div style="max-width: 700px; margin: 20px auto;">
      <div style="margin-bottom: 24px;">
        <a href="#/trips" class="back-link" style="margin-bottom: 8px;"><i class="fa-solid fa-arrow-left"></i> Back to Trips</a>
        <h1 style="font-size: 1.8rem; font-weight: 800; letter-spacing: -0.02em;">Plan a New Trip</h1>
        <p style="color: var(--text-muted); font-size: 0.9rem;">Define the dates and high-level details for your upcoming itinerary</p>
      </div>

      <div class="card" style="padding: 32px;">
        <form id="create-trip-form">
          <div class="form-group">
            <label class="form-label" for="trip-name">Trip Title *</label>
            <input type="text" id="trip-name" class="form-input" placeholder="e.g. Grand Autumn Tour of Japan" required>
          </div>

          <div class="form-grid-2">
            <div class="form-group">
              <label class="form-label" for="trip-start-date">Start Date *</label>
              <input type="date" id="trip-start-date" class="form-input" required value="${new Date().toISOString().split('T')[0]}">
            </div>
            <div class="form-group">
              <label class="form-label" for="trip-end-date">End Date *</label>
              <input type="date" id="trip-end-date" class="form-input" required value="${new Date(Date.now() + 7 * 86400000).toISOString().split('T')[0]}">
            </div>
          </div>

          <div class="form-group">
            <label class="form-label" for="trip-desc">Trip Description / Overview</label>
            <textarea id="trip-desc" class="form-textarea" placeholder="Describe the purpose, highlights, or group notes for this journey..."></textarea>
          </div>

          <div class="form-grid-2">
            <div class="form-group">
              <label class="form-label" for="trip-currency">Currency</label>
              <select id="trip-currency" class="form-select">
                <option value="USD">USD ($)</option>
                <option value="EUR">EUR (€)</option>
                <option value="GBP">GBP (£)</option>
                <option value="JPY">JPY (¥)</option>
                <option value="AUD">AUD ($)</option>
                <option value="CAD">CAD ($)</option>
              </select>
            </div>
            <div class="form-group">
              <label class="form-label" for="trip-budget-threshold">Total Budget Limit (Optional)</label>
              <input type="number" id="trip-budget-threshold" class="form-input" placeholder="e.g. 3000" min="0" step="50">
            </div>
          </div>

          <!-- Cover Image Presets -->
          <div class="form-group">
            <label class="form-label">Cover Photo Preset</label>
            <div style="display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin-top: 6px;">
              ${defaultCovers.map((c, idx) => `
                <div class="cover-preset-card ${idx === 0 ? 'selected' : ''}" data-url="${c.url}" style="height: 64px; border-radius: var(--radius-sm); background-image: url('${c.url}'); background-size: cover; cursor: pointer; border: 2px solid ${idx === 0 ? 'var(--primary)' : 'transparent'}; position: relative;">
                </div>
              `).join('')}
            </div>
            <input type="hidden" id="trip-cover-url" value="${defaultCovers[0].url}">
          </div>

          <div style="display: flex; justify-content: flex-end; gap: 12px; margin-top: 24px; border-top: 1px solid var(--border-subtle); padding-top: 20px;">
            <a href="#/trips" class="btn btn-outline">Cancel</a>
            <button type="submit" class="btn btn-primary" id="create-trip-btn">
              <i class="fa-solid fa-arrow-right"></i> Save & Open Builder
            </button>
          </div>
        </form>
      </div>
    </div>
  `;
}

export function initCreateTripEvents(container, router) {
  const form = container.querySelector('#create-trip-form');
  const coverInput = container.querySelector('#trip-cover-url');
  
  container.querySelectorAll('.cover-preset-card').forEach(card => {
    card.addEventListener('click', () => {
      container.querySelectorAll('.cover-preset-card').forEach(c => {
        c.classList.remove('selected');
        c.style.borderColor = 'transparent';
      });
      card.classList.add('selected');
      card.style.borderColor = 'var(--primary)';
      coverInput.value = card.getAttribute('data-url');
    });
  });

  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const name = container.querySelector('#trip-name').value.trim();
      const startDate = container.querySelector('#trip-start-date').value;
      const endDate = container.querySelector('#trip-end-date').value;
      const description = container.querySelector('#trip-desc').value.trim() || null;
      const currency = container.querySelector('#trip-currency').value;
      const budgetLimit = parseFloat(container.querySelector('#trip-budget-threshold').value) || null;
      const coverPhoto = coverInput.value;

      if (endDate < startDate) {
        showToast('Trip end date must be on or after start date.', 'error');
        return;
      }

      const btn = container.querySelector('#create-trip-btn');
      btn.disabled = true;
      btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Creating Trip...';

      try {
        const newTrip = await API.post('/api/trips', {
          name,
          start_date: startDate,
          end_date: endDate,
          description,
          currency,
          budget_threshold: budgetLimit,
          cover_photo_url: coverPhoto
        });
        showToast('Trip successfully created!', 'success');
        router.navigate(`#/trips/${newTrip.id}/builder`);
      } catch (err) {
        showToast(err.message, 'error');
        btn.disabled = false;
        btn.innerHTML = '<i class="fa-solid fa-arrow-right"></i> Save & Open Builder';
      }
    });
  }
}
