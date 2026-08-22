import { API } from '../api.js';
import { State } from '../state.js';
import { renderEmptyState } from '../components/empty_state.js';

export async function renderItineraryView(tripId) {
  let trip = null;
  try {
    trip = await API.get(`/api/trips/${tripId}`);
    State.setActiveTrip(trip);
  } catch (err) {
    console.error('Error fetching itinerary:', err);
    return `<div class="card">${renderEmptyState({ icon: 'fa-triangle-exclamation', title: 'Trip Not Found', description: 'Could not load itinerary data.' })}</div>`;
  }

  // Calculate all days from trip start_date to end_date
  const d1 = new Date(trip.start_date);
  const d2 = new Date(trip.end_date);
  const days = [];
  let current = new Date(d1);
  while (current <= d2) {
    days.push(current.toISOString().split('T')[0]);
    current.setDate(current.getDate() + 1);
  }

  // Map activities and city to each date
  const dayMap = {};
  days.forEach(dayStr => {
    dayMap[dayStr] = {
      date: dayStr,
      city: null,
      stop: null,
      activities: []
    };
  });

  (trip.stops || []).forEach(stop => {
    let sDate = new Date(stop.start_date);
    let eDate = new Date(stop.end_date);
    let cur = new Date(sDate);
    while (cur <= eDate) {
      const dStr = cur.toISOString().split('T')[0];
      if (dayMap[dStr]) {
        dayMap[dStr].city = stop.city;
        dayMap[dStr].stop = stop;
      }
      cur.setDate(cur.getDate() + 1);
    }

    (stop.activities || []).forEach(act => {
      if (dayMap[act.date]) {
        dayMap[act.date].activities.push(act);
      }
    });
  });

  return `
    <div>
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
        <div>
          <h1 style="font-size: 1.8rem; font-weight: 800; letter-spacing: -0.02em;">Day-by-Day Itinerary</h1>
          <p style="color: var(--text-muted); font-size: 0.9rem;">Chronological schedule for ${trip.name}</p>
        </div>
        <div style="display: flex; gap: 8px;">
          <a href="#/trips/${trip.id}/builder" class="btn btn-outline btn-sm"><i class="fa-solid fa-list-check"></i> Edit in Builder</a>
          <a href="#/trips/${trip.id}/calendar" class="btn btn-primary btn-sm"><i class="fa-solid fa-timeline"></i> Switch to Timeline</a>
        </div>
      </div>

      <div style="display: flex; flex-direction: column; gap: 20px;">
        ${days.map((dayStr, idx) => {
          const dayInfo = dayMap[dayStr];
          const dateObj = new Date(dayStr + 'T00:00:00');
          const dayName = dateObj.toLocaleDateString('en-US', { weekday: 'long', month: 'short', day: 'numeric' });
          const cityName = dayInfo.city ? dayInfo.city.name : 'In Transit / Flexible';
          const country = dayInfo.city ? dayInfo.city.country : '';

          return `
            <div class="card" style="padding: 24px;">
              <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; padding-bottom: 12px; border-bottom: 1px solid var(--border-subtle); flex-wrap: wrap; gap: 10px;">
                <div style="display: flex; align-items: center; gap: 12px;">
                  <div style="width: 36px; height: 36px; border-radius: var(--radius-md); background: var(--primary-light); color: var(--primary-text); display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 0.95rem;">
                    D${idx + 1}
                  </div>
                  <div>
                    <h3 style="font-size: 1.15rem; font-weight: 700;">${dayName}</h3>
                    <div style="font-size: 0.8rem; color: var(--text-muted);"><i class="fa-solid fa-location-dot"></i> ${cityName}${country ? ', ' + country : ''}</div>
                  </div>
                </div>

                <div style="display: flex; align-items: center; gap: 8px;">
                  <span class="badge" style="background: var(--bg-subtle); color: var(--text-secondary); font-size: 0.8rem;">
                    ${dayInfo.activities.length} ${dayInfo.activities.length === 1 ? 'Activity' : 'Activities'}
                  </span>
                </div>
              </div>

              <!-- Day Activities -->
              <div style="display: flex; flex-direction: column; gap: 12px;">
                ${dayInfo.activities.length === 0 ? `
                  <div style="padding: 16px; text-align: center; color: var(--text-muted); font-size: 0.85rem; background: var(--bg-subtle); border-radius: var(--radius-md);">
                    No activities scheduled for Day ${idx + 1}. <a href="#/trips/${trip.id}/builder" style="color: var(--primary); font-weight: 600;">+ Add in Builder</a>
                  </div>
                ` : dayInfo.activities.map(act => `
                  <div style="display: flex; align-items: center; justify-content: space-between; padding: 12px 16px; background: var(--bg-subtle); border-radius: var(--radius-md); border-left: 4px solid var(--primary); gap: 16px;">
                    <div style="display: flex; align-items: center; gap: 14px;">
                      <div style="font-size: 0.85rem; font-weight: 700; color: var(--text-secondary); min-width: 80px;">
                        ${act.start_time ? `<i class="fa-regular fa-clock"></i> ${act.start_time}` : '<i class="fa-regular fa-sun"></i> Anytime'}
                      </div>
                      <div>
                        <div style="font-weight: 700; font-size: 0.95rem;">${act.title}</div>
                        ${act.description ? `<div style="font-size: 0.8rem; color: var(--text-muted); margin-top: 2px;">${act.description}</div>` : ''}
                      </div>
                    </div>

                    <div style="display: flex; align-items: center; gap: 12px;">
                      <span class="dest-pill">${act.category}</span>
                      <span style="font-weight: 700; font-size: 0.9rem; min-width: 60px; text-align: right;">
                        ${act.estimated_cost > 0 ? `$${act.estimated_cost.toFixed(2)}` : 'Free'}
                      </span>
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
