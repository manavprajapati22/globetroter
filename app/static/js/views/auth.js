import { State } from '../state.js';
import { showToast } from '../components/toast.js';

export function renderLoginView() {
  return `
    <div style="max-width: 440px; margin: 40px auto;">
      <div class="card" style="padding: 32px;">
        <div style="text-align: center; margin-bottom: 24px;">
          <div class="logo-icon" style="margin: 0 auto 12px; width: 44px; height: 44px; font-size: 1.4rem;">
            <i class="fa-solid fa-earth-americas"></i>
          </div>
          <h2 style="font-size: 1.5rem; font-weight: 800; letter-spacing: -0.02em;">Welcome back</h2>
          <p style="color: var(--text-muted); font-size: 0.9rem; margin-top: 4px;">Log in to access your travel itineraries and budgets</p>
        </div>

        <!-- Demo Account Quick Login Buttons -->
          <div style="background: var(--bg-subtle); padding: 12px; border-radius: var(--radius-md); margin-bottom: 20px;">
          <div style="font-size: 0.75rem; font-weight: 700; color: var(--text-muted); text-transform: uppercase; margin-bottom: 8px;">
            <i class="fa-solid fa-bolt"></i> One-Click Demo Login:
          </div>
          <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px;">
            <button class="btn btn-primary btn-sm demo-fast-login" data-email="priya@globetrotter.io" data-pass="traveler123" style="font-size: 0.75rem; padding: 6px 4px;">
              Priya
            </button>
            <button class="btn btn-outline btn-sm demo-fast-login" data-email="sarah@globetrotter.io" data-pass="traveler123" style="font-size: 0.75rem; padding: 6px 4px;">
              Sarah
            </button>
            <button class="btn btn-outline btn-sm demo-fast-login" data-email="marcus@globetrotter.io" data-pass="traveler123" style="font-size: 0.75rem; padding: 6px 4px;">
              Marcus
            </button>
            <button class="btn btn-outline btn-sm demo-fast-login" data-email="admin@globetrotter.io" data-pass="admin123" style="font-size: 0.75rem; padding: 6px 4px; border-color: var(--accent-rose);">
              Alex
            </button>
          </div>
        </div>

        <form id="login-form">
          <div class="form-group">
            <label class="form-label" for="login-email">Email Address</label>
            <input type="email" id="login-email" class="form-input" placeholder="you@example.com" required value="priya@globetrotter.io">
          </div>

          <div class="form-group">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <label class="form-label" for="login-password">Password</label>
              <a href="#/forgot-password" style="font-size: 0.75rem; color: var(--primary); font-weight: 600;">Forgot?</a>
            </div>
            <input type="password" id="login-password" class="form-input" placeholder="••••••••" required value="traveler123">
          </div>

          <button type="submit" class="btn btn-primary" style="width: 100%; margin-top: 8px;" id="login-submit-btn">
            Log In
          </button>
        </form>

        <div style="text-align: center; margin-top: 20px; font-size: 0.85rem; color: var(--text-secondary);">
          Don't have an account? <a href="#/register" style="color: var(--primary); font-weight: 600;">Sign up</a>
        </div>
      </div>
    </div>
  `;
}

export function initLoginEvents(container, router) {
  const form = container.querySelector('#login-form');
  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const email = container.querySelector('#login-email').value.trim();
      const password = container.querySelector('#login-password').value;
      const btn = container.querySelector('#login-submit-btn');

      btn.disabled = true;
      btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Logging in...';

      try {
        await State.login(email, password);
        showToast('Welcome back to GlobeTrotter!', 'success');
        router.navigate('#/trips');
      } catch (err) {
        showToast(err.message, 'error');
        btn.disabled = false;
        btn.innerHTML = 'Log In';
      }
    });
  }

  container.querySelectorAll('.demo-fast-login').forEach(btn => {
    btn.addEventListener('click', async () => {
      const email = btn.getAttribute('data-email');
      const pass = btn.getAttribute('data-pass');
      try {
        await State.login(email, pass);
        showToast(`Logged in as ${email}`, 'success');
        router.navigate('#/trips');
      } catch (err) {
        showToast(err.message, 'error');
      }
    });
  });
}

