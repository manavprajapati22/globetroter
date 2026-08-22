// Empty State Presentation Helper
export function renderEmptyState({ icon = 'fa-compass', title, description, actionText, actionRoute, actionCallback }) {
  return `
    <div class="card text-center" style="padding: 48px 24px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 12px;">
      <div style="width: 60px; height: 60px; border-radius: 50%; background: var(--primary-light); color: var(--primary-text); display: flex; align-items: center; justify-content: center; font-size: 1.6rem; margin-bottom: 8px;">
        <i class="fa-solid ${icon}"></i>
      </div>
      <h3 style="font-size: 1.2rem; font-weight: 700;">${title}</h3>
      <p style="color: var(--text-muted); max-width: 420px; font-size: 0.9rem; margin-bottom: 12px;">${description}</p>
      ${actionText ? `
        <a ${actionRoute ? `href="${actionRoute}"` : ''} class="btn btn-primary btn-sm ${actionCallback ? 'empty-state-action' : ''}">
          <i class="fa-solid fa-plus"></i> ${actionText}
        </a>
      ` : ''}
    </div>
  `;
}
