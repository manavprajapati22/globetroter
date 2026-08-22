import { API } from '../api.js';
import { State } from '../state.js';
import { showToast } from '../components/toast.js';
import { showModal } from '../components/modal.js';

export async function renderProfileView() {
  const user = State.user;
  if (!user) return `<div class="card" style="padding: 32px; text-align: center;">Please log in to manage your profile.</div>`;

  let savedDestinations = [];
  try {
    savedDestinations = await API.get('/api/me/saved-destinations');
  } catch (e) {
    console.warn('Could not fetch saved destinations');
  }

  return `
    <div style="max-width: 800px; margin: 20px auto;">
      <h1 style="font-size: 1.8rem; font-weight: 800; letter-spacing: -0.02em; margin-bottom: 24px;">Account Settings & Profile</h1>

      <!-- Personal Info Card -->
      <div class="card" style="padding: 32px; margin-bottom: 28px;">
        <div style="display: flex; align-items: center; gap: 20px; margin-bottom: 28px;">
          <img src="${user.profile_photo_url || '/static/images/avatars/default.svg'}" onerror="this.src='/static/images/avatars/default.svg'" class="avatar-lg" alt="Profile">
          <div>
            <h2 style="font-size: 1.4rem; font-weight: 700;">${user.first_name} ${user.last_name}</h2>
            <div style="color: var(--text-muted); font-size: 0.85rem;">${user.email} • Role: <span class="dest-pill" style="text-transform: uppercase;">${user.role}</span></div>
          </div>
        </div>

        <form id="profile-edit-form">
          <div class="form-grid-2">
            <div class="form-group">
              <label class="form-label" for="prof-first-name">First Name</label>
              <input type="text" id="prof-first-name" class="form-input" value="${user.first_name}" required>
            </div>
            <div class="form-group">
              <label class="form-label" for="prof-last-name">Last Name</label>
              <input type="text" id="prof-last-name" class="form-input" value="${user.last_name}" required>
            </div>
          </div>

          <div class="form-grid-2">
            <div class="form-group">
              <label class="form-label" for="prof-city">City</label>
              <input type="text" id="prof-city" class="form-input" value="${user.city || ''}" placeholder="e.g. San Francisco">
            </div>
            <div class="form-group">
              <label class="form-label" for="prof-country">Country</label>
              <input type="text" id="prof-country" class="form-input" value="${user.country || ''}" placeholder="e.g. United States">
            </div>
          </div>

          <div class="form-group">
            <label class="form-label" for="prof-phone">Phone Number</label>
            <input type="tel" id="prof-phone" class="form-input" value="${user.phone || ''}">
          </div>

          <div class="form-group">
            <label class="form-label" for="prof-bio">Travel Bio / Additional Notes</label>
            <textarea id="prof-bio" class="form-textarea">${user.additional_information || ''}</textarea>
          </div>

          <div style="display: flex; justify-content: flex-end; margin-top: 10px;">
            <button type="submit" class="btn btn-primary" id="btn-save-profile">Save Profile Changes</button>
          </div>
        </form>
      </div>

      <!-- Saved Destinations Card -->
      <div class="card" style="padding: 28px; margin-bottom: 28px;">
        <h3 style="font-size: 1.2rem; font-weight: 700; margin-bottom: 16px;">Saved Destinations (${savedDestinations.length})</h3>
        <div class="grid-3">
          ${savedDestinations.length === 0 ? `
            <div style="grid-column: 1/-1; color: var(--text-muted); font-size: 0.9rem;">
              No saved destinations yet. Explore cities to bookmark your favorites.
            </div>
          ` : savedDestinations.map(s => `
            <div style="display: flex; align-items: center; justify-content: space-between; padding: 12px; background: var(--bg-subtle); border-radius: var(--radius-md);">
              <div style="display: flex; align-items: center; gap: 10px;">
                <img src="${s.image_url || '/static/images/destinations/munnar.svg'}" onerror="this.src='/static/images/destinations/munnar.svg'" style="width: 40px; height: 40px; border-radius: var(--radius-sm); object-fit: cover;">
                <div>
                  <div style="font-weight: 700; font-size: 0.9rem;">${s.city_name}</div>
                  <div style="font-size: 0.75rem; color: var(--text-muted);">${s.country}</div>
                </div>
              </div>
              <button class="icon-btn btn-remove-saved" data-city-id="${s.city_id}" title="Remove Bookmark" style="color: var(--accent-rose);"><i class="fa-solid fa-trash-can"></i></button>
            </div>
          `).join('')}
        </div>
      </div>

      <!-- Danger Zone / Delete Account -->
      <div class="card" style="padding: 28px; border-color: var(--accent-rose-light);">
        <h3 style="font-size: 1.1rem; font-weight: 700; color: var(--accent-rose); margin-bottom: 8px;">Danger Zone</h3>
        <p style="color: var(--text-muted); font-size: 0.85rem; margin-bottom: 16px;">
          Permanently schedule your GlobeTrotter account and associated itineraries for deletion.
        </p>
        <button class="btn btn-danger btn-sm" id="btn-delete-account">Delete My Account</button>
      </div>
    </div>
  `;
}

export function initProfileEvents(container, router) {
  const form = container.querySelector('#profile-edit-form');
  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const first_name = container.querySelector('#prof-first-name').value.trim();
      const last_name = container.querySelector('#prof-last-name').value.trim();
      const city = container.querySelector('#prof-city').value.trim() || null;
      const country = container.querySelector('#prof-country').value.trim() || null;
      const phone = container.querySelector('#prof-phone').value.trim() || null;
      const additional_information = container.querySelector('#prof-bio').value.trim() || null;

      try {
        const updatedUser = await API.patch('/api/me', { first_name, last_name, city, country, phone, additional_information });
        State.user = updatedUser;
        showToast('Profile updated successfully!', 'success');
      } catch (err) {
        showToast(err.message, 'error');
      }
    });
  }

  // Remove Saved Destination
  container.querySelectorAll('.btn-remove-saved').forEach(btn => {
    btn.addEventListener('click', async () => {
      const cityId = btn.getAttribute('data-city-id');
      try {
        await API.delete(`/api/me/saved-destinations/${cityId}`);
        showToast('Removed from saved destinations', 'info');
        router.navigate('#/profile');
      } catch (err) {
        showToast(err.message, 'error');
      }
    });
  });

  // Delete Account
  const delBtn = container.querySelector('#btn-delete-account');
  if (delBtn) {
    delBtn.addEventListener('click', () => {
      showModal({
        title: 'Delete Account Confirmation',
        contentHtml: `
          <p style="font-size: 0.95rem; color: var(--text-primary); margin-bottom: 10px;">
            Are you absolutely sure you want to delete your account?
          </p>
          <p style="font-size: 0.85rem; color: var(--text-muted);">
            All your trips, customized itineraries, and cost tracking history will be permanently invalidated.
          </p>
        `,
        footerHtml: `
          <button class="btn btn-outline close-modal-btn">Cancel</button>
          <button class="btn btn-danger" id="confirm-delete-acc-btn">Confirm Deletion</button>
        `,
        onOpen: (modalEl, closeModal) => {
          modalEl.querySelector('#confirm-delete-acc-btn').addEventListener('click', async () => {
            try {
              await API.delete('/api/me');
              State.logout();
              showToast('Account successfully deleted', 'info');
              closeModal();
              router.navigate('#/login');
            } catch (err) {
              showToast(err.message, 'error');
            }
          });
        }
      });
    });
  }
}