export function renderRegisterView() {
  return `
    <div style="max-width: 620px; margin: 30px auto;">
      <div class="card" style="padding: 36px;">
        <div style="text-align: center; margin-bottom: 24px;">
          <h2 style="font-size: 1.6rem; font-weight: 800; letter-spacing: -0.02em;">Create your account</h2>
          <p style="color: var(--text-muted); font-size: 0.9rem; margin-top: 4px;">Join GlobeTrotter to plan and budget unforgettable multi-city journeys</p>
        </div>

        <form id="register-form">
          <div class="form-grid-2">
            <div class="form-group">
              <label class="form-label" for="reg-first-name">First Name *</label>
              <input type="text" id="reg-first-name" class="form-input" placeholder="Elena" required>
            </div>
            <div class="form-group">
              <label class="form-label" for="reg-last-name">Last Name *</label>
              <input type="text" id="reg-last-name" class="form-input" placeholder="Rostova" required>
            </div>
          </div>

          <div class="form-grid-2">
            <div class="form-group">
              <label class="form-label" for="reg-email">Email Address *</label>
              <input type="email" id="reg-email" class="form-input" placeholder="elena@example.com" required>
            </div>
            <div class="form-group">
              <label class="form-label" for="reg-phone">Phone Number</label>
              <input type="tel" id="reg-phone" class="form-input" placeholder="+1 (555) 000-0000">
            </div>
          </div>

          <div class="form-grid-2">
            <div class="form-group">
              <label class="form-label" for="reg-city">City</label>
              <input type="text" id="reg-city" class="form-input" placeholder="Vienna">
            </div>
            <div class="form-group">
              <label class="form-label" for="reg-country">Country</label>
              <input type="text" id="reg-country" class="form-input" placeholder="Austria">
            </div>
          </div>

          <div class="form-group">
            <label class="form-label" for="reg-password">Password (minimum 6 characters) *</label>
            <input type="password" id="reg-password" class="form-input" minlength="6" placeholder="••••••••" required>
          </div>

          <div class="form-group">
            <label class="form-label" for="reg-bio">Travel Bio / Additional Information</label>
            <textarea id="reg-bio" class="form-textarea" placeholder="Tell us about your favorite travel style, hobbies, or destinations..."></textarea>
          </div>

          <button type="submit" class="btn btn-primary" style="width: 100%; margin-top: 8px;" id="reg-submit-btn">
            Create Account & Start Planning
          </button>
        </form>

        <div style="text-align: center; margin-top: 20px; font-size: 0.85rem; color: var(--text-secondary);">
          Already have an account? <a href="#/login" style="color: var(--primary); font-weight: 600;">Log in</a>
        </div>
      </div>
    </div>
  `;
}

export function initRegisterEvents(container, router) {
  const form = container.querySelector('#register-form');
  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const payload = {
        first_name: container.querySelector('#reg-first-name').value.trim(),
        last_name: container.querySelector('#reg-last-name').value.trim(),
        email: container.querySelector('#reg-email').value.trim(),
        phone: container.querySelector('#reg-phone').value.trim() || null,
        city: container.querySelector('#reg-city').value.trim() || null,
        country: container.querySelector('#reg-country').value.trim() || null,
        password: container.querySelector('#reg-password').value,
        additional_information: container.querySelector('#reg-bio').value.trim() || null,
        profile_photo_url: "/static/images/avatars/default.svg"
      };

      const btn = container.querySelector('#reg-submit-btn');
      btn.disabled = true;
      btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Creating Account...';

      try {
        await State.register(payload);
        showToast('Account successfully created! Welcome to GlobeTrotter.', 'success');
        router.navigate('#/trips');
      } catch (err) {
        showToast(err.message, 'error');
        btn.disabled = false;
        btn.innerHTML = 'Create Account & Start Planning';
      }
    });
  }
}
