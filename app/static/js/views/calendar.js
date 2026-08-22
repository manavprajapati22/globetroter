import { API } from '../api.js';
import { State } from '../state.js';
import { renderEmptyState } from '../components/empty_state.js';

export async function renderCalendarView(tripId) {
  let trip = null;
  try {
    trip = await API.get(`/api/trips/${tripId}`);
    State.setActiveTrip(trip);
  } catch (err) {
    console.error('Error fetching calendar:', err);
    return `<div class="card">${renderEmptyState({ icon: 'fa-triangle-exclamation', title: 'Trip Not Found', description: 'Could not load calendar data.' })}</div>`;
  }

  // Calculate days
  const d1 = new Date(trip.start_date);
  const d2 = new Date(trip.end_date);
  const days = [];
  let current = new Date(d1);
  while (current <= d2) {
    days.push(current.toISOString().split('T')[0]);
    current.setDate(current.getDate() + 1);
  }

  // Map activities by day
  const actsByDate = {};
  (trip.stops || []).forEach(stop => {
    (stop.activities || []).forEach(a => {
      if (!actsByDate[a.date]) actsByDate[a.date] = [];
      actsByDate[a.date].push({ ...a, cityName: stop.city ? stop.city.name : 'Destination' });
    });
  });

  return `
    <div>
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
        <div>
          <h1 style="font-size: 1.8rem; font-weight: 800; letter-spacing: -0.02em;">Interactive Timeline & Calendar</h1>
          <p style="color: var(--text-muted); font-size: 0.9rem;">Visual timeline grid for ${trip.name} (${trip.start_date} to ${trip.end_date})</p>
        </div>
        <div style="display: flex; gap: 8px;">
          <a href="#/trips/${trip.id}/itinerary" class="btn btn-outline btn-sm"><i class="fa-solid fa-list"></i> Day List View</a>
          <a href="#/trips/${trip.id}/builder" class="btn btn-primary btn-sm"><i class="fa-solid fa-list-check"></i> Edit in Builder</a>
        </div>
      </div>

      <!-- Calendar / Timeline Grid -->
      <div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px;">
        ${days.map((dayStr, idx) => {
          const dateObj = new Date(dayStr + 'T00:00:00');
          const dayTitle = dateObj.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
          const acts = actsByDate[dayStr] || [];

          return `
            <div class="card" style="padding: 16px; display: flex; flex-direction: column; min-height: 220px;">
              <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; padding-bottom: 8px; border-bottom: 1px solid var(--border-subtle);">
                <div>
                  <span style="font-weight: 800; font-size: 0.95rem;">Day ${idx + 1}</span>
                  <div style="font-size: 0.75rem; color: var(--text-muted);">${dayTitle}</div>
                </div>
                <span class="badge badge-upcoming">${acts.length} acts</span>
              </div>

              <div style="display: flex; flex-direction: column; gap: 8px; flex: 1;">
                ${acts.length === 0 ? `
                  <div style="flex: 1; display: flex; align-items: center; justify-content: center; color: var(--text-muted); font-size: 0.8rem; font-style: italic;">
                    Free day / No events
                  </div>
                ` : acts.map(act => `
                  <div style="background: var(--bg-subtle); padding: 8px 10px; border-radius: var(--radius-sm); font-size: 0.8rem; border-left: 3px solid var(--primary);">
                    <div style="font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">${act.title}</div>
                    <div style="display: flex; justify-content: space-between; align-items: center; color: var(--text-muted); font-size: 0.7rem; margin-top: 4px;">
                      <span>${act.start_time || 'All day'} • ${act.cityName}</span>
                      <span style="font-weight: 600; color: var(--text-primary);">$${act.estimated_cost}</span>
                    </div>
                  </div>
                `).join('')}
              </div>
            </div>
          `;
        }).join('')}
      </div>
    </div>
  `;
}
