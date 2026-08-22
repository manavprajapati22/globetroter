import { API } from '../api.js';
import { State } from '../state.js';
import { showToast } from '../components/toast.js';
import { showModal } from '../components/modal.js';
import { renderEmptyState } from '../components/empty_state.js';

let categoryChartInstance = null;
let dailyChartInstance = null;

export async function renderBudgetView(tripId) {
  let budget = null;
  let trip = null;

  try {
    trip = await API.get(`/api/trips/${tripId}`);
    budget = await API.get(`/api/trips/${tripId}/budget`);
    State.setActiveTrip(trip);
  } catch (err) {
    console.error('Error fetching budget:', err);
    return `<div class="card">${renderEmptyState({ icon: 'fa-triangle-exclamation', title: 'Trip Not Found', description: 'Could not load budget data.' })}</div>`;
  }

  return `
    <div>
      <div class="section-header" style="margin-bottom: 20px;">
        <div>
          <h1 style="font-size: 1.8rem; font-weight: 800; letter-spacing: -0.02em;">Trip Budget & Cost Analytics</h1>
          <p style="color: var(--text-muted); font-size: 0.9rem;">Aggregated expenses, daily averages, and category breakdowns for ${trip.name}</p>
        </div>
        <div style="display: flex; gap: 8px;">
          <button class="btn btn-primary" id="btn-add-cost">
            <i class="fa-solid fa-plus"></i> Add Expense
          </button>
        </div>
      </div>

      <!-- Over-budget Warning Alert Banner -->
      ${budget.is_over_budget ? `
        <div class="alert-banner">
          <i class="fa-solid fa-triangle-exclamation" style="font-size: 1.2rem;"></i>
          <div>
            <strong>Budget Threshold Alert:</strong>
            ${budget.budget_threshold && budget.total_cost > budget.budget_threshold ? ` Total estimated expenses ($${budget.total_cost.toLocaleString()}) exceed your set trip target ($${budget.budget_threshold.toLocaleString()}).` : ''}
            ${budget.over_budget_days && budget.over_budget_days.length > 0 ? ` Daily budget limit exceeded on: ${budget.over_budget_days.join(', ')}.` : ''}
          </div>
        </div>
      ` : ''}

      <!-- Top KPI Metric Cards -->
      <div class="budget-kpi-grid">
        <div class="metric-card">
          <span class="metric-label">Total Estimated Cost</span>
          <span class="metric-value">$${budget.total_cost.toLocaleString()}</span>
          <span class="metric-subtext">${budget.costs.length} recorded line items</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">Average Cost / Day</span>
          <span class="metric-value">$${budget.average_cost_per_day.toLocaleString()}</span>
          <span class="metric-subtext">Across ${budget.total_days} total journey days</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">Trip Budget Limit</span>
          <span class="metric-value">${budget.budget_threshold ? `$${budget.budget_threshold.toLocaleString()}` : 'None set'}</span>
          <span class="metric-subtext">${budget.budget_threshold ? (budget.total_cost <= budget.budget_threshold ? 'Within budget bounds' : 'Over budget target') : 'Add threshold in settings'}</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">Largest Category</span>
          <span class="metric-value" style="font-size: 1.4rem; text-transform: capitalize;">
            ${getTopCategoryName(budget.category_totals)}
          </span>
          <span class="metric-subtext">$${getTopCategoryAmount(budget.category_totals).toLocaleString()} planned spend</span>
        </div>
      </div>

      <!-- Visual Charts Grid (Chart.js) -->
      <div class="grid-2" style="margin-bottom: 32px;">
        <!-- Category Doughnut Chart -->
        <div class="chart-card">
          <div class="chart-header">
            <h3 style="font-size: 1.1rem; font-weight: 700;">Expense Breakdown by Category</h3>
            <span style="font-size: 0.8rem; color: var(--text-muted);">Percent Distribution</span>
          </div>
          <div class="chart-container">
            <canvas id="category-chart-canvas"></canvas>
          </div>
        </div>

        <!-- Daily Spend Bar Chart -->
        <div class="chart-card">
          <div class="chart-header">
            <h3 style="font-size: 1.1rem; font-weight: 700;">Daily Expenditure Timeline</h3>
            <span style="font-size: 0.8rem; color: var(--text-muted);">$ Spend per Day</span>
          </div>
          <div class="chart-container">
            <canvas id="daily-chart-canvas"></canvas>
          </div>
        </div>
      </div>

      <!-- Cost Entries Data Table -->
      <div class="card" style="padding: 24px;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 18px;">
          <div>
            <h3 style="font-size: 1.2rem; font-weight: 700;">Detailed Cost Entries</h3>
            <p style="color: var(--text-muted); font-size: 0.85rem;">All transport, stay, activity, and meal cost items</p>
          </div>
          <button class="btn btn-outline btn-sm" id="btn-add-cost-table"><i class="fa-solid fa-plus"></i> Add Item</button>
        </div>

        <div class="data-table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Description</th>
                <th>Category</th>
                <th>Source</th>
                <th>Amount</th>
                <th style="text-align: right;">Actions</th>
              </tr>
            </thead>
            <tbody>
              ${budget.costs.length === 0 ? `
                <tr>
                  <td colspan="6" style="text-align: center; padding: 24px; color: var(--text-muted);">
                    No cost entries added yet. Click "Add Expense" to track your flight, hotel, and meal estimates.
                  </td>
                </tr>
              ` : budget.costs.map(c => `
                <tr>
                  <td><i class="fa-regular fa-calendar" style="color: var(--text-muted);"></i> ${c.date || 'Flexible'}</td>
                  <td><strong>${c.description}</strong></td>
                  <td><span class="dest-pill" style="text-transform: capitalize;">${c.category}</span></td>
                  <td><span style="font-size: 0.75rem; color: var(--text-muted); text-transform: uppercase;">${c.source}</span></td>
                  <td><strong style="color: var(--text-primary);">$${c.amount.toFixed(2)}</strong></td>
                  <td style="text-align: right;">
                    <button class="icon-btn btn-edit-cost" data-id="${c.id}" title="Edit"><i class="fa-solid fa-pen-to-square"></i></button>
                    <button class="icon-btn btn-delete-cost" data-id="${c.id}" title="Delete" style="color: var(--accent-rose);"><i class="fa-solid fa-trash-can"></i></button>
                  </td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  `;
}

function getTopCategoryName(catTotals) {
  let topCat = 'None';
  let topVal = -1;
  Object.entries(catTotals || {}).forEach(([cat, val]) => {
    if (val > topVal && val > 0) {
      topVal = val;
      topCat = cat;
    }
  });
  return topCat;
}

function getTopCategoryAmount(catTotals) {
  return Math.max(...Object.values(catTotals || {}), 0);
}

export function initBudgetEvents(container, tripId, router) {
  const refreshBudget = async () => {
    const html = await renderBudgetView(tripId);
    container.innerHTML = html;
    initBudgetEvents(container, tripId, router);
  };

  // Render Chart.js
  renderCharts(tripId);

  // Add Cost Modal
  const openAddCostModal = async () => {
    const trip = State.activeTrip || await API.get(`/api/trips/${tripId}`);

    showModal({
      title: 'Add Trip Expense',
      contentHtml: `
        <form id="add-cost-modal-form">
          <div class="form-group">
            <label class="form-label" for="cost-desc">Expense Description *</label>
            <input type="text" id="cost-desc" class="form-input" placeholder="e.g. Flight from JFK to Tokyo, 3-Night Boutique Hotel..." required>
          </div>

          <div class="form-grid-2">
            <div class="form-group">
              <label class="form-label" for="cost-category">Category *</label>
              <select id="cost-category" class="form-select" required>
                <option value="transport">Transport (Flights, Train, Metro)</option>
                <option value="stay">Stay (Hotels, Ryokans, Villas)</option>
                <option value="activities">Activities & Tickets</option>
                <option value="meals">Meals & Dining</option>
                <option value="other">Other / Miscellaneous</option>
              </select>
            </div>
            <div class="form-group">
              <label class="form-label" for="cost-amount">Amount ($ USD) *</label>
              <input type="number" id="cost-amount" class="form-input" placeholder="0.00" min="0" step="0.5" required>
            </div>
          </div>

          <div class="form-grid-2">
            <div class="form-group">
              <label class="form-label" for="cost-date">Date (Optional)</label>
              <input type="date" id="cost-date" class="form-input" min="${trip.start_date}" max="${trip.end_date}" value="${trip.start_date}">
            </div>
            <div class="form-group">
              <label class="form-label" for="cost-stop">Attach to Stop (Optional)</label>
              <select id="cost-stop" class="form-select">
                <option value="">General Trip Level</option>
                ${(trip.stops || []).map(s => `<option value="${s.id}">${s.city ? s.city.name : 'Stop'}</option>`).join('')}
              </select>
            </div>
          </div>
        </form>
      `,
      footerHtml: `
        <button class="btn btn-outline close-modal-btn">Cancel</button>
        <button class="btn btn-primary" id="save-cost-btn">Add Expense</button>
      `,
      onOpen: (modalEl, closeModal) => {
        modalEl.querySelector('#save-cost-btn').addEventListener('click', async () => {
          const description = modalEl.querySelector('#cost-desc').value.trim();
          const category = modalEl.querySelector('#cost-category').value;
          const amount = parseFloat(modalEl.querySelector('#cost-amount').value) || 0.0;
          const date = modalEl.querySelector('#cost-date').value || null;
          const stop_id = modalEl.querySelector('#cost-stop').value || null;

          if (!description || amount <= 0) {
            showToast('Please provide a description and valid amount', 'error');
            return;
          }

          try {
            await API.post(`/api/trips/${tripId}/costs`, {
              description,
              category,
              amount,
              date,
              stop_id
            });
            showToast('Expense recorded successfully!', 'success');
            closeModal();
            refreshBudget();
          } catch (err) {
            showToast(err.message, 'error');
          }
        });
      }
    });
  };

  const addBtn = container.querySelector('#btn-add-cost');
  const addBtnTable = container.querySelector('#btn-add-cost-table');
  if (addBtn) addBtn.addEventListener('click', openAddCostModal);
  if (addBtnTable) addBtnTable.addEventListener('click', openAddCostModal);

  // Edit Cost
  container.querySelectorAll('.btn-edit-cost').forEach(btn => {
    btn.addEventListener('click', async () => {
      const costId = btn.getAttribute('data-id');
      const budget = await API.get(`/api/trips/${tripId}/budget`);
      const cost = budget.costs.find(c => c.id === costId);
      if (!cost) return;

      showModal({
        title: 'Edit Expense',
        contentHtml: `
          <form id="edit-cost-form">
            <div class="form-group">
              <label class="form-label" for="edit-cost-desc">Description</label>
              <input type="text" id="edit-cost-desc" class="form-input" value="${cost.description}" required>
            </div>
            <div class="form-grid-2">
              <div class="form-group">
                <label class="form-label" for="edit-cost-category">Category</label>
                <select id="edit-cost-category" class="form-select">
                  <option value="transport" ${cost.category === 'transport' ? 'selected' : ''}>Transport</option>
                  <option value="stay" ${cost.category === 'stay' ? 'selected' : ''}>Stay</option>
                  <option value="activities" ${cost.category === 'activities' ? 'selected' : ''}>Activities</option>
                  <option value="meals" ${cost.category === 'meals' ? 'selected' : ''}>Meals</option>
                  <option value="other" ${cost.category === 'other' ? 'selected' : ''}>Other</option>
                </select>
              </div>
              <div class="form-group">
                <label class="form-label" for="edit-cost-amount">Amount ($ USD)</label>
                <input type="number" id="edit-cost-amount" class="form-input" value="${cost.amount}" step="0.5" required>
              </div>
            </div>
          </form>
        `,
        footerHtml: `
          <button class="btn btn-outline close-modal-btn">Cancel</button>
          <button class="btn btn-primary" id="save-edit-cost-btn">Update Expense</button>
        `,
        onOpen: (modalEl, closeModal) => {
          modalEl.querySelector('#save-edit-cost-btn').addEventListener('click', async () => {
            const description = modalEl.querySelector('#edit-cost-desc').value.trim();
            const category = modalEl.querySelector('#edit-cost-category').value;
            const amount = parseFloat(modalEl.querySelector('#edit-cost-amount').value) || 0.0;

            try {
              await API.patch(`/api/trips/${tripId}/costs/${costId}`, { description, category, amount });
              showToast('Expense updated', 'success');
              closeModal();
              refreshBudget();
            } catch (err) {
              showToast(err.message, 'error');
            }
          });
        }
      });
    });
  });

  // Delete Cost
  container.querySelectorAll('.btn-delete-cost').forEach(btn => {
    btn.addEventListener('click', async () => {
      const costId = btn.getAttribute('data-id');
      try {
        await API.delete(`/api/trips/${tripId}/costs/${costId}`);
        showToast('Expense removed', 'info');
        refreshBudget();
      } catch (err) {
        showToast(err.message, 'error');
      }
    });
  });
}

async function renderCharts(tripId) {
  try {
    const budget = await API.get(`/api/trips/${tripId}/budget`);
    
    // Clean up previous charts if existing
    if (categoryChartInstance) categoryChartInstance.destroy();
    if (dailyChartInstance) dailyChartInstance.destroy();

    // 1. Category Breakdown Doughnut Chart
    const catCanvas = document.getElementById('category-chart-canvas');
    if (catCanvas) {
      const catLabels = ['Transport', 'Stay', 'Activities', 'Meals', 'Other'];
      const catData = [
        budget.category_totals.transport || 0,
        budget.category_totals.stay || 0,
        budget.category_totals.activities || 0,
        budget.category_totals.meals || 0,
        budget.category_totals.other || 0
      ];

      categoryChartInstance = new Chart(catCanvas, {
        type: 'doughnut',
        data: {
          labels: catLabels,
          datasets: [{
            data: catData,
            backgroundColor: [
              '#0284c7', // Sky Blue
              '#8b5cf6', // Purple
              '#10b981', // Emerald
              '#f59e0b', // Amber
              '#94a3b8'  // Gray
            ],
            borderWidth: 2,
            borderColor: 'transparent'
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              position: 'bottom',
              labels: { boxWidth: 12, font: { family: 'Plus Jakarta Sans', size: 12 } }
            }
          }
        }
      });
    }

    // 2. Daily Spend Bar Chart
    const dailyCanvas = document.getElementById('daily-chart-canvas');
    if (dailyCanvas) {
      const dailyLabels = (budget.daily_spends || []).map(d => d.date.split('-').slice(1).join('/'));
      const dailyTotals = (budget.daily_spends || []).map(d => d.total);
      const isOverFlags = (budget.daily_spends || []).map(d => d.is_over_budget);

      dailyChartInstance = new Chart(dailyCanvas, {
        type: 'bar',
        data: {
          labels: dailyLabels,
          datasets: [{
            label: 'Daily Spend ($)',
            data: dailyTotals,
            backgroundColor: isOverFlags.map(over => over ? '#f43f5e' : '#0284c7'),
            borderRadius: 6
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: {
              beginAtZero: true,
              ticks: { callback: (val) => `$${val}` }
            }
          },
          plugins: {
            legend: { display: false }
          }
        }
      });
    }
  } catch (e) {
    console.error('Error drawing budget charts:', e);
  }
}
