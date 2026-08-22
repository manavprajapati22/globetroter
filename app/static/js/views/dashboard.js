import { State } from '../state.js';
import { API } from '../api.js';
import { renderEmptyState } from '../components/empty_state.js';
import { showModal } from '../components/modal.js';
import { showToast } from '../components/toast.js';

const BANNER_SLIDES = [
  {
    image: '/static/images/banners/himalayas.svg',
    tag: 'North India',
    title: 'Majestic Himalayas',
    subtitle: 'Discover snowy peaks, Solang Valley, and high mountain passes in Manali & Leh',
    destination: 'Manali'
  },
  {
    image: '/static/images/banners/rajasthan.svg',
    tag: 'West India',
    title: 'Royal Rajasthan',
    subtitle: 'Grand palaces, Amber Fort, and golden Thar Desert dunes in Jaipur, Udaipur & Jaisalmer',
    destination: 'Jaipur'
  },
  {
    image: '/static/images/banners/kerala.svg',
    tag: 'South India',
    title: "God's Own Country",
    subtitle: 'Emerald Munnar tea plantations, tranquil Alleppey houseboats, and Varkala ocean cliffs',
    destination: 'Munnar'
  },
  {
    image: '/static/images/banners/taj_mahal.svg',
    tag: 'Uttar Pradesh',
    title: 'Iconic Taj Mahal',
    subtitle: 'The timeless Mughal wonder of the world and sacred evening Ganga Aarti in Varanasi',
    destination: 'Agra'
  },
  {
    image: '/static/images/banners/goa.svg',
    tag: 'West Coast',
    title: 'Vibrant Goa',
    subtitle: 'Sun-drenched beaches, Portuguese heritage, water sports, and coastal cuisine',
    destination: 'Goa'
  }
];

let bannerInterval = null;
let currentSlideIndex = 0;

