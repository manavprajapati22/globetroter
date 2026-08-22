import { State } from '../state.js';
import { API } from '../api.js';
import { renderEmptyState } from '../components/empty_state.js';

export async function renderDashboardView() {
  const user = State.user;
  const greetingName = user ? user.first_name : 'Explorer';

  let recentTrips = [];
  let popularCities = [];

  try {
    if (user) {
      recentTrips = await API.get('/api/trips');
    }
    popularCities = await API.get('/api/cities', { limit: 6 });
  } catch (err) {
    console.error('Error fetching dashboard data:', err);
  }

  const upcomingCount = recentTrips.filter(t => t.status === 'upcoming' || t.status === 'planning').length;
  const totalBudgetSpent = recentTrips.reduce((acc, t) => acc + (t.total_estimated_cost || 0), 0);

  return `
    <div>
      <!-- Hero Banner -->
      <section class="hero-banner">
        <div class="hero-bg-accent"></div>
        <div class="hero-content">
          <div class="hero-tag">
            <i class="fa-solid fa-plane-departure"></i> Multi-City Travel Workspace
          </div>
          <h1 class="hero-title">Where to next, ${greetingName}?</h1>
          <p class="hero-subtitle">
            Seamlessly build multi-city itineraries, discover world-class sights and gastronomy, keep budgets visible, and share your adventures.
          </p>
          <div class="hero-actions">
            <a href="#/create-trip" class="btn btn-primary btn-lg">
              <i class="fa-solid fa-plus"></i> Plan New Trip
            </a>
            <a href="#/discovery" class="btn btn-outline btn-lg" style="color: #fff; border-color: rgba(255,255,255,0.4);">
              <i class="fa-solid fa-compass"></i> Explore Destinations
            </a>
          </div>
        </div>
      </section>

      <!-- Dashboard KPI Summary for Logged-In Users -->
      ${user ? `
        <div class="budget-kpi-grid">
          <div class="metric-card">
            <span class="metric-label">Active / Upcoming Trips</span>
            <span class="metric-value">${upcomingCount}</span>
            <span class="metric-subtext">Trips currently in planning</span>
          </div>
          <div class="metric-card">
            <span class="metric-label">Total Planned Trips</span>
            <span class="metric-value">${recentTrips.length}</span>
            <span class="metric-subtext">Created across all regions</span>
          </div>
          <div class="metric-card">
            <span class="metric-label">Estimated Total Budget</span>
            <span class="metric-value">$${totalBudgetSpent.toLocaleString()}</span>
            <span class="metric-subtext">Aggregated across itineraries</span>
          </div>
          <div class="metric-card">
            <span class="metric-label">Platform Inspiration</span>
            <span class="metric-value">14+</span>
            <span class="metric-subtext">Global curated city guides</span>
          </div>
        </div>
      ` : ''}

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
                  <div class="trip-card-cover" style="background-image: url('${trip.cover_photo_url || 'https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=800&q=80'}')">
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
                      ${trip.destinations.map(d => `<span class="dest-pill"><i class="fa-solid fa-location-dot"></i> ${d}</span>`).join('')}
                    </div>
                    <div class="trip-card-footer">
                      <div class="trip-metric-item">
                        <i class="fa-solid fa-wallet"></i>
                        <span>$${(trip.total_estimated_cost || 0).toLocaleString()}</span>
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

      <!-- Recommended Destinations Carousel / Grid -->
      <section style="margin-bottom: 40px;">
        <div class="section-header">
          <div>
            <h2 class="section-title">Trending Global Destinations</h2>
            <p style="color: var(--text-muted); font-size: 0.85rem;">Curated cities with iconic sights, gastronomy, and culture</p>
          </div>
          <a href="#/discovery" class="section-link">Explore All Cities <i class="fa-solid fa-chevron-right"></i></a>
        </div>

        <div class="grid-3">
          ${popularCities.map(city => `
            <div class="card card-hoverable" style="padding: 0; overflow: hidden; display: flex; flex-direction: column;">
              <div style="height: 180px; width: 100%; background-image: url('${city.image_url}'); background-size: cover; background-position: center; position: relative;">
                <div style="position: absolute; top: 12px; right: 12px; background: rgba(0,0,0,0.6); color: #fff; padding: 3px 8px; border-radius: var(--radius-sm); font-size: 0.75rem; font-weight: 600;">
                  ${city.cost_index} • Score: ${city.popularity_score}
                </div>
              </div>
              <div style="padding: 18px; display: flex; flex-direction: column; flex: 1;">
                <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 6px;">
                  <h3 style="font-size: 1.15rem; font-weight: 700;">${city.name}</h3>
                  <span style="font-size: 0.8rem; color: var(--text-muted);">${city.country}</span>
                </div>
                <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.5; margin-bottom: 16px; flex: 1;">
                  ${city.description}
                </p>
                <div style="display: flex; justify-content: space-between; align-items: center; border-top: 1px solid var(--border-subtle); padding-top: 12px;">
                  <span style="font-size: 0.8rem; color: var(--text-muted);"><i class="fa-solid fa-tag"></i> ${city.region}</span>
                  <a href="#/discovery?city=${encodeURIComponent(city.name)}" class="btn btn-outline btn-sm">Explore Activities</a>
                </div>
              </div>
            </div>
          `).join('')}
        </div>
      </section>
    </div>
  `;
}