export async function renderDashboardView() {
  const user = State.user;
  const greetingName = user ? user.first_name : 'Explorer';

  let recentTrips = [];
  let popularCities = [];

  try {
    if (user) {
      recentTrips = await API.get('/api/trips');
    }
    popularCities = await API.get('/api/cities', { limit: 6, sort_by: 'popularity_desc' });
  } catch (err) {
    console.error('Error fetching dashboard data:', err);
  }

  const upcomingCount = recentTrips.filter(t => t.status === 'upcoming' || t.status === 'planning').length;
  const totalBudgetSpent = recentTrips.reduce((acc, t) => acc + (t.total_estimated_cost || 0), 0);

  // Setup client-side rotation when rendered
  setTimeout(() => initDashboardBanner(), 50);

  return `
    <div>
      <!-- Dynamic Rotating India Hero Banner Carousel -->
      <section class="hero-carousel-container" style="position: relative; border-radius: var(--radius-lg); overflow: hidden; margin-bottom: 32px; box-shadow: var(--shadow-md);">
        <div id="hero-slides-wrapper" style="position: relative; height: 360px; width: 100%;">
          ${BANNER_SLIDES.map((slide, idx) => `
            <div class="hero-slide ${idx === 0 ? 'active' : ''}" data-index="${idx}" style="position: absolute; inset: 0; opacity: ${idx === 0 ? '1' : '0'}; transition: opacity 0.8s ease-in-out; background-image: url('${slide.image}'); background-size: cover; background-position: center; display: flex; align-items: flex-end;">
              <div style="position: absolute; inset: 0; background: linear-gradient(180deg, rgba(0,0,0,0.2) 0%, rgba(0,0,0,0.5) 50%, rgba(0,0,0,0.85) 100%);"></div>
              <div style="position: relative; z-index: 2; padding: 36px 40px; color: #ffffff; max-width: 750px;">
                <div style="display: inline-flex; align-items: center; gap: 6px; background: rgba(255,255,255,0.2); backdrop-filter: blur(8px); padding: 4px 12px; border-radius: 20px; font-size: 0.75rem; font-weight: 700; text-transform: uppercase; margin-bottom: 12px; border: 1px solid rgba(255,255,255,0.3);">
                  <i class="fa-solid fa-earth-asia"></i> ${slide.tag}
                </div>
                <h1 style="font-size: 2.2rem; font-weight: 800; letter-spacing: -0.02em; margin-bottom: 8px; line-height: 1.15; color: #fff;">
                  ${slide.title}
                </h1>
                <p style="font-size: 1rem; color: rgba(255,255,255,0.9); margin-bottom: 20px; line-height: 1.4;">
                  ${slide.subtitle}
                </p>
                <div style="display: flex; gap: 12px; flex-wrap: wrap;">
                  <a href="#/create-trip" class="btn btn-primary btn-md">
                    <i class="fa-solid fa-plus"></i> Plan a New Trip
                  </a>
                  <a href="#/discovery?q=${encodeURIComponent(slide.destination)}" class="btn btn-outline btn-md" style="color: #fff; border-color: rgba(255,255,255,0.5); background: rgba(0,0,0,0.25);">
                    <i class="fa-solid fa-compass"></i> Explore ${slide.destination}
                  </a>
                </div>
              </div>
            </div>
          `).join('')}
        </div>

        <!-- Banner Navigation Controls -->
        <div style="position: absolute; bottom: 16px; right: 24px; z-index: 10; display: flex; align-items: center; gap: 8px;">
          <button id="banner-prev-btn" class="icon-btn" style="background: rgba(0,0,0,0.6); color: #fff; width: 32px; height: 32px; border: 1px solid rgba(255,255,255,0.2);" title="Previous slide">
            <i class="fa-solid fa-chevron-left"></i>
          </button>
          <div id="banner-indicators" style="display: flex; gap: 6px;">
            ${BANNER_SLIDES.map((_, idx) => `
              <button class="banner-dot ${idx === 0 ? 'active' : ''}" data-index="${idx}" style="width: ${idx === 0 ? '24px' : '8px'}; height: 8px; border-radius: 4px; background: ${idx === 0 ? 'var(--primary)' : 'rgba(255,255,255,0.5)'}; border: none; cursor: pointer; transition: all 0.3s; padding: 0;"></button>
            `).join('')}
          </div>
          <button id="banner-next-btn" class="icon-btn" style="background: rgba(0,0,0,0.6); color: #fff; width: 32px; height: 32px; border: 1px solid rgba(255,255,255,0.2);" title="Next slide">
            <i class="fa-solid fa-chevron-right"></i>
          </button>
        </div>
      </section>

      <!-- Welcome Back Header & Dashboard KPI Summary -->
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; flex-wrap: wrap; gap: 12px;">
        <div>
          <h2 style="font-size: 1.5rem; font-weight: 800; letter-spacing: -0.02em;">Welcome back, ${greetingName}! 👋</h2>
          <p style="color: var(--text-muted); font-size: 0.85rem;">Discover India, customize multi-city stops, calculate budgets, and share itineraries.</p>
        </div>
        <div style="display: flex; gap: 10px;">
          <a href="#/create-trip" class="btn btn-primary btn-sm"><i class="fa-solid fa-plus"></i> Plan a New Trip</a>
          <a href="#/discovery" class="btn btn-outline btn-sm"><i class="fa-solid fa-magnifying-glass"></i> Search Places</a>
        </div>
      </div>

      <!-- Dashboard KPI Summary -->
      <div class="budget-kpi-grid" style="margin-bottom: 36px;">
        <div class="metric-card">
          <span class="metric-label">Active / Upcoming Trips</span>
          <span class="metric-value">${upcomingCount}</span>
          <span class="metric-subtext">Trips currently scheduled</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">Total Planned Trips</span>
          <span class="metric-value">${recentTrips.length}</span>
          <span class="metric-subtext">Personal & cloned itineraries</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">Estimated Total Budget</span>
          <span class="metric-value">₹${totalBudgetSpent.toLocaleString()}</span>
          <span class="metric-subtext">Planned expenses across trips</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">India Destinations</span>
          <span class="metric-value">20+</span>
          <span class="metric-subtext">Curated states & activities</span>
        </div>
      </div>

      <!-- Recent / Upcoming Trips Section -->
      ${user ? `
        <section style="margin-bottom: 40px;">
          <div class="section-header">
            <div>
              <h2 class="section-title">My Recent Trips</h2>
              <p style="color: var(--text-muted); font-size: 0.85rem;">Your planned and upcoming travel itineraries</p>
            </div>
            <a href="#/trips" class="section-link">View All (${recentTrips.length}) <i class="fa-solid fa-chevron-right"></i></a>
          </div>

          ${recentTrips.length === 0 ? renderEmptyState({
            icon: 'fa-suitcase-rolling',
            title: 'No trips planned yet',
            description: 'Start by creating your first multi-city itinerary to organize your stops, dates, and costs.',
            actionText: 'Plan Your First Trip',
            actionRoute: '#/create-trip'
          }) : `
            <div class="grid-3">
              ${recentTrips.slice(0, 3).map(trip => `
                <div class="trip-card">
                  <div class="trip-card-cover" style="background-image: url('${trip.cover_photo_url || '/static/images/banners/rajasthan.svg'}'); background-size: cover; background-position: center;">
                    <div class="trip-card-cover-overlay"></div>
                    <div class="trip-card-badges">
                      <span class="badge badge-${trip.status}">${trip.status.toUpperCase()}</span>
                      ${trip.is_shared ? '<span class="badge" style="background: rgba(0,0,0,0.6); color: #fff;"><i class="fa-solid fa-globe"></i> Public</span>' : ''}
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
                        <span>${trip.currency === 'INR' ? '₹' : '$'}${(trip.total_estimated_cost || 0).toLocaleString()}</span>
                      </div>
                      <div class="trip-card-actions">
                        <a href="#/trips/${trip.id}/builder" class="btn btn-primary btn-sm">Open Workspace</a>
                      </div>
                    </div>
                  </div>
                </div>
              `).join('')}
            </div>
          `}
        </section>
      ` : ''}

      <!-- Top Indian Destinations Section -->
      <section style="margin-bottom: 40px;">
        <div class="section-header">
          <div>
            <h2 class="section-title">Top Destinations in India</h2>
            <p style="color: var(--text-muted); font-size: 0.85rem;">Discover iconic hill stations, royal heritage forts, beaches, and backwaters</p>
          </div>
          <a href="#/discovery" class="section-link">Explore All Destinations <i class="fa-solid fa-chevron-right"></i></a>
        </div>

        <div class="grid-3">
          ${popularCities.map(city => `
            <div class="card card-hoverable" style="padding: 0; overflow: hidden; display: flex; flex-direction: column;">
              <div style="height: 190px; width: 100%; position: relative; overflow: hidden; background: #0f172a;">
                <img src="${city.image_url || '/static/images/destinations/munnar.svg'}" alt="${city.name}" style="width: 100%; height: 100%; object-fit: cover; display: block;" onerror="this.onerror=null; this.src='/static/images/destinations/munnar.svg';">
                <div style="position: absolute; inset: 0; background: linear-gradient(180deg, rgba(0,0,0,0.05) 0%, rgba(0,0,0,0.2) 60%, rgba(0,0,0,0.75) 100%); pointer-events: none;"></div>
                
                <div style="position: absolute; top: 12px; right: 12px; display: flex; gap: 6px; z-index: 2;">
                  <span style="background: rgba(0,0,0,0.75); color: #fff; padding: 3px 8px; border-radius: var(--radius-sm); font-size: 0.75rem; font-weight: 700;">
                    ${city.cost_index}
                  </span>
                  <span style="background: rgba(0,0,0,0.75); color: var(--accent-amber); padding: 3px 8px; border-radius: var(--radius-sm); font-size: 0.75rem; font-weight: 700;">
                    <i class="fa-solid fa-star"></i> ${city.rating || 4.8}
                  </span>
                </div>
                <div style="position: absolute; bottom: 10px; left: 12px; background: rgba(0,0,0,0.8); color: #fff; padding: 3px 8px; border-radius: var(--radius-sm); font-size: 0.75rem; font-weight: 600; z-index: 2;">
                  <i class="fa-solid fa-location-dot"></i> ${city.state || city.region || 'India'}
                </div>
              </div>
              <div style="padding: 18px; display: flex; flex-direction: column; flex: 1;">
                <div style="display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 6px;">
                  <h3 style="font-size: 1.2rem; font-weight: 800;">${city.name}</h3>
                  <span style="font-size: 0.8rem; color: var(--text-muted);">${city.region || ''}</span>
                </div>
                <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.5; margin-bottom: 12px; flex: 1;">
                  ${city.description}
                </p>

                <div style="background: var(--bg-subtle); padding: 8px 10px; border-radius: var(--radius-sm); font-size: 0.75rem; margin-bottom: 14px; display: flex; justify-content: space-between;">
                  <span><strong>Best Time:</strong> ${city.best_time || 'Oct – Mar'}</span>
                  <span><strong>Avg Budget:</strong> ${city.average_budget || '₹3,500/day'}</span>
                </div>

                <div style="display: flex; justify-content: space-between; align-items: center; border-top: 1px solid var(--border-subtle); padding-top: 12px;">
                  <a href="#/discovery?cityId=${city.id}&q=${encodeURIComponent(city.name)}" class="btn btn-outline btn-sm">
                    <i class="fa-solid fa-eye"></i> View Details
                  </a>
                  <button class="btn btn-primary btn-sm btn-quick-add-trip" data-city-id="${city.id}" data-city-name="${city.name}">
                    <i class="fa-solid fa-plus"></i> Add to Trip
                  </button>
                </div>
              </div>
            </div>
          `).join('')}
        </div>
      </section>
    </div>
  `;
}

function initDashboardBanner() {
  const slides = document.querySelectorAll('.hero-slide');
  const dots = document.querySelectorAll('.banner-dot');
  if (!slides || slides.length === 0) return;

  const showSlide = (index) => {
    currentSlideIndex = (index + BANNER_SLIDES.length) % BANNER_SLIDES.length;
    slides.forEach((s, idx) => {
      s.style.opacity = idx === currentSlideIndex ? '1' : '0';
      if (idx === currentSlideIndex) s.classList.add('active');
      else s.classList.remove('active');
    });
    dots.forEach((d, idx) => {
      if (idx === currentSlideIndex) {
        d.style.background = 'var(--primary)';
        d.style.width = '24px';
      } else {
        d.style.background = 'rgba(255,255,255,0.5)';
        d.style.width = '8px';
      }
    });
  };

  const nextSlide = () => showSlide(currentSlideIndex + 1);
  const prevSlide = () => showSlide(currentSlideIndex - 1);

  if (bannerInterval) clearInterval(bannerInterval);
  bannerInterval = setInterval(nextSlide, 5000);

  const prevBtn = document.getElementById('banner-prev-btn');
  const nextBtn = document.getElementById('banner-next-btn');

  if (prevBtn) {
    prevBtn.onclick = () => {
      clearInterval(bannerInterval);
      prevSlide();
      bannerInterval = setInterval(nextSlide, 5000);
    };
  }
  if (nextBtn) {
    nextBtn.onclick = () => {
      clearInterval(bannerInterval);
      nextSlide();
      bannerInterval = setInterval(nextSlide, 5000);
    };
  }

  dots.forEach(dot => {
    dot.onclick = () => {
      const idx = parseInt(dot.getAttribute('data-index'), 10);
      clearInterval(bannerInterval);
      showSlide(idx);
      bannerInterval = setInterval(nextSlide, 5000);
    };
  });

  // Handle Quick Add to Trip button on dashboard cards
  document.querySelectorAll('.btn-quick-add-trip').forEach(btn => {
    btn.onclick = async () => {
      const cityId = btn.getAttribute('data-city-id');
      const cityName = btn.getAttribute('data-city-name');

      if (!State.user) {
        showToast('Please log in to add destinations to your trip', 'info');
        window.location.hash = '#/login';
        return;
      }

      const trips = await API.get('/api/trips');
      if (trips.length === 0) {
        showToast('Create a trip first to add stops!', 'info');
        window.location.hash = '#/create-trip';
        return;
      }

      showModal({
        title: `Add ${cityName} to Trip`,
        contentHtml: `
          <form id="dash-add-stop-form">
            <div class="form-group">
              <label class="form-label" for="dash-select-trip">Select Target Trip</label>
              <select id="dash-select-trip" class="form-select">
                ${trips.map(t => `<option value="${t.id}" data-start="${t.start_date}" data-end="${t.end_date}">${t.name} (${t.start_date} to ${t.end_date})</option>`).join('')}
              </select>
            </div>
            <div class="form-grid-2">
              <div class="form-group">
                <label class="form-label" for="dash-stop-start">Arrival Date</label>
                <input type="date" id="dash-stop-start" class="form-input" value="${trips[0].start_date}" required>
              </div>
              <div class="form-group">
                <label class="form-label" for="dash-stop-end">Departure Date</label>
                <input type="date" id="dash-stop-end" class="form-input" value="${trips[0].end_date}" required>
              </div>
            </div>
          </form>
        `,
        footerHtml: `
          <button class="btn btn-outline close-modal-btn">Cancel</button>
          <button class="btn btn-primary" id="dash-confirm-add-stop">Add to Trip</button>
        `,
        onOpen: (modalEl, closeModal) => {
          const tripSelect = modalEl.querySelector('#dash-select-trip');
          tripSelect.onchange = () => {
            const opt = tripSelect.selectedOptions[0];
            modalEl.querySelector('#dash-stop-start').value = opt.getAttribute('data-start');
            modalEl.querySelector('#dash-stop-end').value = opt.getAttribute('data-end');
          };

          modalEl.querySelector('#dash-confirm-add-stop').onclick = async () => {
            const tripId = tripSelect.value;
            const start_date = modalEl.querySelector('#dash-stop-start').value;
            const end_date = modalEl.querySelector('#dash-stop-end').value;

            try {
              await API.post(`/api/trips/${tripId}/stops`, { city_id: cityId, start_date, end_date });
              showToast(`${cityName} added to your itinerary!`, 'success');
              closeModal();
              window.location.hash = `#/trips/${tripId}/builder`;
            } catch (err) {
              showToast(err.message, 'error');
            }
          };
        }
      });
    };
  });
}
