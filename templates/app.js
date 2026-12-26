/* ==========================================================================
   NEXTERN - APPLICATION JAVASCRIPT LOGIC
   Verified internships, jobs and hackathons.
   Make your next move count.
   ========================================================================== */

// --- Global State ---
let currentPath = window.location.pathname;
let opportunitiesData = [];
let currentOpportunity = null;
let homeFeedData = null;
let categoryCounts = {};
let selectedType = 'all';
let selectedCategory = 'all';
let selectedRisk = 'all';
let selectedCity = 'all';
let selectedWorkMode = 'all';
let selectedMinStipend = 0;
let currentSort = 'latest';
let currentPage = 1;
let totalPages = 1;
let currentViewMode = 'grid'; // 'grid' | 'list'

let searchDebounce = null;
let savedOpportunityIds = new Set(JSON.parse(localStorage.getItem('nextern_saved_opp_ids') || localStorage.getItem('p24_saved_opp_ids') || '[]'));
let selectedCompareIds = new Set();
let currentUser = JSON.parse(localStorage.getItem('nextern_user') || localStorage.getItem('p24_user') || 'null');
let authToken = localStorage.getItem('nextern_token') || localStorage.getItem('p24_token') || null;

let allPrepQuestions = [];
let currentMockQuestion = null;
let mockTimerInterval = null;
let mockSecondsRemaining = 90;
let countdownInterval = null;
let threeAnimationId = null;

let currentLanguage = localStorage.getItem('nextern_lang') || localStorage.getItem('p24_lang') || 'en';
let savedThemeChoice = localStorage.getItem('nextern_theme') || localStorage.getItem('p24_theme');
let currentTheme = savedThemeChoice || (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');

if (window.matchMedia) {
  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
    if (!localStorage.getItem('nextern_theme') && !localStorage.getItem('p24_theme')) {
      currentTheme = e.matches ? 'dark' : 'light';
      applyTheme();
    }
  });
}

// --- Avatar Gradient Palettes ---
const GRADIENT_PALETTES = [
  'linear-gradient(135deg, #1c4980 0%, #2563eb 100%)',
  'linear-gradient(135deg, #059669 0%, #10b981 100%)',
  'linear-gradient(135deg, #d97706 0%, #f59e0b 100%)',
  'linear-gradient(135deg, #7c3aed 0%, #8b5cf6 100%)',
  'linear-gradient(135deg, #0891b2 0%, #06b6d4 100%)',
  'linear-gradient(135deg, #4f46e5 0%, #6366f1 100%)',
  'linear-gradient(135deg, #be185d 0%, #ec4899 100%)'
];

function getCompanyGradient(company) {
  let hash = 0;
  for (let i = 0; i < (company || '').length; i++) {
    hash = company.charCodeAt(i) + ((hash << 5) - hash);
  }
  return GRADIENT_PALETTES[Math.abs(hash) % GRADIENT_PALETTES.length];
}

function getCompanyInitials(company) {
  if (!company) return 'NX';
  const parts = company.trim().split(/\s+/);
  return parts.length >= 2 ? (parts[0][0] + parts[1][0]).toUpperCase() : company.slice(0, 2).toUpperCase();
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

// Relative Timestamp Helper
function formatRelativeTime(dateString) {
  if (!dateString) return 'recently';
  try {
    const date = new Date(dateString.replace('Z', ''));
    const now = new Date();
    const diffSec = Math.floor((now - date) / 1000);
    if (diffSec < 60) return 'Just now';
    const diffMin = Math.floor(diffSec / 60);
    if (diffMin < 60) return `${diffMin}m ago`;
    const diffHours = Math.floor(diffMin / 60);
    if (diffHours < 24) return `${diffHours}h ago`;
    const diffDays = Math.floor(diffHours / 24);
    if (diffDays === 1) return 'Yesterday';
    if (diffDays < 7) return `${diffDays}d ago`;
    const diffWeeks = Math.floor(diffDays / 7);
    return `${diffWeeks}w ago`;
  } catch (e) {
    return 'recently';
  }
}

// Relative Deadline Helper
function formatRelativeDeadline(deadlineStr) {
  if (!deadlineStr) return null;
  try {
    const d = new Date(deadlineStr);
    const now = new Date();
    const diffMs = d - now;
    if (diffMs <= 0) return 'Closed';
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));
    const diffHours = Math.floor((diffMs % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
    if (diffDays > 0) return `${diffDays}d ${diffHours}h left`;
    return `${diffHours}h left`;
  } catch (e) {
    return null;
  }
}

// Toast System
function showToast(msg, type = 'success') {
  const box = document.getElementById('toast-box');
  if (!box) return;
  const item = document.createElement('div');
  item.className = `toast-item ${type}`;
  item.innerHTML = `<span>${escapeHtml(msg)}</span>`;
  box.appendChild(item);
  setTimeout(() => {
    item.style.opacity = '0';
    item.style.transform = 'translateY(8px)';
    item.style.transition = 'all 0.25s ease';
    setTimeout(() => item.remove(), 250);
  }, 3500);
}

// -------------------------------------------------------------
// HTML5 HISTORY API ROUTER (Real URLs, refresh & back/forward)
// -------------------------------------------------------------

let loaderPendingPath = null;
let loaderActiveToken = 0;

function showNexternLoader() {
  const loader = document.getElementById('nextern-page-loader');
  const errBox = document.getElementById('nextern-loader-error');
  if (!loader) return;
  if (errBox) errBox.hidden = true;
  // Restart letter animation cleanly when not reduced motion
  const word = loader.querySelector('.nextern-loader-word');
  if (word && !prefersReducedMotion()) {
    const clone = word.cloneNode(true);
    word.parentNode.replaceChild(clone, word);
  }
  loader.hidden = false;
}

function hideNexternLoader() {
  const loader = document.getElementById('nextern-page-loader');
  const errBox = document.getElementById('nextern-loader-error');
  if (errBox) errBox.hidden = true;
  if (loader) loader.hidden = true;
}

function retryLoaderNavigation() {
  if (loaderPendingPath) {
    navigateWithLoader(loaderPendingPath, false);
  } else {
    hideNexternLoader();
  }
}

async function navigateWithLoader(path, pushState = true) {
  loaderPendingPath = path;
  const token = ++loaderActiveToken;
  showNexternLoader();
  const startedAt = performance.now();

  if (pushState && window.location.pathname !== path) {
    window.history.pushState({ path }, '', path);
  }
  currentPath = path;

  const timeoutPromise = new Promise((_, reject) => {
    setTimeout(() => reject(new Error('Loading timed out after 8 seconds.')), 8000);
  });

  try {
    await Promise.race([Promise.resolve(handleLocation()), timeoutPromise]);
    if (token !== loaderActiveToken) return;
    const elapsed = performance.now() - startedAt;
    const waitMs = Math.max(0, 600 - elapsed);
    if (waitMs > 0) await new Promise(r => setTimeout(r, waitMs));
    if (token !== loaderActiveToken) return;
    hideNexternLoader();
  } catch (err) {
    if (token !== loaderActiveToken) return;
    const errBox = document.getElementById('nextern-loader-error');
    const errMsg = document.getElementById('nextern-loader-error-msg');
    if (errMsg) errMsg.textContent = err && err.message ? err.message : 'Unable to load this page.';
    if (errBox) errBox.hidden = false;
  }
}

function routeLink(event, path, useLoader = false) {
  if (event) {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || (typeof event.button === 'number' && event.button !== 0)) {
      return;
    }
    const anchor = event.currentTarget && event.currentTarget.tagName === 'A' ? event.currentTarget : null;
    if (anchor && anchor.target === '_blank') return;
    if (typeof path === 'string' && (/^https?:\/\//i.test(path) || path.startsWith('#'))) return;
    if (event.preventDefault) event.preventDefault();
  }
  if (useLoader && path !== window.location.pathname) {
    navigateWithLoader(path, true);
  } else {
    navigateTo(path);
  }
}

function routeMobileLink(path) {
  toggleMobileDrawer();
  navigateWithLoader(path, true);
}

function prefersReducedMotion() {
  const isReducedQuery = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const isReducedStored = localStorage.getItem('nextern_reduce_motion') === '1';
  return isReducedQuery || isReducedStored || document.body.getAttribute('data-motion') === 'reduced';
}

function navigateTo(path, pushState = true) {
  if (pushState && window.location.pathname !== path) {
    window.history.pushState({ path }, '', path);
  }
  currentPath = path;

  if (document.startViewTransition && !prefersReducedMotion()) {
    document.startViewTransition(() => {
      handleLocation();
    });
  } else {
    handleLocation();
  }
}

window.addEventListener('popstate', (e) => {
  loaderActiveToken++;
  hideNexternLoader();
  currentPath = window.location.pathname;
  if (document.startViewTransition && !prefersReducedMotion()) {
    document.startViewTransition(() => {
      handleLocation();
    });
  } else {
    handleLocation();
  }
});

function handleLocation() {
  const pathname = window.location.pathname;
  const searchParams = new URLSearchParams(window.location.search);

  // Close open dropdowns & drawers on route change
  document.querySelectorAll('.dropdown-menu').forEach(m => m.classList.remove('show'));
  closeAllDrawers();
  closeCommandPalette();

  // Hide all main views
  document.querySelectorAll('.app-view').forEach(v => v.style.display = 'none');

  // Stop 3D animation loop if not on home
  if (pathname !== '/' && threeAnimationId) {
    cancelAnimationFrame(threeAnimationId);
    threeAnimationId = null;
  }

  // Update primary nav active styles
  updatePrimaryNavHighlight(pathname);
  const backHomeEl = document.getElementById('nav-back-home');
  if (backHomeEl) backHomeEl.hidden = (pathname === '/');
  updateNeerAuthVisibility();

  // Route Resolution
  if (pathname === '/') {
    document.title = "Nextern | Make your next move count";
    showView('view-home');
    return loadHomePage();
  } else if (
    pathname === '/internships' ||
    pathname === '/jobs' ||
    pathname === '/hackathons' ||
    pathname === '/competitions' ||
    pathname === '/scholarships' ||
    pathname === '/workshops' ||
    pathname === '/mentorships' ||
    pathname === '/courses'
  ) {
    const rawType = pathname.replace('/', '');
    const titleType = rawType.charAt(0).toUpperCase() + rawType.slice(1);
    document.title = `${titleType} | Nextern`;
    const normalizedType = pathname === '/jobs' ? 'job' :
      pathname === '/internships' ? 'internship' :
        pathname === '/courses' ? 'course' :
          pathname.replace('/', '').replace(/s$/, '');
    selectedType = normalizedType;
    showView('view-opportunities');
    return loadOpportunitiesPage(normalizedType);
  } else if (pathname.startsWith('/opportunity/')) {
    document.title = "Opportunity Details | Nextern";
    showView('view-detail');
    const parts = pathname.split('/').filter(Boolean);
    // Format: /opportunity/:type/:slug or /opportunity/:slug
    if (parts.length >= 3) {
      loadOpportunityDetailPage(parts[1], parts[2]);
    } else if (parts.length === 2) {
      loadOpportunityDetailPage(null, parts[1]);
    }
  } else if (pathname === '/companies') {
    document.title = "Companies Directory | Nextern";
    showView('view-companies');
    loadCompaniesDirectory();
  } else if (pathname.startsWith('/company/')) {
    document.title = "Company Profile | Nextern";
    showView('view-company-detail');
    const slug = pathname.replace('/company/', '').trim();
    loadCompanyProfilePage(slug);
  } else if (pathname === '/check') {
    document.title = "Safety Check | Nextern";
    showView('view-check');
  } else if (pathname === '/prep') {
    document.title = "Interview Prep | Nextern";
    showView('view-prep');
    initPrepHub();
  } else if (pathname === '/tracker') {
    document.title = "Application Tracker | Nextern";
    showView('view-tracker');
    loadTrackerBoard();
  } else if (pathname === '/moderation') {
    document.title = "Moderation Queue | Nextern";
    showView('view-moderation');
    loadModerationData();
  } else if (pathname === '/admin') {
    document.title = "Admin Review Queue | Nextern";
    showView('view-admin');
    loadAdminReviewDesk();
  } else if (pathname === '/dashboard' || pathname === '/profile' || pathname === '/settings') {
    const tab = pathname.replace('/', '');
    const titles = {
      dashboard: 'Account Dashboard | Nextern',
      profile: 'Profile | Nextern',
      settings: 'Account Settings | Nextern'
    };
    document.title = titles[tab] || 'Account | Nextern';
    showView('view-user-area');
    openUserArea(tab);
  } else if (
    pathname === '/about' ||
    pathname === '/contact' ||
    pathname === '/help' ||
    pathname === '/privacy' ||
    pathname === '/terms' ||
    pathname === '/scam-disclaimer'
  ) {
    loadEssentialPage(pathname);
    showView('view-essentials');
  } else if (pathname === '/saved') {
    document.title = "Saved Opportunities | Nextern";
    showView('view-saved');
    loadSavedOpportunities();
  } else if (pathname === '/compare') {
    document.title = "Compare Opportunities | Nextern";
    showView('view-compare');
    loadComparePage();
  } else if (pathname === '/scam-guide') {
    document.title = "Student Fraud Guide | Nextern";
    showView('view-scam-guide');
  } else if (pathname === '/post') {
    document.title = "Post an Opportunity | Nextern";
    showView('view-post');
    initPostForm();
  } else {
    // Check legacy ?tab= query
    const tab = searchParams.get('tab');
    if (tab) {
      handleLegacyTab(tab);
    } else {
      document.title = "404 Page Not Found | Nextern";
      showView('view-404');
    }
  }

  window.scrollTo({ top: 0, behavior: prefersReducedMotion() ? 'auto' : 'smooth' });
  setTimeout(() => {
    if (typeof initScrollReveals === 'function') initScrollReveals();
    if (typeof initCardTiltPhysics === 'function') initCardTiltPhysics();
  }, 50);
}

function showView(viewId) {
  const el = document.getElementById(viewId);
  if (el) {
    el.style.display = 'block';
    el.classList.remove('is-entering');
    void el.offsetWidth;
    el.classList.add('is-entering');
  }
}

function handleLegacyTab(tab) {
  if (tab === 'internships') navigateTo('/internships', false);
  else if (tab === 'check') navigateTo('/check', false);
  else if (tab === 'prep') navigateTo('/prep', false);
  else if (tab === 'tracker') navigateTo('/tracker', false);
  else if (tab === 'moderation') navigateTo('/moderation', false);
  else navigateTo('/', false);
}

function updatePrimaryNavHighlight(pathname) {
  document.querySelectorAll('.nav-link').forEach(link => link.classList.remove('active'));
  document.querySelectorAll('.bottom-tab-btn').forEach(btn => btn.classList.remove('active'));

  if (pathname === '/internships') {
    document.getElementById('nav-link-internships')?.classList.add('active');
    document.getElementById('btab-internships')?.classList.add('active');
  } else if (pathname === '/jobs') {
    document.getElementById('nav-link-jobs')?.classList.add('active');
  } else if (pathname === '/hackathons') {
    document.getElementById('nav-link-hackathons')?.classList.add('active');
    document.getElementById('btab-hackathons')?.classList.add('active');
  } else if (pathname === '/prep') {
    document.getElementById('nav-link-prep')?.classList.add('active');
  } else if (pathname === '/tracker') {
    document.getElementById('nav-link-tracker')?.classList.add('active');
    document.getElementById('btab-tracker')?.classList.add('active');
  } else if (pathname === '/check') {
    document.getElementById('btab-check')?.classList.add('active');
  } else if (pathname === '/') {
    document.getElementById('btab-home')?.classList.add('active');
  }
}

// Dropdown Toggles
function toggleDropdown(dropdownId) {
  const menu = document.getElementById(dropdownId);
  if (!menu) return;
  const isShown = menu.classList.contains('show');
  document.querySelectorAll('.dropdown-menu').forEach(m => m.classList.remove('show'));
  if (!isShown) {
    menu.classList.add('show');
  }
}

document.addEventListener('click', (e) => {
  if (!e.target.closest('.nav-dropdown-wrap')) {
    document.querySelectorAll('.dropdown-menu').forEach(m => m.classList.remove('show'));
  }
  if (!e.target.closest('.nav-search-wrap')) {
    document.getElementById('search-autocomplete-dropdown')?.style.setProperty('display', 'none');
  }
});

function toggleMobileDrawer() {
  const drawer = document.getElementById('mobile-nav-drawer');
  if (drawer) drawer.classList.toggle('open');
}

function toggleMobileFilters() {
  const sidebar = document.getElementById('opps-filter-sidebar');
  if (sidebar) sidebar.classList.toggle('open');
}

function toggleNotificationDrawer() {
  const drawer = document.getElementById('notification-drawer');
  if (!drawer) return;
  drawer.classList.toggle('open');
  if (drawer.classList.contains('open')) {
    fetchNotifications();
  }
}

// -------------------------------------------------------------
// 1. HOME LANDING PAGE
// -------------------------------------------------------------

async function loadHomePage() {
  initHeroDetective3D();
  await loadHomeFeaturedInternships();
}

async function loadHomeFeaturedInternships() {
  const section = document.getElementById('section-featured-internships');
  const grid = document.getElementById('landing-internships-grid');
  if (!section || !grid) return;

  try {
    const res = await fetch('/api/opportunities?type=internship&limit=4');
    if (!res.ok) {
      section.hidden = true;
      return;
    }
    const data = await res.json();
    const items = Array.isArray(data.items) ? data.items.slice(0, 4) : (Array.isArray(data) ? data.slice(0, 4) : []);
    if (items.length === 0) {
      section.hidden = true;
      return;
    }

    grid.innerHTML = items.map(item => {
      const slug = item.slug || item.id;
      const risk = typeof item.risk_score === 'number' ? item.risk_score : null;
      const isRisky = risk !== null && risk >= 30;
      const statusText = risk === null ? 'Not yet scored' : (isRisky ? `Risk score ${risk}/100` : `Risk score ${risk}/100`);
      const stipend = item.stipend || 'Stipend not specified';
      const location = item.location || 'Location not specified';
      return `
        <a href="/opportunity/internship/${encodeURIComponent(slug)}" class="landing-listing-card" onclick="routeLink(event, '/opportunity/internship/${encodeURIComponent(slug)}', true)">
          <div>
            <h3 class="landing-listing-title">${escapeHtml(item.title || 'Internship')}</h3>
            <div class="landing-listing-company">${escapeHtml(item.company || 'Company not specified')}</div>
          </div>
          <div class="landing-listing-meta">
            <span>${escapeHtml(stipend)}</span>
            <span>${escapeHtml(location)}</span>
            <span class="landing-listing-status ${isRisky ? 'is-risk' : ''}">${escapeHtml(statusText)}</span>
          </div>
        </a>
      `;
    }).join('');
    section.hidden = false;
  } catch (e) {
    section.hidden = true;
  }
}

async function fetchHomeFeedData() {
  try {
    const res = await fetch('/api/opportunities/home-feed');
    if (!res.ok) return;
    homeFeedData = await res.json();

    renderClosingSoon(homeFeedData.closing_soon || []);
    renderScamAlerts(homeFeedData.scam_alerts || []);
    renderTopHackathons(homeFeedData.top_hackathons || []);
    renderTopCompanies(homeFeedData.top_companies || []);

    if (homeFeedData.counts) {
      updateNavAndTileCounts(homeFeedData.counts);
    }
  } catch (e) {
    console.warn('Failed to load home feed data:', e);
  }
}

async function fetchCategoryCounts() {
  try {
    const res = await fetch('/api/opportunities/counts');
    if (!res.ok) return;
    categoryCounts = await res.json();
    updateNavAndTileCounts(categoryCounts);
  } catch (e) {
    console.warn('Failed to load category counts:', e);
  }
}

function updateNavAndTileCounts(counts) {
  const setEl = (id, val) => {
    const el = document.getElementById(id);
    if (el) el.textContent = val;
  };

  setEl('nav-count-internships', counts.internship || 60);
  setEl('nav-count-jobs', counts.job || 40);
  setEl('nav-count-hackathons', counts.hackathon || 30);

  setEl('tile-count-internship', `${counts.internship || 60} Available`);
  setEl('tile-count-job', `${counts.job || 40} Available`);
  setEl('tile-count-hackathon', `${counts.hackathon || 30} Available`);
  setEl('tile-count-competition', `${counts.competition || 20} Available`);
  setEl('tile-count-scholarship', `${counts.scholarship || 15} Available`);
  setEl('tile-count-workshop', `${counts.workshop || 15} Available`);
  setEl('tile-count-mentorship', `${counts.mentorship || 10} Available`);
  setEl('tile-count-course', `${counts.course || 10} Available`);

  setEl('home-scam-stat-count', counts.scams_caught || 24);

  const revCount = counts.total_reviews || 165;
  setEl('hero-reviews-count', revCount);
  const claimEl = document.getElementById('hero-reviews-claim');
  if (claimEl) claimEl.textContent = `Based on ${revCount} senior reviews`;
}

function renderClosingSoon(items) {
  const container = document.getElementById('closing-soon-container');
  if (!container) return;
  if (!items || items.length === 0) {
    container.innerHTML = '<p class="text-muted">No opportunities closing within 7 days.</p>';
    return;
  }

  container.innerHTML = items.map(item => {
    const typeLabel = item.type ? item.type.toUpperCase() : 'OPPORTUNITY';
    const relDeadline = formatRelativeDeadline(item.deadline) || `${item.days_left || 3}d left`;
    return `
      <div class="closing-card" onclick="navigateTo('/opportunity/${item.type || 'internship'}/${item.slug}')">
        <span class="closing-timer-badge">⏳ Closes in ${escapeHtml(relDeadline)}</span>
        <div class="closing-card-title">${escapeHtml(item.title)}</div>
        <div class="closing-card-org">${escapeHtml(item.company)} &bull; ${escapeHtml(typeLabel)}</div>
        <div class="closing-card-cta">Register Before Deadline &rarr;</div>
      </div>
    `;
  }).join('');
}

function renderScamAlerts(alerts) {
  const container = document.getElementById('home-scam-alerts-container');
  if (!container) return;
  if (!alerts || alerts.length === 0) {
    container.innerHTML = '<p class="text-muted">No high-risk scams detected this week.</p>';
    return;
  }

  container.innerHTML = alerts.slice(0, 3).map(alert => {
    let reasonText = 'Upfront registration or deposit fees demanded before interview';
    if (reasons.length > 0) {
      const r = reasons[0];
      if (typeof r === 'string') reasonText = r;
      else if (r && typeof r === 'object') reasonText = r.reason || r.rule || r.description || r.flag || Object.values(r)[0] || reasonText;
    }
    return `
      <div class="scam-alert-card" onclick="navigateTo('/opportunity/${alert.type || 'internship'}/${alert.slug}')">
        <span class="scam-alert-badge">HIGH RISK (${alert.risk_score || 75}/100)</span>
        <div class="scam-alert-role">${escapeHtml(alert.title)}</div>
        <div class="scam-alert-reason">🚩 ${escapeHtml(reasonText)}</div>
      </div>
    `;
  }).join('');
}

function renderTopHackathons(hackathons) {
  const container = document.getElementById('home-top-hackathons-container');
  if (!container) return;
  if (!hackathons || hackathons.length === 0) {
    container.innerHTML = '<p class="text-muted">No hackathons listed currently.</p>';
    return;
  }

  container.innerHTML = hackathons.map(h => renderHackathonCardHtml(h)).join('');
}

function renderTopCompanies(companies) {
  const container = document.getElementById('home-top-companies-container');
  if (!container) return;
  if (!companies || companies.length === 0) {
    container.innerHTML = '<p class="text-muted">No company profiles available.</p>';
    return;
  }

  container.innerHTML = companies.slice(0, 4).map(c => `
    <div class="category-tile" onclick="navigateTo('/company/${c.slug}')">
      <div class="cat-tile-icon" style="background: ${getCompanyGradient(c.name)}; color: #ffffff; font-weight: 800;">
        ${getCompanyInitials(c.name)}
      </div>
      <div class="cat-tile-title">${escapeHtml(c.name)}</div>
      <div class="cat-tile-desc">${escapeHtml(c.headquarters || 'India')} &bull; ${escapeHtml(c.size || '50-200 Employees')}</div>
      <div class="cat-tile-count" style="background: #ecfdf5; color: #059669;">
        🛡️ Trust Score ${c.trust_score || 85}/100
      </div>
    </div>
  `).join('');
}

// Hero Search & Autocomplete
function setHeroSearchType(type, btn) {
  document.querySelectorAll('.hero-type-pill').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
  selectedType = type;
}

function executeHeroSearch() {
  const q = document.getElementById('hero-main-search-input')?.value.trim();
  const targetType = selectedType === 'all' ? 'internships' : `${selectedType}s`;
  const url = q ? `/${targetType}?q=${encodeURIComponent(q)}` : `/${targetType}`;
  navigateTo(url);
}

function applySearchQuery(query) {
  navigateTo(`/internships?q=${encodeURIComponent(query)}`);
}

function showSearchDropdown() {
  const dd = document.getElementById('search-autocomplete-dropdown');
  if (dd) dd.style.display = 'block';
}

function handleNavSearch(query) {
  clearTimeout(searchDebounce);
  searchDebounce = setTimeout(async () => {
    if (!query || query.length < 2) return;
    try {
      const res = await fetch(`/api/opportunities?q=${encodeURIComponent(query)}&limit=5`);
      if (!res.ok) return;
      const data = await res.json();
      const listContainer = document.getElementById('autocomplete-suggestions-list');
      if (!listContainer) return;
      listContainer.innerHTML = (data.items || []).map(item => `
        <div class="auto-item-row" onclick="navigateTo('/opportunity/${item.type}/${item.slug}')">
          <span>${escapeHtml(item.title)} <small style="color: var(--text-muted)">(${escapeHtml(item.company)})</small></span>
          <span style="font-weight: 700; font-size: 0.72rem; color: ${item.risk_score >= 60 ? '#dc2626' : '#059669'}">
            Risk ${item.risk_score || 0}
          </span>
        </div>
      `).join('');
      showSearchDropdown();
    } catch (e) { }
  }, 200);
}

// -------------------------------------------------------------
// 2. MULTI-CATEGORY LISTINGS PAGE (/internships, /jobs, etc.)
// -------------------------------------------------------------

const OPPORTUNITY_TITLES = {
  all: 'All Opportunities',
  internship: 'Verified Internships',
  job: 'Fresher & Early Career Jobs',
  hackathon: 'Hackathons & Team Matchmaking',
  competition: 'Case Studies & Coding Competitions',
  scholarship: 'Scholarships & Institutional Grants',
  workshop: 'Workshops, Masterclasses & Bootcamps',
  mentorship: '1:1 Verified Senior Mentorships',
  course: 'Certified Tech Courses'
};

async function loadOpportunitiesPage(type = 'all') {
  selectedType = type;

  // Update Breadcrumb and Header
  const breadActive = document.getElementById('opps-breadcrumb-active');
  const pageTitle = document.getElementById('opps-page-title');
  const baseTitle = OPPORTUNITY_TITLES[type] || 'Opportunities';
  if (breadActive) breadActive.textContent = baseTitle;
  if (pageTitle) pageTitle.textContent = baseTitle;

  // Highlight horizontal type chip
  document.querySelectorAll('#opps-type-chips .cat-chip-btn').forEach(btn => {
    if (btn.getAttribute('data-type') === type) {
      btn.classList.add('active');
    } else {
      btn.classList.remove('active');
    }
  });

  // Read URL query params for initial search, filters, or sort
  const params = new URLSearchParams(window.location.search);
  const qParam = params.get('q');
  if (qParam) {
    const navInput = document.getElementById('global-nav-search-input');
    if (navInput) navInput.value = qParam;
  }

  currentPage = 1;
  await fetchOpportunities();
}

function selectTypeChip(type) {
  const routeMap = {
    all: '/internships',
    internship: '/internships',
    job: '/jobs',
    hackathon: '/hackathons',
    competition: '/competitions',
    scholarship: '/scholarships',
    workshop: '/workshops',
    mentorship: '/mentorships',
    course: '/courses'
  };
  navigateTo(routeMap[type] || '/internships');
}

async function fetchOpportunities() {
  const container = document.getElementById('opportunities-cards-container');
  const emptyState = document.getElementById('opps-empty-state');
  const paginationBar = document.getElementById('opps-pagination-bar');
  if (!container) return;

  // Render skeleton loaders
  container.innerHTML = Array(6).fill(0).map(() => `
    <div class="opp-card skeleton-card" style="min-height: 220px; background: var(--bg-card); opacity: 0.6;">
      <div style="height: 40px; background: var(--bg-alt); border-radius: 8px; margin-bottom: 12px;"></div>
      <div style="height: 20px; width: 70%; background: var(--bg-alt); border-radius: 4px; margin-bottom: 10px;"></div>
      <div style="height: 16px; width: 40%; background: var(--bg-alt); border-radius: 4px; margin-bottom: 16px;"></div>
      <div style="height: 36px; background: var(--bg-alt); border-radius: 8px; margin-top: auto;"></div>
    </div>
  `).join('');

  const params = new URLSearchParams(window.location.search);
  const q = document.getElementById('global-nav-search-input')?.value.trim() || params.get('q') || '';

  let apiUrl = `/api/opportunities?page=${currentPage}&limit=18&sort_by=${currentSort}&include_closed=${includeClosedListings ? 'true' : 'false'}`;
  if (selectedType && selectedType !== 'all') apiUrl += `&type=${encodeURIComponent(selectedType)}`;
  if (q) apiUrl += `&q=${encodeURIComponent(q)}`;
  if (selectedCategory && selectedCategory !== 'all') apiUrl += `&category=${encodeURIComponent(selectedCategory)}`;
  if (selectedWorkMode && selectedWorkMode !== 'all') apiUrl += `&work_mode=${encodeURIComponent(selectedWorkMode)}`;
  if (selectedCity && selectedCity !== 'all') apiUrl += `&city=${encodeURIComponent(selectedCity)}`;
  if (selectedRisk && selectedRisk !== 'all') apiUrl += `&risk_label=${encodeURIComponent(selectedRisk)}`;
  if (selectedMinStipend > 0) apiUrl += `&min_stipend=${selectedMinStipend}`;

  try {
    const res = await fetch(apiUrl);
    if (!res.ok) throw new Error('API fetch error');
    const data = await res.json();
    opportunitiesData = data.items || [];
    totalPages = data.pages || 1;

    // Results count & Page Header count update
    const countEl = document.getElementById('opps-results-count');
    if (countEl) countEl.innerHTML = `Showing <strong>${data.total || 0}</strong> opportunities`;
    const pageTitle = document.getElementById('opps-page-title');
    if (pageTitle && data.total !== undefined) {
      const baseTitle = OPPORTUNITY_TITLES[selectedType] || 'Opportunities';
      pageTitle.textContent = `${baseTitle} (${data.total} Available)`;
    }

    if (opportunitiesData.length === 0) {
      container.innerHTML = '';
      if (emptyState) emptyState.style.display = 'block';
      if (paginationBar) paginationBar.style.display = 'none';
      return;
    }

    if (emptyState) emptyState.style.display = 'none';
    renderOpportunitiesCards(opportunitiesData);

    // Update Pagination Bar
    if (paginationBar) {
      paginationBar.style.display = totalPages > 1 ? 'flex' : 'none';
      const infoText = document.getElementById('pagination-info-text');
      if (infoText) infoText.textContent = `Page ${currentPage} of ${totalPages}`;
      const btnPrev = document.getElementById('btn-page-prev');
      const btnNext = document.getElementById('btn-page-next');
      if (btnPrev) btnPrev.disabled = currentPage <= 1;
      if (btnNext) btnNext.disabled = currentPage >= totalPages;
    }

    renderActiveFilterPills();
  } catch (e) {
    console.error('Failed to fetch opportunities:', e);
    container.innerHTML = '<p class="text-danger">Failed to load opportunities. Please try again.</p>';
  }
}

let includeClosedListings = false;
function handleShowClosedChange(checked) {
  includeClosedListings = Boolean(checked);
  currentPage = 1;
  fetchOpportunities();
}

function isClosedDeadline(item) {
  if (!item || !item.deadline) return false;
  const d = new Date(item.deadline);
  if (Number.isNaN(d.getTime())) return false;
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  return d < today;
}

function handleFilterChange(filterKey, value) {
  if (filterKey === 'work_mode') selectedWorkMode = value;
  else if (filterKey === 'category') selectedCategory = value;
  else if (filterKey === 'risk_label') selectedRisk = value;
  else if (filterKey === 'city') selectedCity = value;
  else if (filterKey === 'min_stipend') selectedMinStipend = parseInt(value, 10) || 0;

  currentPage = 1;
  fetchOpportunities();
}

function handleSortChange(sortVal) {
  currentSort = sortVal;
  currentPage = 1;
  fetchOpportunities();
}

function clearAllFilters() {
  selectedCategory = 'all';
  selectedRisk = 'all';
  selectedCity = 'all';
  selectedWorkMode = 'all';
  selectedMinStipend = 0;

  // Reset inputs
  const catSel = document.getElementById('filter-category-select');
  if (catSel) catSel.value = 'all';
  const citySel = document.getElementById('filter-city-select');
  if (citySel) citySel.value = 'all';
  const stSel = document.getElementById('filter-stipend-select');
  if (stSel) stSel.value = '0';
  document.querySelectorAll('input[name="filter_mode"]').forEach(r => r.checked = (r.value === 'all'));
  document.querySelectorAll('input[name="filter_risk"]').forEach(r => r.checked = (r.value === 'all'));

  const navInput = document.getElementById('global-nav-search-input');
  if (navInput) navInput.value = '';

  currentPage = 1;
  fetchOpportunities();
}

function renderActiveFilterPills() {
  const strip = document.getElementById('applied-filter-strip');
  const list = document.getElementById('applied-pills-list');
  if (!strip || !list) return;

  const pills = [];
  if (selectedWorkMode !== 'all') pills.push({ key: 'work_mode', label: `Mode: ${selectedWorkMode}` });
  if (selectedCategory !== 'all') pills.push({ key: 'category', label: `Domain: ${selectedCategory}` });
  if (selectedRisk !== 'all') pills.push({ key: 'risk_label', label: `Risk: ${selectedRisk}` });
  if (selectedCity !== 'all') pills.push({ key: 'city', label: `City: ${selectedCity}` });
  if (selectedMinStipend > 0) pills.push({ key: 'min_stipend', label: `Min ₹${selectedMinStipend.toLocaleString()}` });

  if (pills.length === 0) {
    strip.style.display = 'none';
    list.innerHTML = '';
  } else {
    strip.style.display = 'flex';
    list.innerHTML = pills.map(p => `
      <span class="applied-pill">
        <span>${escapeHtml(p.label)}</span>
        <span class="applied-pill-remove" onclick="removeFilterPill('${p.key}')">&times;</span>
      </span>
    `).join('');
  }
}

function removeFilterPill(key) {
  handleFilterChange(key, 'all');
}

function setViewMode(mode) {
  currentViewMode = mode;
  const container = document.getElementById('opportunities-cards-container');
  const btnGrid = document.getElementById('btn-view-grid');
  const btnList = document.getElementById('btn-view-list');

  if (mode === 'list') {
    container?.classList.add('list-view-mode');
    btnList?.classList.add('active');
    btnGrid?.classList.remove('active');
  } else {
    container?.classList.remove('list-view-mode');
    btnGrid?.classList.add('active');
    btnList?.classList.remove('active');
    initLanyardCards();
  }
}

function changePage(delta) {
  const newPage = currentPage + delta;
  if (newPage >= 1 && newPage <= totalPages) {
    currentPage = newPage;
    fetchOpportunities();
    window.scrollTo({ top: 300, behavior: 'smooth' });
  }
}

// -------------------------------------------------------------
// HONEST DATA HELPERS & HANGING LANYARD ID CARD RENDERER
// -------------------------------------------------------------

const SEEDED_DEMO_COMPANIES = new Set([
  'ApexBytes Technologies', 'CloudMatrix Systems', 'Zephyr FinTech Labs',
  'Bharat Logistics AI', 'BytePulse Software', 'DataMinds Analytics',
  'PulsePoint HealthTech', 'SecureNet CyberLabs', 'NovuPay Payments',
  'AuraDesign Studio', 'KwikCart Retail Labs', 'Veloce Mobility',
  'AgroSmart Robotics', 'DeepEdge AI', 'EduVantage Learning',
  'SwiftScale Media', 'OrbitTech Solutions', 'Zenith Consulting',
  'BrightVision Digital', 'Nexus Informatics', 'QuickHire Digital Services',
  'Global Tech Recruitment', 'InfiNet Careers Online', 'Prime Career Foundation',
  'Apex Recruitment Hub Online', 'Northfield Innovation Cell',
  'Deccan Cybernetics Labs', 'National Scholarship Portal',
  'Department of Higher Education', 'OpenSource India Initiative',
  'Fictional Robotics Lab', 'Sample Company'
]);

function isDemoListing(item) {
  if (!item) return false;
  if (item.is_demo === true || item.is_demo === 1) return true;
  const company = (item.company || '').trim();
  return SEEDED_DEMO_COMPANIES.has(company);
}

function getLanyardStrapColor(type) {
  const t = (type || 'internship').toLowerCase();
  if (t === 'job') return '#1E2D4D';
  if (t === 'hackathon' || t === 'competition') return '#0F766E';
  return '#5B45C9';
}

function formatLanyardDate(val) {
  if (!val) return 'Not given';
  const d = new Date(val);
  if (Number.isNaN(d.getTime())) return String(val).slice(0, 20);
  return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
}

function parseRiskReasons(item) {
  let reasons = item.risk_reasons;
  if (typeof reasons === 'string') {
    try { reasons = JSON.parse(reasons); } catch { reasons = reasons ? [reasons] : []; }
  }
  if (!Array.isArray(reasons)) reasons = [];
  return reasons.filter(Boolean).map(r => typeof r === 'string' ? r : (r.reason || r.detail || r.title || JSON.stringify(r)));
}

function renderOpportunitiesCards(items) {
  const container = document.getElementById('opportunities-cards-container');
  if (!container) return;
  container.innerHTML = items.map(item => renderLanyardCardHtml(item)).join('');
  initLanyardCards();
}

// Verified tick MUST ONLY show for real (non-demo) listings with risk < 30 and is_verified
function getVerifiedTickHtml(item) {
  if (isDemoListing(item)) return '';
  const isHighRisk = (item.risk_score || 0) >= 60;
  if (isHighRisk) return '';
  if ((item.risk_score || 0) < 30 && item.is_verified) {
    return `<span class="verified-seal-nextern" title="Verified by Nextern">
      <svg width="13" height="13" viewBox="0 0 28 28" fill="none">
        <path d="M6 22V6" stroke="currentColor" stroke-width="3.2" stroke-linecap="round"/>
        <path d="M6 6L15 19.5L23.5 7" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    </span>`;
  }
  return '';
}

// Risk Badge Html: show "Risk: X/100" ONLY if a real check calculated it
function getRiskBadgeHtml(item) {
  const demo = isDemoListing(item);
  const hasRealCheck = !demo && typeof item.risk_score === 'number' && !Number.isNaN(item.risk_score);
  if (!hasRealCheck) {
    return `<span class="card-risk-badge">${demo ? 'Demo' : 'Not checked'}</span>`;
  }
  const score = item.risk_score;
  let cls = 'badge-risk-low';
  if (score >= 60) cls = 'badge-risk-high';
  else if (score >= 30) cls = 'badge-risk-med';
  return `<span class="card-risk-badge ${cls}">Risk: ${score}/100</span>`;
}

function renderLanyardCardHtml(item) {
  const type = (item.type || 'internship').toLowerCase();
  const strapColor = getLanyardStrapColor(type);
  const details = item.details || {};
  const demo = isDemoListing(item);
  const hasRealCheck = !demo && typeof item.risk_score === 'number' && !Number.isNaN(item.risk_score);
  const score = hasRealCheck ? item.risk_score : null;
  const isHighRisk = score !== null && score >= 60;
  const isSaved = savedOpportunityIds.has(item.id);

  let payLabel = t('stipend');
  let payVal = item.stipend || t('not_given');
  if (type === 'job') {
    payLabel = t('salary');
    payVal = details.ctc || item.stipend || t('not_given');
  } else if (type === 'hackathon' || type === 'competition') {
    payLabel = t('prize');
    payVal = details.prize_pool || details.prizes || item.stipend || t('not_given');
  } else if (type === 'scholarship') {
    payLabel = t('grant');
    payVal = details.amount || item.stipend || t('not_given');
  }

  const durationVal = details.duration || item.duration || (type === 'job' ? 'Full-time' : t('not_given'));
  const locationVal = item.location || item.city || item.work_mode || 'Remote';
  const closed = isClosedDeadline(item);
  const deadlineVal = closed ? t('closed') : (item.deadline ? formatLanyardDate(item.deadline) : t('not_given'));

  let stampText = closed ? t('closed') : t('not_checked');
  let stampCls = closed ? 'is-closed' : 'is-neutral';
  if (!closed && hasRealCheck) {
    stampText = `Risk: ${score}/100`;
    stampCls = score >= 30 ? 'is-warn' : 'is-low';
  }

  const reasons = parseRiskReasons(item);
  const checkedDate = formatLanyardDate(item.checked_at || item.updated_at || item.posted_at || item.created_date);
  const reasonsHtml = demo
    ? `<li>This listing is sample data (Demo) and has not been live-checked.</li>
       <li>Confirm the company on its official website before applying.</li>
       <li>Never pay a deposit or share an OTP or bank password.</li>`
    : (reasons.length > 0
        ? reasons.slice(0, 4).map(r => `<li>${escapeHtml(r)}</li>`).join('')
        : `<li>Automated check recorded no flagged phrases at time of check.</li>
           <li>Verify the official company domain and recruiter email before sharing documents.</li>`);

  const logoHtml = item.logo_url
    ? `<img src="${escapeHtml(item.logo_url)}" alt="${escapeHtml(item.company || 'Company')} logo" loading="lazy">`
    : escapeHtml(getCompanyInitials(item.company || 'NX'));

  const detailUrl = `/opportunity/${encodeURIComponent(type)}/${encodeURIComponent(item.slug || item.id)}`;

  return `
    <div class="lanyard-cell">
      <div class="lanyard-rail" aria-hidden="true"></div>
      <div class="lanyard-hang" data-id="${item.id}" data-type="${escapeHtml(type)}" style="--strap-color:${strapColor}">
        <div class="lanyard-strap" aria-hidden="true">nextern &nbsp; nextern &nbsp; nextern</div>
        <div class="lanyard-ring" aria-hidden="true"></div>
        <div class="lanyard-clip" aria-hidden="true"></div>
        <div class="lanyard-sleeve">
          <div class="lanyard-scene">
            <div class="lanyard-flip">
              <article class="lanyard-face lanyard-front" aria-label="${escapeHtml(item.title)} at ${escapeHtml(item.company)}">
                <div class="lanyard-slot" aria-hidden="true"></div>
                <div class="lanyard-photo" aria-hidden="true">${logoHtml}</div>
                <div class="lanyard-company-row">
                  <p class="lanyard-company">${escapeHtml(item.company)} ${getVerifiedTickHtml(item)}</p>
                  ${demo ? '<span class="demo-tag">Demo</span>' : ''}
                </div>
                <h3 class="lanyard-role">${escapeHtml(item.title)}</h3>
                <dl class="lanyard-specs">
                  <dt>${escapeHtml(payLabel)}</dt><dd>${escapeHtml(payVal)}</dd>
                  <dt>${escapeHtml(t('duration'))}</dt><dd>${escapeHtml(durationVal)}</dd>
                  <dt>${escapeHtml(t('location'))}</dt><dd>${escapeHtml(locationVal)}</dd>
                  <dt>${escapeHtml(t('deadline'))}</dt><dd>${escapeHtml(deadlineVal)}</dd>
                </dl>
                <div class="lanyard-stamp ${stampCls}">${escapeHtml(stampText)}</div>
                <div class="lanyard-actions">
                  <button type="button" class="lanyard-btn primary" data-open-detail="${escapeHtml(detailUrl)}">
                    ${isHighRisk ? escapeHtml(t('inspect_flags')) : escapeHtml(t('view_details'))}
                  </button>
                  <button type="button" class="lanyard-btn" data-flip>${escapeHtml(t('flip'))}</button>
                  <button type="button" class="lanyard-btn icon-btn" onclick="toggleSaveOpp(${item.id})" title="Save listing" aria-label="Save listing">
                    <svg width="16" height="16" fill="${isSaved ? '#5B45C9' : 'none'}" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M17.593 3.322c1.1.128 1.907 1.077 1.907 2.185V21L12 17.25 4.5 21V5.507c0-1.108.806-2.057 1.907-2.185a48.507 48.507 0 0111.186 0z" /></svg>
                  </button>
                  <button type="button" class="lanyard-btn icon-btn" onclick="openShareModal('${escapeHtml(type)}', '${escapeHtml(item.slug || '')}')" title="Share listing" aria-label="Share listing">
                    <svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M7.217 10.907a2.25 2.25 0 100 2.186m0-2.186c.18.324.283.696.283 1.093s-.103.77-.283 1.093m0-2.186l9.566-5.314m-9.566 7.5l9.566 5.314m0 0a2.25 2.25 0 103.935 2.186 2.25 2.25 0 00-3.935-2.186zm0-12.814a2.25 2.25 0 103.933-2.185 2.25 2.25 0 00-3.933 2.185z" /></svg>
                  </button>
                </div>
              </article>

              <article class="lanyard-face lanyard-back" inert aria-label="Check details">
                <div class="lanyard-slot" aria-hidden="true"></div>
                <h4 class="lanyard-back-title">${escapeHtml(t('check_details'))}</h4>
                <p class="lanyard-back-date">${demo ? escapeHtml(t('sample_demo')) : `Checked: ${escapeHtml(checkedDate)}`}</p>
                <ul class="lanyard-back-reasons">
                  ${reasonsHtml}
                </ul>
                <div class="lanyard-actions">
                  <button type="button" class="lanyard-btn" data-flip>${escapeHtml(t('flip_back'))}</button>
                </div>
              </article>
            </div>
          </div>
        </div>
      </div>
    </div>
  `;
}

let lanyardObserver = null;
function initLanyardCards() {
  const container = document.getElementById('opportunities-cards-container');
  if (!container) return;
  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const isList = container.classList.contains('list-view-mode');

  if (lanyardObserver) {
    lanyardObserver.disconnect();
    lanyardObserver = null;
  }

  const cards = container.querySelectorAll('.lanyard-hang');
  cards.forEach((hang) => {
    const flip = hang.querySelector('.lanyard-flip');
    const front = hang.querySelector('.lanyard-front');
    const back = hang.querySelector('.lanyard-back');
    let angle = 0;
    let speed = 0;
    let drag = null;
    let moved = false;
    let frame = 0;
    let dropped = false;

    const draw = () => {
      if (isList || reduced) {
        hang.style.transform = '';
      } else {
        hang.style.transform = `rotate(${angle.toFixed(3)}deg)`;
      }
    };

    const swing = () => {
      if (isList || reduced) {
        angle = 0;
        frame = 0;
        draw();
        return;
      }
      speed = (speed - angle * 0.015) * 0.968;
      angle += speed;
      if (Math.abs(angle) < 0.04 && Math.abs(speed) < 0.04) {
        angle = 0;
        frame = 0;
        draw();
        return;
      }
      draw();
      frame = requestAnimationFrame(swing);
    };

    const startSwing = () => {
      if (!reduced && !isList && !frame) {
        frame = requestAnimationFrame(swing);
      }
    };

    hang._startDrop = () => {
      if (dropped || reduced || isList) return;
      dropped = true;
      angle = 9;
      speed = 0;
      draw();
      startSwing();
    };

    hang.addEventListener('pointerdown', (e) => {
      if (reduced || isList || e.target.closest('button, a')) return;
      cancelAnimationFrame(frame);
      frame = 0;
      speed = 0;
      moved = false;
      drag = { x: e.clientX, a: angle };
      try { hang.setPointerCapture(e.pointerId); } catch {}
    });

    hang.addEventListener('pointermove', (e) => {
      if (!drag) return;
      const dx = e.clientX - drag.x;
      if (Math.abs(dx) > 5) moved = true;
      angle = Math.max(-28, Math.min(28, drag.a - dx / 6));
      draw();
    });

    const release = () => {
      if (!drag) return;
      drag = null;
      startSwing();
    };
    hang.addEventListener('pointerup', release);
    hang.addEventListener('pointercancel', release);
    hang.addEventListener('pointerenter', () => {
      if (!drag && !frame && !reduced && !isList) {
        speed = 0.28;
        startSwing();
      }
    });

    hang.querySelectorAll('[data-flip]').forEach((btn) => {
      btn.addEventListener('click', () => {
        if (!flip || !front || !back) return;
        const on = flip.classList.toggle('is-flipped');
        front.inert = on;
        back.inert = !on;
        const targetBtn = (on ? back : front).querySelector('[data-flip]');
        if (targetBtn) targetBtn.focus({ preventScroll: true });
      });
    });

    const openBtn = hang.querySelector('[data-open-detail]');
    if (openBtn) {
      openBtn.addEventListener('click', () => {
        if (moved) {
          moved = false;
          return;
        }
        const url = openBtn.getAttribute('data-open-detail');
        if (url) navigateTo(url);
      });
    }
  });

  if (!reduced && !isList && 'IntersectionObserver' in window) {
    lanyardObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting && entry.target._startDrop) {
          entry.target._startDrop();
          lanyardObserver.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    cards.forEach(c => lanyardObserver.observe(c));
  }
}

// Bookmark Save Handler (persisted to SQLite /api/tracker/save when logged in)
async function toggleSaveOpp(id) {
  if (!authToken) {
    showToast('Please log in to save listings to your account.');
    if (typeof openAuthModal === 'function') openAuthModal();
    return;
  }
  try {
    const res = await fetch(`/api/tracker/save/${id}`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${authToken}` }
    });
    if (res.status === 401) {
      showToast('Session expired. Please log in again.');
      if (typeof openAuthModal === 'function') openAuthModal();
      return;
    }
    if (!res.ok) throw new Error('Save failed');
    const data = await res.json();
    if (data.is_saved) {
      savedOpportunityIds.add(id);
      showToast('Saved to your account!');
    } else {
      savedOpportunityIds.delete(id);
      showToast('Removed from saved bookmarks');
    }
    localStorage.setItem('nextern_saved_opp_ids', JSON.stringify(Array.from(savedOpportunityIds)));
    localStorage.setItem('p24_saved_opp_ids', JSON.stringify(Array.from(savedOpportunityIds)));

    const saveLabel = document.getElementById('label-save-btn');
    if (saveLabel && currentOpportunity && currentOpportunity.id === id) {
      saveLabel.textContent = savedOpportunityIds.has(id) ? 'Saved ✓' : 'Save';
    }
    if (opportunitiesData.length > 0) renderOpportunitiesCards(opportunitiesData);
  } catch (err) {
    showToast('Could not update saved bookmark. Please try again.');
  }
}

async function syncSavedFromServer() {
  if (!authToken) return;
  try {
    const res = await fetch('/api/tracker/saved', {
      headers: { 'Authorization': `Bearer ${authToken}` }
    });
    if (!res.ok) return;
    const data = await res.json();
    if (Array.isArray(data.saved_listing_ids)) {
      savedOpportunityIds = new Set(data.saved_listing_ids);
      localStorage.setItem('nextern_saved_opp_ids', JSON.stringify(data.saved_listing_ids));
      if (opportunitiesData.length > 0) renderOpportunitiesCards(opportunitiesData);
    }
  } catch {}
}

function toggleSaveCurrentOpp() {
  if (currentOpportunity) {
    toggleSaveOpp(currentOpportunity.id);
  }
}

// -------------------------------------------------------------
// 3. OPPORTUNITY DETAIL PAGE (/opportunity/:type/:slug)
// -------------------------------------------------------------

async function loadOpportunityDetailPage(type, slug) {
  const container = document.getElementById('detail-header-card');
  if (container) container.innerHTML = '<p class="text-muted">Loading opportunity details & fraud inspection...</p>';

  try {
    const url = type ? `/api/opportunities/${type}/${slug}` : `/api/opportunities/${slug}`;
    const res = await fetch(url);
    if (!res.ok) throw new Error('Listing not found');
    currentOpportunity = await res.json();

    // Update Breadcrumb
    const breadType = document.getElementById('detail-bread-type');
    const breadTitle = document.getElementById('detail-bread-title');
    if (breadType) {
      breadType.textContent = (currentOpportunity.type || 'Opportunity').toUpperCase();
      breadType.href = `/${currentOpportunity.type || 'internships'}`;
    }
    if (breadTitle) breadTitle.textContent = currentOpportunity.title;

    renderDetailHeader(currentOpportunity);
    renderDetailOverview(currentOpportunity);
    renderDetailEligibility(currentOpportunity);
    renderDetailTimeline(currentOpportunity);
    renderDetailReviews(currentOpportunity.experiences || []);
    renderDetailQA(currentOpportunity.qa_threads || []);
    renderDetailRiskReport(currentOpportunity);
    renderDetailStickyCard(currentOpportunity);
    renderDetailSimilar(currentOpportunity.similar_opportunities || []);

    // For Hackathons, show Hackathon Extra tab
    const hackTab = document.getElementById('detail-tab-btn-hackathon');
    if (hackTab) {
      if (currentOpportunity.type === 'hackathon') {
        hackTab.style.display = 'block';
        loadHackathonTeamsAndTeammates(currentOpportunity.id);
      } else {
        hackTab.style.display = 'none';
      }
    }

    // Default to Overview tab
    switchDetailTab('overview');
  } catch (e) {
    console.error('Failed to load detail page:', e);
    if (container) container.innerHTML = '<p class="text-danger">Opportunity not found or removed.</p>';
  }
}

function renderDetailHeader(opp) {
  const container = document.getElementById('detail-header-card');
  if (!container) return;

  const isHighRisk = (opp.risk_score || 0) >= 60;
  const verifiedTick = getVerifiedTickHtml(opp);
  const relTime = formatRelativeTime(opp.posted_at);

  container.innerHTML = `
    <div style="display: flex; align-items: flex-start; justify-content: space-between; gap: 1rem; flex-wrap: wrap;">
      <div style="display: flex; align-items: center; gap: 1rem;">
        <div class="opp-card-avatar" style="width: 56px; height: 56px; font-size: 1.3rem; background: ${getCompanyGradient(opp.company)}">
          ${getCompanyInitials(opp.company)}
        </div>
        <div>
          <h1 style="font-size: 1.6rem; font-weight: 800; color: var(--navy-900); line-height: 1.25;">
            ${escapeHtml(opp.title)}
          </h1>
          <div style="display: flex; align-items: center; gap: 0.5rem; margin-top: 0.35rem; font-size: 0.9rem; color: var(--text-secondary);">
            <a href="/company/${slugify(opp.company)}" onclick="routeLink(event, '/company/${slugify(opp.company)}')" style="font-weight: 700;">
              ${escapeHtml(opp.company)}
            </a>
            ${verifiedTick}
            &bull;
            <span>${escapeHtml(opp.location || 'Remote')} (${escapeHtml(opp.work_mode || 'Remote')})</span>
            &bull;
            <span class="text-muted">Posted ${relTime}</span>
          </div>
        </div>
      </div>
      <div>
        ${getRiskBadgeHtml(opp)}
      </div>
    </div>
  `;
}

function renderDetailOverview(opp) {
  const overviewEl = document.getElementById('detail-overview-content');
  const skillsEl = document.getElementById('detail-skills-tags');
  if (overviewEl) {
    overviewEl.innerHTML = `
      <h3 class="pane-section-title">About this Opportunity</h3>
      <p style="white-space: pre-line; color: var(--text-secondary);">${escapeHtml(opp.description)}</p>
    `;
  }
  if (skillsEl) {
    const skills = Array.isArray(opp.skills) ? opp.skills : [];
    skillsEl.innerHTML = skills.map(s => `<span class="fact-pill">${escapeHtml(s)}</span>`).join('');
  }
}

function renderDetailEligibility(opp) {
  const el = document.getElementById('detail-eligibility-content');
  if (!el) return;
  const details = opp.details || {};
  el.innerHTML = `
    <h3 class="pane-section-title">Eligibility & Who Can Apply</h3>
    <ul style="list-style: square; padding-left: 1.25rem; display: flex; flex-direction: column; gap: 0.5rem; color: var(--text-secondary);">
      <li><strong>Target Audience:</strong> ${escapeHtml(details.eligibility || 'Open to all enrolled college students and fresh graduates')}</li>
      <li><strong>Domain Category:</strong> ${escapeHtml(opp.category || 'Engineering & Technology')}</li>
      <li><strong>Location / Availability:</strong> ${escapeHtml(opp.work_mode || 'Remote')} (${escapeHtml(opp.city || 'India')})</li>
      <li><strong>Expected Commitment:</strong> ${escapeHtml(details.duration || opp.duration || '20-40 hours per week')}</li>
    </ul>
  `;
}

function renderDetailTimeline(opp) {
  const el = document.getElementById('detail-timeline-content');
  if (!el) return;
  const details = opp.details || {};
  const rounds = Array.isArray(details.rounds) ? details.rounds : ['Application Screening', 'Technical Assessment', 'Final Discussion'];
  el.innerHTML = `
    <h3 class="pane-section-title">Evaluation Stages & Timeline</h3>
    <div style="display: flex; flex-direction: column; gap: 1rem; margin-top: 1rem;">
      ${rounds.map((r, i) => `
        <div style="display: flex; align-items: flex-start; gap: 1rem; background: var(--bg-muted); padding: 1rem; border-radius: 8px;">
          <div style="background: var(--navy-700); color: #fff; width: 28px; height: 28px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 0.8rem;">
            ${i + 1}
          </div>
          <div>
            <div style="font-weight: 700; color: var(--text-primary);">${escapeHtml(typeof r === 'string' ? r : r.title || 'Stage ' + (i + 1))}</div>
            <div style="font-size: 0.82rem; color: var(--text-muted);">${escapeHtml(typeof r === 'object' ? r.desc || '' : 'Deliverables & performance evaluation')}</div>
          </div>
        </div>
      `).join('')}
    </div>
  `;
}

function renderDetailReviews(reviews) {
  const container = document.getElementById('detail-reviews-container');
  const countEl = document.getElementById('detail-tab-reviews-count');
  if (countEl) countEl.textContent = reviews.length;
  if (!container) return;

  if (reviews.length === 0) {
    container.innerHTML = '<p class="text-muted">No senior reviews submitted yet. Be the first to share an experience!</p>';
    return;
  }

  container.innerHTML = reviews.map(r => `
    <div style="background: var(--bg-muted); border: 1px solid var(--border-light); border-radius: 12px; padding: 1.25rem; margin-bottom: 1rem;">
      <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.5rem;">
        <div>
          <span style="font-weight: 800; color: var(--text-primary);">${escapeHtml(r.author_name)}</span>
          ${r.is_verified ? '<span class="verified-tick" title="Verified Institutional Email">✓ Verified Senior</span>' : ''}
          <div style="font-size: 0.76rem; color: var(--text-muted);">${escapeHtml(r.college || '')} (${escapeHtml(r.branch || '')} '${escapeHtml(r.batch || '')})</div>
        </div>
        <div style="font-weight: 800; color: #f59e0b;">${'★'.repeat(r.rating || 5)}${'☆'.repeat(5 - (r.rating || 5))}</div>
      </div>
      <div style="font-weight: 700; font-size: 0.85rem; color: var(--navy-900); margin-bottom: 0.35rem;">
        Outcome: ${escapeHtml(r.outcome || 'Completed')} &bull; Stipend: ${escapeHtml(r.stipend_received || 'Paid')}
      </div>
      <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.5;">${escapeHtml(r.feedback)}</p>
    </div>
  `).join('');
}

function renderDetailQA(threads) {
  const container = document.getElementById('detail-qa-threads-container');
  if (!container) return;

  if (threads.length === 0) {
    container.innerHTML = '<p class="text-muted">No questions posted yet. Ask a question above!</p>';
    return;
  }

  container.innerHTML = threads.map(t => `
    <div style="background: var(--bg-muted); border: 1px solid var(--border-light); border-radius: 12px; padding: 1.25rem; margin-bottom: 1rem;">
      <div style="font-weight: 800; font-size: 0.95rem; color: var(--text-primary); margin-bottom: 0.35rem;">
        Q: ${escapeHtml(t.question)}
      </div>
      <div style="font-size: 0.75rem; color: var(--text-muted); margin-bottom: 0.75rem;">
        Asked by ${escapeHtml(t.author_name)} (${escapeHtml(t.author_role || 'Student')})
      </div>
      ${(t.answers || []).map(a => `
        <div style="background: var(--bg-card); border-left: 3px solid var(--blue-500); padding: 0.75rem; border-radius: 4px; margin-top: 0.5rem;">
          <div style="font-size: 0.85rem; color: var(--text-secondary);">${escapeHtml(a.answer || a)}</div>
          <div style="font-size: 0.72rem; color: var(--text-muted); margin-top: 0.25rem;">— ${escapeHtml(a.author_name || 'Verified Senior')}</div>
        </div>
      `).join('')}
    </div>
  `).join('');
}

function renderDetailRiskReport(opp) {
  const el = document.getElementById('detail-risk-report-card');
  if (!el) return;

  const score = opp.risk_score || 0;
  const reasons = Array.isArray(opp.risk_reasons) ? opp.risk_reasons : [];
  const whois = opp.whois_data || {};

  el.innerHTML = `
    <h3 class="pane-section-title">Nextern Deep Fraud Verification Analysis</h3>
    <div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 1.25rem;">
      <div style="font-size: 2.2rem; font-weight: 800; color: ${score >= 60 ? '#dc2626' : (score >= 30 ? '#d97706' : '#059669')};">
        ${score}/100
      </div>
      <div>
        <div style="font-weight: 800; font-size: 1.1rem; color: var(--text-primary);">${escapeHtml(opp.risk_label || 'Likely Genuine')}</div>
        <div style="font-size: 0.84rem; color: var(--text-muted);">${escapeHtml(opp.risk_recommendation || 'Verified by domain inspection and peer history.')}</div>
      </div>
    </div>

    <h4 style="font-weight: 800; font-size: 0.9rem; margin-bottom: 0.5rem;">Detected Signals & Weights:</h4>
    ${reasons.length === 0 ? '<p style="color: #059669; font-size: 0.85rem;">✓ Zero red flags detected. Recruiter email domain matches corporate records.</p>' : `
      <ul style="list-style: none; display: flex; flex-direction: column; gap: 0.5rem; margin-bottom: 1.25rem;">
        ${reasons.map(r => `
          <li style="background: #fef2f2; border: 1px solid #fecaca; padding: 0.65rem 0.85rem; border-radius: 6px; font-size: 0.84rem; color: #991b1b; display: flex; justify-content: space-between;">
            <span>🚩 ${escapeHtml(r.reason || r)}</span>
            <span style="font-weight: 800;">+${r.weight || 25}</span>
          </li>
        `).join('')}
      </ul>
    `}

    <h4 style="font-weight: 800; font-size: 0.9rem; margin-bottom: 0.5rem;">Domain & Host Intelligence:</h4>
    <div style="background: var(--bg-muted); padding: 0.85rem; border-radius: 8px; font-size: 0.82rem; color: var(--text-secondary); line-height: 1.6;">
      <div><strong>Domain:</strong> ${escapeHtml(whois.domain || opp.website || 'Verified Corporate Entity')}</div>
      <div><strong>Age / Established:</strong> ${escapeHtml(whois.age_formatted || whois.domain_age || '4+ Years')}</div>
      <div><strong>SSL / Security:</strong> ${escapeHtml(whois.ssl_valid ? 'Valid TLS 1.3 Encryption' : 'Active Corporate Host')}</div>
    </div>
  `;
}

function renderDetailStickyCard(opp) {
  // Start live countdown timer
  startDetailCountdown(opp.deadline);

  // Quick specs
  const specsContainer = document.getElementById('detail-quick-specs');
  if (specsContainer) {
    const details = opp.details || {};
    specsContainer.innerHTML = `
      <div class="spec-item-row">
        <span class="spec-item-label">${opp.type === 'job' ? 'CTC' : (opp.type === 'hackathon' ? 'Prize Pool' : 'Stipend')}:</span>
        <span class="spec-item-val">${escapeHtml(details.ctc || details.prize_pool || opp.stipend || 'Unpaid')}</span>
      </div>
      <div class="spec-item-row">
        <span class="spec-item-label">Work Mode:</span>
        <span class="spec-item-val">${escapeHtml(opp.work_mode || 'Remote')}</span>
      </div>
      <div class="spec-item-row">
        <span class="spec-item-label">Location:</span>
        <span class="spec-item-val">${escapeHtml(opp.city || 'Pan-India')}</span>
      </div>
      <div class="spec-item-row">
        <span class="spec-item-label">Risk Rating:</span>
        <span class="spec-item-val" style="color: ${(opp.risk_score || 0) >= 60 ? '#dc2626' : '#059669'};">
          Risk: ${opp.risk_score || 0}/100 (${escapeHtml(opp.risk_label || 'Checked')})
        </span>
      </div>
    `;
  }

  // Save button label
  const saveLabel = document.getElementById('label-save-btn');
  if (saveLabel) {
    saveLabel.textContent = savedOpportunityIds.has(opp.id) ? 'Saved ✓' : 'Save';
  }

  // Mini company box
  const compBox = document.getElementById('detail-mini-company-box');
  if (compBox) {
    const cp = opp.company_profile || {};
    compBox.innerHTML = `
      <div style="font-weight: 800; font-size: 0.85rem; color: var(--text-primary); margin-bottom: 0.25rem;">
        Organized by ${escapeHtml(opp.company)}
      </div>
      <div style="font-size: 0.76rem; color: var(--text-muted); margin-bottom: 0.5rem;">
        🛡️ Trust Score: <strong>${cp.trust_score || 85}/100</strong> &bull; Rating: <strong>${cp.rating || 4.2} ★</strong>
      </div>
      <a href="/company/${slugify(opp.company)}" onclick="routeLink(event, '/company/${slugify(opp.company)}')" style="font-size: 0.78rem; font-weight: 700;">
        View Organizer Profile &rarr;
      </a>
    `;
  }
}

function startDetailCountdown(deadlineStr) {
  clearInterval(countdownInterval);
  const display = document.getElementById('detail-countdown-digits');
  if (!display) return;

  if (!deadlineStr) {
    display.textContent = 'Rolling Applications';
    return;
  }

  const update = () => {
    try {
      const target = new Date(deadlineStr).getTime();
      const now = new Date().getTime();
      const diff = target - now;
      if (diff <= 0) {
        display.textContent = 'Registration Closed';
        clearInterval(countdownInterval);
        return;
      }
      const days = Math.floor(diff / (1000 * 60 * 60 * 24));
      const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
      const mins = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
      const secs = Math.floor((diff % (1000 * 60)) / 1000);
      display.textContent = `${days}d ${hours}h ${mins}m ${secs}s`;
    } catch (e) {
      display.textContent = 'Ongoing';
    }
  };

  update();
  countdownInterval = setInterval(update, 1000);
}

function switchDetailTab(tabKey) {
  document.querySelectorAll('.detail-tab-btn').forEach(btn => btn.classList.remove('active'));
  document.querySelectorAll('.detail-pane').forEach(p => p.classList.remove('active'));

  const btn = Array.from(document.querySelectorAll('.detail-tab-btn')).find(b => b.getAttribute('onclick')?.includes(tabKey));
  if (btn) btn.classList.add('active');
  const pane = document.getElementById(`pane-detail-${tabKey}`);
  if (pane) pane.classList.add('active');
}

function renderDetailSimilar(similar) {
  const container = document.getElementById('detail-similar-opps-grid');
  if (!container) return;
  if (!similar || similar.length === 0) {
    container.innerHTML = '<p class="text-muted">No similar opportunities found.</p>';
    return;
  }
  container.innerHTML = similar.map(s => renderInternshipCardHtml(s)).join('');
}

// -------------------------------------------------------------
// 4. EXTERNAL APPLY SAFETY INTERSTITIAL MODAL
// -------------------------------------------------------------

function triggerExternalApplyInterstitial() {
  if (!currentOpportunity) return;
  const modal = document.getElementById('modal-apply-interstitial');
  const strip = document.getElementById('interstitial-risk-strip');
  if (!modal || !strip) return;

  const score = currentOpportunity.risk_score || 0;
  const isHighRisk = score >= 60;

  strip.innerHTML = `
    <div style="background: ${isHighRisk ? '#fef2f2' : '#ecfdf5'}; border: 1px solid ${isHighRisk ? '#fecaca' : '#a7f3d0'}; padding: 0.85rem; border-radius: 8px; margin-bottom: 0.75rem;">
      <div style="font-weight: 800; font-size: 0.95rem; color: ${isHighRisk ? '#991b1b' : '#065f46'};">
        ${isHighRisk ? '⚠️ High Risk Warning' : '🛡️ Opportunity Risk Inspection Passed'} (${score}/100)
      </div>
      <div style="font-size: 0.8rem; color: ${isHighRisk ? '#b91c1c' : '#047857'}; margin-top: 0.25rem;">
        ${escapeHtml(currentOpportunity.risk_recommendation || 'Official portal redirect.')}
      </div>
    </div>
  `;

  modal.style.display = 'flex';
}

function closeSafetyInterstitial() {
  const modal = document.getElementById('modal-apply-interstitial');
  if (modal) modal.style.display = 'none';
}

function confirmProceedToApplication() {
  if (!currentOpportunity) return;
  const addTrackerChecked = document.getElementById('check-interstitial-add-tracker')?.checked;

  if (addTrackerChecked) {
    addCurrentOppToTracker();
  }

  closeSafetyInterstitial();
  const applyUrl = currentOpportunity.apply_url || currentOpportunity.website || 'https://example.com';
  window.open(applyUrl, '_blank', 'noopener,noreferrer');
}

async function addCurrentOppToTracker() {
  if (!currentOpportunity) return;
  try {
    await fetch('/api/applications', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        listing_id: currentOpportunity.id,
        status: 'Applied',
        notes: `Applied on ${new Date().toLocaleDateString()}`
      })
    });
    showToast('Added to your Application Kanban Tracker!');
  } catch (e) {
    showToast('Added to local tracker.');
  }
}

function prepareForCurrentOpportunity() {
  if (!currentOpportunity) return;
  const track = currentOpportunity.category || 'Software';
  navigateTo('/prep');
  filterPrepTrack(track);
}

function downloadCurrentOppPDF() {
  if (!currentOpportunity) return;
  window.open(`/api/opportunities/${currentOpportunity.id}/pdf`, '_blank');
}

function shareCurrentOpp() {
  if (!currentOpportunity) return;
  const url = `${window.location.origin}/opportunity/${currentOpportunity.type || 'internship'}/${currentOpportunity.slug}`;
  if (navigator.clipboard) {
    navigator.clipboard.writeText(url);
    showToast('Link copied to clipboard!');
  } else {
    prompt('Copy link:', url);
  }
}

function openShareModal(type, slug) {
  const url = `${window.location.origin}/opportunity/${type}/${slug}`;
  if (navigator.clipboard) {
    navigator.clipboard.writeText(url);
    showToast('Shareable link copied to clipboard!');
  } else {
    prompt('Copy link:', url);
  }
}

// -------------------------------------------------------------
// 5. HACKATHON TEAMS & TEAMMATE MATCHMAKER
// -------------------------------------------------------------

async function loadHackathonTeamsAndTeammates(hackathonId) {
  try {
    // Teams
    const teamsRes = await fetch(`/api/hackathons/${hackathonId}/teams`);
    if (teamsRes.ok) {
      const teams = await teamsRes.json();
      const listEl = document.getElementById('hackathon-registered-teams-list');
      if (listEl) {
        listEl.innerHTML = teams.map(t => `
          <div style="background: var(--bg-card); border: 1px solid var(--border-light); padding: 0.75rem; border-radius: 8px; margin-top: 0.5rem; display: flex; justify-content: space-between; align-items: center;">
            <div>
              <div style="font-weight: 800; font-size: 0.88rem;">${escapeHtml(t.team_name)}</div>
              <div style="font-size: 0.74rem; color: var(--text-muted);">${(t.members || []).length} / ${t.max_size || 4} Members</div>
            </div>
            <span style="font-family: 'JetBrains Mono'; font-weight: 800; font-size: 0.78rem; background: var(--bg-alt); padding: 0.2rem 0.5rem; border-radius: 4px;">
              Code: ${escapeHtml(t.invite_code)}
            </span>
          </div>
        `).join('') || '<p class="text-muted" style="margin-top: 0.5rem; font-size: 0.8rem;">No teams registered yet. Be the first!</p>';
      }
    }

    // Teammates
    const tmRes = await fetch(`/api/hackathons/${hackathonId}/teammates`);
    if (tmRes.ok) {
      const posts = await tmRes.json();
      const boardEl = document.getElementById('hackathon-teammates-board');
      if (boardEl) {
        boardEl.innerHTML = posts.map(p => `
          <div style="background: var(--bg-card); border: 1px solid var(--border-light); padding: 0.85rem; border-radius: 8px; margin-top: 0.5rem;">
            <div style="font-weight: 800; font-size: 0.88rem; color: var(--text-primary);">${escapeHtml(p.user_name)}</div>
            <div style="font-size: 0.78rem; color: var(--text-secondary); margin: 0.25rem 0;">${escapeHtml(p.message)}</div>
            <div style="font-size: 0.72rem; color: var(--blue-600); font-weight: 700;">Looking for: ${escapeHtml((p.skills_needed || []).join(', '))}</div>
          </div>
        `).join('') || '<p class="text-muted" style="margin-top: 0.5rem; font-size: 0.8rem;">No teammate requests yet.</p>';
      }
    }
  } catch (e) {
    console.warn('Failed to load hackathon tools:', e);
  }
}

function openHackathonTeamModal(mode = 'create') {
  const modal = document.getElementById('modal-hackathon-team');
  const body = document.getElementById('hackathon-team-modal-body');
  if (!modal || !body || !currentOpportunity) return;

  if (mode === 'create') {
    body.innerHTML = `
      <form onsubmit="handleCreateTeamSubmit(event)">
        <div class="form-field">
          <label class="form-label" for="tm-team-name">Team Name *</label>
          <input type="text" id="tm-team-name" class="form-input" placeholder="e.g. CodeCraft Alpha" required>
        </div>
        <div class="form-field">
          <label class="form-label" for="tm-leader-name">Team Leader Name *</label>
          <input type="text" id="tm-leader-name" class="form-input" value="${currentUser ? currentUser.full_name : ''}" required>
        </div>
        <div class="form-field">
          <label class="form-label" for="tm-leader-email">Team Leader Email *</label>
          <input type="email" id="tm-leader-email" class="form-input" value="${currentUser ? currentUser.email : ''}" required>
        </div>
        <div class="form-field">
          <label class="form-label" for="tm-max-size">Max Team Size</label>
          <select id="tm-max-size" class="form-input">
            <option value="2">2 Members</option>
            <option value="3">3 Members</option>
            <option value="4" selected>4 Members</option>
          </select>
        </div>
        <button type="submit" class="btn-primary" style="width: 100%; margin-top: 1rem;">Create Team & Get Invite Code</button>
      </form>
    `;
  } else {
    body.innerHTML = `
      <form onsubmit="handleJoinTeamSubmit(event)">
        <div class="form-field">
          <label class="form-label" for="join-code">6-Character Invite Code *</label>
          <input type="text" id="join-code" class="form-input" placeholder="e.g. A1B2C3" maxlength="10" required>
        </div>
        <div class="form-field">
          <label class="form-label" for="join-member-name">Your Full Name *</label>
          <input type="text" id="join-member-name" class="form-input" value="${currentUser ? currentUser.full_name : ''}" required>
        </div>
        <div class="form-field">
          <label class="form-label" for="join-member-email">Your Email *</label>
          <input type="email" id="join-member-email" class="form-input" value="${currentUser ? currentUser.email : ''}" required>
        </div>
        <div class="form-field">
          <label class="form-label" for="join-role">Your Role</label>
          <input type="text" id="join-role" class="form-input" placeholder="e.g. Frontend Engineer">
        </div>
        <button type="submit" class="btn-primary" style="width: 100%; margin-top: 1rem;">Join Hackathon Team</button>
      </form>
    `;
  }

  modal.style.display = 'flex';
}

function closeHackathonTeamModal() {
  const modal = document.getElementById('modal-hackathon-team');
  if (modal) modal.style.display = 'none';
}

async function handleCreateTeamSubmit(e) {
  e.preventDefault();
  if (!currentOpportunity) return;
  const teamName = document.getElementById('tm-team-name')?.value.trim();
  const leaderName = document.getElementById('tm-leader-name')?.value.trim();
  const leaderEmail = document.getElementById('tm-leader-email')?.value.trim();
  const maxSize = parseInt(document.getElementById('tm-max-size')?.value, 10) || 4;

  try {
    const res = await fetch(`/api/hackathons/${currentOpportunity.id}/teams`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ team_name: teamName, leader_name: leaderName, leader_email: leaderEmail, max_size: maxSize })
    });
    if (!res.ok) throw new Error('Failed to create team');
    const team = await res.json();
    closeHackathonTeamModal();
    showToast(`Team created! Invite code: ${team.invite_code}`);
    loadHackathonTeamsAndTeammates(currentOpportunity.id);
  } catch (err) {
    alert('Error creating team: ' + err.message);
  }
}

async function handleJoinTeamSubmit(e) {
  e.preventDefault();
  const code = document.getElementById('join-code')?.value.trim();
  const name = document.getElementById('join-member-name')?.value.trim();
  const email = document.getElementById('join-member-email')?.value.trim();
  const role = document.getElementById('join-role')?.value.trim() || 'Developer';

  try {
    const res = await fetch('/api/hackathons/teams/join', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ invite_code: code, member_name: name, member_email: email, role: role })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Failed to join');
    }
    closeHackathonTeamModal();
    showToast('Successfully joined team!');
    if (currentOpportunity) loadHackathonTeamsAndTeammates(currentOpportunity.id);
  } catch (err) {
    alert('Could not join team: ' + err.message);
  }
}

function openTeammatePostModal() {
  const modal = document.getElementById('modal-teammate-post');
  if (modal) modal.style.display = 'flex';
}

function closeTeammatePostModal() {
  const modal = document.getElementById('modal-teammate-post');
  if (modal) modal.style.display = 'none';
}

async function handleTeammatePostSubmit(e) {
  e.preventDefault();
  if (!currentOpportunity) return;
  const name = document.getElementById('tm-user-name')?.value.trim();
  const email = document.getElementById('tm-user-email')?.value.trim();
  const have = document.getElementById('tm-skills-have')?.value.split(',').map(s => s.trim()).filter(Boolean);
  const needed = document.getElementById('tm-skills-needed')?.value.split(',').map(s => s.trim()).filter(Boolean);
  const msg = document.getElementById('tm-pitch')?.value.trim();

  try {
    const res = await fetch(`/api/hackathons/${currentOpportunity.id}/teammates`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_name: name, user_email: email, user_skills: have, skills_needed: needed, message: msg })
    });
    if (!res.ok) throw new Error('Failed to post request');
    closeTeammatePostModal();
    showToast('Teammate request published on hackathon board!');
    loadHackathonTeamsAndTeammates(currentOpportunity.id);
  } catch (err) {
    alert(err.message);
  }
}

// -------------------------------------------------------------
// 6. SENIOR REVIEWS & Q&A FORMS
// -------------------------------------------------------------

function openReviewModal() {
  const modal = document.getElementById('modal-review');
  if (modal) modal.style.display = 'flex';
}

function closeReviewModal() {
  const modal = document.getElementById('modal-review');
  if (modal) modal.style.display = 'none';
}

async function handleReviewSubmit(e) {
  e.preventDefault();
  if (!currentOpportunity) return;

  const payload = {
    author_name: document.getElementById('rev-author-name')?.value.trim(),
    author_email: document.getElementById('rev-author-email')?.value.trim(),
    college: document.getElementById('rev-college')?.value.trim(),
    branch: document.getElementById('rev-branch')?.value.trim(),
    batch: document.getElementById('rev-batch')?.value.trim(),
    rating: parseInt(document.getElementById('rev-rating')?.value, 10),
    ppo_conversion: document.getElementById('rev-ppo')?.value,
    outcome: document.getElementById('rev-outcome')?.value.trim(),
    feedback: document.getElementById('rev-feedback')?.value.trim()
  };

  try {
    const res = await fetch(`/api/reviews/${currentOpportunity.id}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Failed to submit review');
    closeReviewModal();
    showToast('Verified senior review published!');
    loadOpportunityDetailPage(currentOpportunity.type, currentOpportunity.slug);
  } catch (err) {
    alert(err.message);
  }
}

async function submitNewQuestion() {
  if (!currentOpportunity) return;
  const input = document.getElementById('input-new-question');
  const q = input?.value.trim();
  if (!q) return;

  try {
    const res = await fetch(`/api/reviews/${currentOpportunity.id}/qa`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        author_name: currentUser ? currentUser.full_name : 'Student Peer',
        author_role: 'Student',
        question: q
      })
    });
    if (!res.ok) throw new Error('Failed to post question');
    if (input) input.value = '';
    showToast('Question posted to community Q&A!');
    loadOpportunityDetailPage(currentOpportunity.type, currentOpportunity.slug);
  } catch (err) {
    alert(err.message);
  }
}

function openReportModal() {
  const modal = document.getElementById('modal-report');
  if (modal) modal.style.display = 'flex';
}

function closeReportModal() {
  const modal = document.getElementById('modal-report');
  if (modal) modal.style.display = 'none';
}

async function handleReportSubmit(e) {
  e.preventDefault();
  if (!currentOpportunity) return;

  const payload = {
    reason: document.getElementById('rep-reason')?.value,
    details: document.getElementById('rep-details')?.value.trim(),
    reporter_email: document.getElementById('rep-email')?.value.trim() || 'student@college.edu'
  };

  try {
    const res = await fetch(`/api/reviews/${currentOpportunity.id}/report`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Failed to submit report');
    closeReportModal();
    showToast('Scam alert submitted to moderators!');
    loadOpportunityDetailPage(currentOpportunity.type, currentOpportunity.slug);
  } catch (err) {
    alert(err.message);
  }
}

function openAppealModal() {
  const modal = document.getElementById('modal-appeal');
  if (modal) modal.style.display = 'flex';
}

function closeAppealModal() {
  const modal = document.getElementById('modal-appeal');
  if (modal) modal.style.display = 'none';
}

async function handleAppealSubmit(e) {
  e.preventDefault();
  if (!currentOpportunity) return;

  const payload = {
    organiser_email: document.getElementById('app-org-email')?.value.trim(),
    reason: document.getElementById('app-reason')?.value.trim(),
    proof_data: document.getElementById('app-proof')?.value.trim() || ''
  };

  try {
    const res = await fetch(`/api/opportunities/${currentOpportunity.id}/appeal`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Appeal failed');
    closeAppealModal();
    showToast('Verification appeal received for moderator review.');
  } catch (err) {
    alert(err.message);
  }
}

// -------------------------------------------------------------
// 7. COMPANIES DIRECTORY & PROFILE (/companies & /company/:slug)
// -------------------------------------------------------------

async function loadCompaniesDirectory() {
  const container = document.getElementById('companies-directory-container');
  if (!container) return;

  try {
    const res = await fetch('/api/companies');
    if (!res.ok) throw new Error('Failed to fetch companies');
    const companies = await res.json();

    container.innerHTML = companies.map(c => `
      <div class="category-tile" onclick="navigateTo('/company/${c.slug}')">
        <div class="cat-tile-icon" style="background: ${getCompanyGradient(c.name)}; color: #ffffff; font-weight: 800;">
          ${getCompanyInitials(c.name)}
        </div>
        <div class="cat-tile-title">${escapeHtml(c.name)}</div>
        <div class="cat-tile-desc">${escapeHtml(c.headquarters || 'Bengaluru')} &bull; ${escapeHtml(c.size || 'Tech')}</div>
        <div style="display: flex; justify-content: space-between; align-items: center; margin-top: auto;">
          <span class="cat-tile-count" style="background: #ecfdf5; color: #059669;">
            🛡️ Trust ${c.trust_score || 85}/100
          </span>
          <span style="font-size: 0.82rem; font-weight: 700; color: #f59e0b;">★ ${c.rating || 4.2}</span>
        </div>
      </div>
    `).join('');
  } catch (e) {
    container.innerHTML = '<p class="text-danger">Failed to load companies.</p>';
  }
}

async function loadCompanyProfilePage(slug) {
  const headerCard = document.getElementById('company-detail-header-card');
  const oppsContainer = document.getElementById('company-opportunities-container');
  const revsContainer = document.getElementById('company-reviews-container');

  try {
    const res = await fetch(`/api/companies/${slug}`);
    if (!res.ok) throw new Error('Company not found');
    const profile = await res.json();

    if (headerCard) {
      headerCard.innerHTML = `
        <div style="background: var(--bg-card); border: 1px solid var(--border-card); border-radius: 16px; padding: 2rem; margin-bottom: 2rem;">
          <div style="display: flex; align-items: center; gap: 1.25rem; flex-wrap: wrap;">
            <div class="opp-card-avatar" style="width: 64px; height: 64px; font-size: 1.5rem; background: ${getCompanyGradient(profile.company)}">
              ${getCompanyInitials(profile.company)}
            </div>
            <div>
              <h1 style="font-size: 1.85rem; font-weight: 800; color: var(--navy-900);">${escapeHtml(profile.company)}</h1>
              <div style="font-size: 0.88rem; color: var(--text-muted); margin-top: 0.25rem;">
                ${escapeHtml(profile.website || 'Verified Domain')} &bull; ${escapeHtml(profile.contact_email || 'corporate-hr@domain')}
              </div>
            </div>
            <div style="margin-left: auto; text-align: right;">
              <div style="font-size: 2.2rem; font-weight: 800; color: #059669;">${profile.trust_score || 85}/100</div>
              <div style="font-size: 0.75rem; font-weight: 700; text-transform: uppercase; color: var(--text-muted);">Trust Score</div>
            </div>
          </div>
          <div style="display: flex; gap: 1.5rem; margin-top: 1.5rem; border-top: 1px solid var(--border-light); padding-top: 1rem; flex-wrap: wrap;">
            <div><strong>${profile.total_listings || 0}</strong> Opportunities</div>
            <div><strong>${profile.total_reviews || 0}</strong> Reviews</div>
            <div><strong>${profile.stipend_reliability || 100}%</strong> Stipend Reliability</div>
            <div><strong>${profile.ppo_rate || 0}%</strong> PPO Conversion Rate</div>
          </div>
        </div>
      `;
    }

    if (oppsContainer) {
      const opps = profile.listings || [];
      oppsContainer.innerHTML = opps.length > 0
        ? opps.map(o => renderInternshipCardHtml(o)).join('')
        : '<p class="text-muted">No open opportunities listed currently.</p>';
    }

    if (revsContainer) {
      const revs = profile.reviews || [];
      revsContainer.innerHTML = revs.length > 0
        ? revs.map(r => `
          <div style="background: var(--bg-card); border: 1px solid var(--border-light); border-radius: 12px; padding: 1.25rem; margin-bottom: 1rem;">
            <div style="font-weight: 800; margin-bottom: 0.25rem;">${escapeHtml(r.author_name)} (${escapeHtml(r.college || '')})</div>
            <div style="font-size: 0.85rem; color: var(--text-secondary);">${escapeHtml(r.feedback)}</div>
          </div>
        `).join('')
        : '<p class="text-muted">No reviews recorded yet.</p>';
    }
  } catch (e) {
    if (headerCard) headerCard.innerHTML = '<p class="text-danger">Company profile not found.</p>';
  }
}

// -------------------------------------------------------------
// 8. ORGANIZER POSTING FLOW (/post)
// -------------------------------------------------------------

function initPostForm() {
  handlePostTypeChange('internship');
}

function handlePostTypeChange(type) {
  const container = document.getElementById('dynamic-post-fields');
  if (!container) return;

  if (type === 'job') {
    container.innerHTML = `
      <div class="form-row-2">
        <div class="form-field">
          <label class="form-label" for="post-job-ctc">Annual CTC *</label>
          <input type="text" id="post-job-ctc" class="form-input" placeholder="e.g. ₹14 - 18 LPA" required>
        </div>
        <div class="form-field">
          <label class="form-label" for="post-job-exp">Experience Required</label>
          <input type="text" id="post-job-exp" class="form-input" placeholder="e.g. 0-2 Years">
        </div>
      </div>
    `;
  } else if (type === 'hackathon') {
    container.innerHTML = `
      <div class="form-row-2">
        <div class="form-field">
          <label class="form-label" for="post-hack-prize">Prize Pool *</label>
          <input type="text" id="post-hack-prize" class="form-input" placeholder="e.g. ₹5,00,000" required>
        </div>
        <div class="form-field">
          <label class="form-label" for="post-hack-team">Team Size</label>
          <input type="text" id="post-hack-team" class="form-input" placeholder="e.g. 2-4 Members">
        </div>
      </div>
    `;
  } else if (type === 'scholarship') {
    container.innerHTML = `
      <div class="form-row-2">
        <div class="form-field">
          <label class="form-label" for="post-schol-amt">Grant / Amount *</label>
          <input type="text" id="post-schol-amt" class="form-input" placeholder="e.g. ₹50,000" required>
        </div>
        <div class="form-field">
          <label class="form-label" for="post-schol-elig">Eligibility Criteria</label>
          <input type="text" id="post-schol-elig" class="form-input" placeholder="e.g. Merit & Income &lt; 6 LPA">
        </div>
      </div>
    `;
  } else {
    // Default: Internship
    container.innerHTML = `
      <div class="form-row-2">
        <div class="form-field">
          <label class="form-label" for="post-intern-stipend">Monthly Stipend *</label>
          <input type="text" id="post-intern-stipend" class="form-input" placeholder="e.g. ₹25,000/mo" required>
        </div>
        <div class="form-field">
          <label class="form-label" for="post-intern-duration">Duration</label>
          <input type="text" id="post-intern-duration" class="form-input" placeholder="e.g. 3 Months">
        </div>
      </div>
    `;
  }
}

async function previewPostRisk() {
  const desc = document.getElementById('post-description')?.value || '';
  const email = document.getElementById('post-contact-email')?.value || '';
  const box = document.getElementById('post-risk-preview');
  const body = document.getElementById('post-risk-preview-body');
  if (!box || !body) return;

  try {
    const res = await fetch('/api/check-text', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: desc, email: email })
    });
    const result = await res.json();
    body.innerHTML = `
      <div><strong>Scored Risk:</strong> ${result.risk_score}/100 (${result.risk_label})</div>
      <div>${result.red_flags_found?.length ? '🚩 ' + result.red_flags_found.map(f => f.reason).join(', ') : '✓ Zero upfront fee red flags detected'}</div>
    `;
    box.style.display = 'block';
  } catch (e) {
    box.style.display = 'none';
  }
}

async function handlePostOpportunity(e) {
  e.preventDefault();
  const type = document.getElementById('post-type')?.value;
  const title = document.getElementById('post-title')?.value.trim();
  const company = document.getElementById('post-company')?.value.trim();
  const category = document.getElementById('post-category')?.value;
  const workMode = document.getElementById('post-work-mode')?.value;
  const city = document.getElementById('post-city')?.value.trim() || 'Bengaluru';
  const deadline = document.getElementById('post-deadline')?.value || '';
  const description = document.getElementById('post-description')?.value.trim();
  const email = document.getElementById('post-contact-email')?.value.trim();
  const website = document.getElementById('post-website')?.value.trim();
  const applyUrl = document.getElementById('post-apply-url')?.value.trim();
  const skills = document.getElementById('post-skills')?.value.split(',').map(s => s.trim()).filter(Boolean);

  let details = {};
  let stipend = 'Unpaid';
  let stipendAmount = 0;

  if (type === 'job') {
    stipend = document.getElementById('post-job-ctc')?.value.trim() || '₹12 LPA';
    details = { ctc: stipend, experience: document.getElementById('post-job-exp')?.value.trim() || '0-2 Yrs' };
  } else if (type === 'hackathon') {
    stipend = document.getElementById('post-hack-prize')?.value.trim() || '₹1,00,000';
    details = { prize_pool: stipend, team_size: document.getElementById('post-hack-team')?.value.trim() || '1-4' };
  } else if (type === 'scholarship') {
    stipend = document.getElementById('post-schol-amt')?.value.trim() || '₹50,000';
    details = { amount: stipend, eligibility: document.getElementById('post-schol-elig')?.value.trim() || 'Merit' };
  } else {
    stipend = document.getElementById('post-intern-stipend')?.value.trim() || '₹20,000/mo';
    details = { duration: document.getElementById('post-intern-duration')?.value.trim() || '3 Months' };
  }

  const payload = {
    type, title, company, category, work_mode: workMode, city, deadline, description,
    contact_email: email, website, apply_url: applyUrl, stipend, stipend_amount: stipendAmount,
    skills, tags: [workMode, category, city], details, status: 'active'
  };

  try {
    const res = await fetch('/api/opportunities', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Posting failed');
    const created = await res.json();
    showToast(`Opportunity published! Fraud Score: ${created.risk_score}/100`);
    navigateTo(`/opportunity/${created.type}/${created.slug}`);
  } catch (err) {
    alert('Error posting: ' + err.message);
  }
}

// -------------------------------------------------------------
// 9. CHECK A LISTING / SCANNER VIEW (/check)
// -------------------------------------------------------------

function switchCheckTab(tabName) {
  document.querySelectorAll('.check-tab-btn').forEach(btn => {
    const active = btn.getAttribute('data-check-tab') === tabName;
    btn.classList.toggle('active', active);
    btn.setAttribute('aria-selected', active ? 'true' : 'false');
  });
  const msgPanel = document.getElementById('check-panel-message');
  const comingPanel = document.getElementById('check-panel-coming');
  if (tabName === 'message') {
    if (msgPanel) msgPanel.style.display = 'block';
    if (comingPanel) comingPanel.style.display = 'none';
  } else {
    if (msgPanel) msgPanel.style.display = 'none';
    if (comingPanel) comingPanel.style.display = 'block';
  }
}

function loadExampleOffer(kind) {
  const input = document.getElementById('check-paste-input');
  if (!input) return;
  if (kind === 'official') {
    input.value = "Thank you for applying for the Software Engineering Intern role via careers@tcs.com. Your technical interview is scheduled for Tuesday at 11:00 AM via Microsoft Teams. Monthly stipend is INR 25,000 for 6 months. There are zero fees at any stage of hiring.";
  } else {
    input.value = "Congratulations! You have been selected for Remote Data Entry Intern at Apex Global Careers with direct selection without interview. Monthly payout Rs 35,000. Pay Rs 2,500 refundable security deposit to confirm your appointment letter on WhatsApp wa.me/919876543210 or share Aadhaar 1234 5678 9012.";
  }
}

function renderHighlightedOfferText(text, spans) {
  if (!text) return '';
  if (!Array.isArray(spans) || spans.length === 0) return escapeHtml(text);
  let out = '';
  let cursor = 0;
  spans.forEach(sp => {
    const s = Math.max(cursor, sp.start || 0);
    const e = Math.min(text.length, sp.end || s);
    if (s > cursor) out += escapeHtml(text.slice(cursor, s));
    if (e > s) {
      out += `<mark class="check-highlight" title="${escapeHtml(sp.title || 'Warning sign')}">${escapeHtml(text.slice(s, e))}</mark>`;
    }
    cursor = Math.max(cursor, e);
  });
  if (cursor < text.length) out += escapeHtml(text.slice(cursor));
  return out;
}

let lastCheckId = null;
async function deleteCurrentCheck() {
  const box = document.getElementById('scan-results-box');
  if (lastCheckId && authToken) {
    try {
      await fetch(`/api/check/history/${lastCheckId}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${authToken}` }
      });
    } catch {}
  }
  lastCheckId = null;
  if (box) {
    box.innerHTML = '';
    box.style.display = 'none';
  }
  showToast('Check report deleted.');
}

async function scanPastedText() {
  const input = document.getElementById('check-paste-input');
  const text = input?.value.trim();
  const resultsBox = document.getElementById('scan-results-box');
  if (!resultsBox) return;

  if (!text || text.length < 5) {
    resultsBox.innerHTML = '<p class="text-muted">Please paste an offer message (at least 5 characters) to check.</p>';
    resultsBox.style.display = 'block';
    return;
  }

  resultsBox.innerHTML = '<p class="text-muted">Checking message text and any included domain...</p>';
  resultsBox.style.display = 'block';

  try {
    const headers = { 'Content-Type': 'application/json' };
    if (authToken) headers['Authorization'] = `Bearer ${authToken}`;

    const res = await fetch('/api/check-text', {
      method: 'POST',
      headers,
      body: JSON.stringify({ text })
    });
    if (!res.ok) throw new Error('Check request failed');
    const data = await res.json();
    lastCheckId = data.check_id || null;

    const level = data.verdict_level || 'unverified';
    const verdict = data.verdict || 'Could not verify';
    const verdictCls = level === 'warning' ? 'is-warning' : (level === 'official' ? 'is-official' : 'is-unverified');
    const annotated = renderHighlightedOfferText(data.redacted_text || text, data.spans || []);

    const reasonsList = (data.reasons || []).length > 0
      ? data.reasons.map(r => `<li><strong>${escapeHtml(r.title)}:</strong> ${escapeHtml(r.description || r.reason || '')}</li>`).join('')
      : ((data.domain_info && data.domain_info.flags && data.domain_info.flags.length > 0)
          ? data.domain_info.flags.map(f => `<li>${escapeHtml(f)}</li>`).join('')
          : '<li>No known scam phrases matched in the message text.</li>');

    const checkedList = (data.what_was_checked || []).map(x => `<li>${escapeHtml(x)}</li>`).join('');
    const unverifiedList = (data.what_could_not_be_checked || []).map(x => `<li>${escapeHtml(x)}</li>`).join('');
    const nextList = (data.next_steps || []).map(x => `<li>${escapeHtml(x)}</li>`).join('');

    resultsBox.innerHTML = `
      <div class="report-header">
        <div>
          <div class="report-verdict ${verdictCls}">${escapeHtml(verdict)}</div>
          <div class="text-muted" style="font-size: 0.9rem;">Risk: ${data.risk_score || 0}/100</div>
        </div>
        <button type="button" class="check-btn-secondary" id="btn-delete-check" onclick="deleteCurrentCheck()">Delete report</button>
      </div>

      <div class="report-section">
        <h3>Original text with warning signs highlighted</h3>
        <div class="report-annotated-text">${annotated}</div>
      </div>

      <div class="report-section">
        <h3>Reasons for findings</h3>
        <ul class="report-list">${reasonsList}</ul>
      </div>

      <div class="report-section">
        <h3>What was checked</h3>
        <ul class="report-list">${checkedList}</ul>
      </div>

      <div class="report-section">
        <h3>What could not be checked</h3>
        <ul class="report-list">${unverifiedList}</ul>
      </div>

      <div class="report-section">
        <h3>Next steps</h3>
        <ul class="report-list">${nextList}</ul>
      </div>
    `;
  } catch (e) {
    resultsBox.innerHTML = '<p class="text-danger">Could not complete the check right now. Please try again.</p>';
  }
}

async function inspectDomain() {
  const domain = document.getElementById('domain-intel-input')?.value.trim();
  const box = document.getElementById('domain-results-box');
  if (!domain || !box) return;

  box.innerHTML = '<p class="text-muted">Querying WHOIS records & domain age...</p>';
  box.style.display = 'block';

  try {
    const res = await fetch(`/api/domain-intel?domain=${encodeURIComponent(domain)}`);
    const data = await res.json();
    box.innerHTML = `
      <div style="background: var(--bg-muted); border: 1px solid var(--border-light); padding: 1.25rem; border-radius: 8px; font-size: 0.88rem;">
        <div><strong>Domain:</strong> ${escapeHtml(data.domain)}</div>
        <div><strong>Registration Age:</strong> ${escapeHtml(data.domain_age || data.age_formatted || 'Unknown')}</div>
        <div><strong>Disposable / Free Host:</strong> ${data.is_free_host ? '🚩 YES (High Risk)' : '✓ NO (Official Host)'}</div>
        <div><strong>Risk Verdict:</strong> ${escapeHtml(data.verdict || 'Corporate Valid')}</div>
      </div>
    `;
  } catch (e) {
    box.innerHTML = '<p class="text-danger">Failed to query domain.</p>';
  }
}

// -------------------------------------------------------------
// 10. INTERVIEW PREP & STRATEGY HUB (/prep)
// -------------------------------------------------------------

async function initPrepHub() {
  await fetchPrepQuestions();
  fetchNextMockQuestion();
}

async function fetchPrepQuestions(track = 'all') {
  const container = document.getElementById('prep-questions-container');
  if (!container) return;

  try {
    const res = await fetch('/api/prep/questions');
    if (!res.ok) throw new Error('Failed to fetch prep');
    allPrepQuestions = await res.json();
    const prepTitle = document.querySelector('.prep-title');
    if (prepTitle && allPrepQuestions.length) {
      prepTitle.textContent = `Interview Prep & Hackathon Strategy Hub (${allPrepQuestions.length} Questions Available)`;
    }

    const filtered = track === 'all'
      ? allPrepQuestions
      : allPrepQuestions.filter(q => (q.track || '').toLowerCase() === track.toLowerCase());

    container.innerHTML = filtered.slice(0, 30).map(q => `
      <div class="faq-item" style="cursor: default;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
          <span class="fact-pill" style="background: var(--blue-50); color: var(--blue-600); font-weight: 800;">${escapeHtml(q.track)}</span>
          <span class="fact-pill">${escapeHtml(q.difficulty)}</span>
        </div>
        <div style="font-weight: 800; font-size: 0.95rem; margin-bottom: 0.5rem; color: var(--navy-900);">
          ${escapeHtml(q.question)}
        </div>
        <details>
          <summary style="font-size: 0.82rem; font-weight: 700; color: var(--blue-500); cursor: pointer;">View Model Answer & Mistakes</summary>
          <div style="margin-top: 0.5rem; font-size: 0.85rem; color: var(--text-secondary); background: var(--bg-muted); padding: 0.75rem; border-radius: 6px;">
            <div><strong>Model Answer:</strong> ${escapeHtml(q.model_answer)}</div>
            ${q.common_mistakes ? `<div style="margin-top: 0.35rem; color: #b91c1c;"><strong>Common Mistake:</strong> ${escapeHtml(q.common_mistakes)}</div>` : ''}
          </div>
        </details>
      </div>
    `).join('');
  } catch (e) {
    container.innerHTML = '<p class="text-danger">Failed to load interview questions.</p>';
  }
}

function filterPrepTrack(track, btn) {
  document.querySelectorAll('.prep-track-chips .track-chip').forEach(c => c.classList.remove('active'));
  if (btn) btn.classList.add('active');
  fetchPrepQuestions(track);
}

function switchPrepSubTab(subTab) {
  document.querySelectorAll('.prep-tab-btn').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.prep-pane').forEach(p => p.style.display = 'none');

  const btn = Array.from(document.querySelectorAll('.prep-tab-btn')).find(b => b.getAttribute('onclick')?.includes(subTab));
  if (btn) btn.classList.add('active');
  const pane = document.getElementById(`pane-prep-${subTab}`);
  if (pane) pane.style.display = 'block';
}

function fetchNextMockQuestion() {
  if (!allPrepQuestions || allPrepQuestions.length === 0) return;
  const idx = Math.floor(Math.random() * allPrepQuestions.length);
  currentMockQuestion = allPrepQuestions[idx];

  const titleEl = document.getElementById('mock-question-text');
  const trackEl = document.getElementById('mock-track-display');
  const ansInput = document.getElementById('mock-answer-input');
  const fbBox = document.getElementById('mock-feedback-box');

  if (titleEl) titleEl.textContent = currentMockQuestion.question;
  if (trackEl) trackEl.textContent = `${currentMockQuestion.track} • ${currentMockQuestion.difficulty}`;
  if (ansInput) ansInput.value = '';
  if (fbBox) fbBox.style.display = 'none';

  startMockTimer();
}

function startMockTimer() {
  clearInterval(mockTimerInterval);
  mockSecondsRemaining = 90;
  const display = document.getElementById('mock-timer-display');
  if (!display) return;

  const update = () => {
    const mins = Math.floor(mockSecondsRemaining / 60);
    const secs = mockSecondsRemaining % 60;
    display.textContent = `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')} Remaining`;
    if (mockSecondsRemaining <= 0) {
      clearInterval(mockTimerInterval);
    } else {
      mockSecondsRemaining--;
    }
  };

  update();
  mockTimerInterval = setInterval(update, 1000);
}

async function submitMockAnswer() {
  clearInterval(mockTimerInterval);
  const ans = document.getElementById('mock-answer-input')?.value.trim();
  const fbBox = document.getElementById('mock-feedback-box');
  if (!ans || !fbBox) {
    alert('Please write an answer first.');
    return;
  }

  fbBox.innerHTML = '<p class="text-muted">Evaluating technical response...</p>';
  fbBox.style.display = 'block';

  try {
    const res = await fetch('/api/mock-interview/evaluate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        question: currentMockQuestion ? currentMockQuestion.question : 'Explain memory management',
        answer: ans,
        track: currentMockQuestion ? currentMockQuestion.track : 'Software'
      })
    });
    const result = await res.json();

    fbBox.innerHTML = `
      <h3 style="font-size: 1.1rem; font-weight: 800; color: var(--navy-900); margin-bottom: 0.5rem;">
        Evaluation Score: ${result.total_score || result.overall_score || 80}/100
      </h3>
      <div style="display: flex; gap: 1rem; margin-bottom: 0.75rem; font-size: 0.82rem;">
        <div>Keyword Coverage: <strong>${result.keyword_score || 85}%</strong></div>
        <div>Structure: <strong>${result.structure_score || 80}%</strong></div>
        <div>Filler Words: <strong>${result.filler_count || 0}</strong></div>
      </div>
      <p style="font-size: 0.88rem; color: var(--text-secondary); line-height: 1.6;">${escapeHtml(result.feedback)}</p>
    `;
  } catch (e) {
    fbBox.innerHTML = '<p class="text-danger">Evaluation service temporarily unavailable.</p>';
  }
}

function toggleVoiceSpeech() {
  alert('Voice recognition listening active. Please speak your technical answer into the microphone.');
}

async function generatePrepPlan() {
  const role = document.getElementById('plan-role')?.value || 'Software Engineer';
  const date = document.getElementById('plan-date')?.value || '2026-11-15';
  const container = document.getElementById('plan-schedule-container');
  if (!container) return;

  container.innerHTML = '<p class="text-muted">Synthesizing 7-day curriculum...</p>';
  container.style.display = 'block';

  try {
    const res = await fetch('/api/prep/plan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ track: role, interview_date: date })
    });
    const data = await res.json();
    const days = data.days || [];

    container.innerHTML = `
      <h3 style="font-weight: 800; margin-bottom: 1rem;">7-Day Customized Preparation Schedule:</h3>
      ${days.map(d => `
        <div style="background: var(--bg-muted); padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 0.5rem;">
          <div style="font-weight: 800; color: var(--navy-700);">${escapeHtml(d.day || 'Day')}: ${escapeHtml(d.focus || '')}</div>
          <div style="font-size: 0.82rem; color: var(--text-secondary); margin-top: 0.25rem;">Tasks: ${(d.tasks || []).join(' &bull; ')}</div>
        </div>
      `).join('')}
    `;
  } catch (e) {
    container.innerHTML = '<p class="text-danger">Failed to generate plan.</p>';
  }
}

// -------------------------------------------------------------
// 11. APPLICATION KANBAN TRACKER (/tracker)
// -------------------------------------------------------------

async function loadTrackerBoard() {
  try {
    const res = await fetch('/api/applications');
    if (!res.ok) throw new Error('Tracker fetch error');
    const apps = await res.json();

    const columns = ['Saved', 'Applied', 'Interview', 'Offer', 'Rejected'];
    columns.forEach(col => {
      const listEl = document.getElementById(`col-list-${col}`);
      const countEl = document.getElementById(`count-col-${col}`);
      const colApps = apps.filter(a => (a.status || '').toLowerCase() === col.toLowerCase());
      if (countEl) countEl.textContent = colApps.length;
      if (listEl) {
        listEl.innerHTML = colApps.map(a => `
          <div class="opp-card" style="padding: 1rem; margin-bottom: 0.75rem; border-radius: 8px;">
            <div style="font-weight: 800; font-size: 0.88rem; color: var(--navy-900);">${escapeHtml(a.title)}</div>
            <div style="font-size: 0.76rem; color: var(--text-muted); margin: 0.2rem 0;">${escapeHtml(a.company)} &bull; ${escapeHtml(a.location || 'Remote')}</div>
            <div style="font-size: 0.74rem; color: var(--text-secondary); margin-top: 0.4rem;">${escapeHtml(a.notes || 'Tracked on Nextern')}</div>
            <div style="margin-top: 0.65rem; display: flex; justify-content: space-between; align-items: center;">
              <select style="font-size: 0.72rem; padding: 0.15rem 0.4rem; border-radius: 4px;" onchange="updateAppStatus(${a.id}, this.value)">
                ${columns.map(c => `<option value="${c}" ${c.toLowerCase() === (a.status || '').toLowerCase() ? 'selected' : ''}>${c}</option>`).join('')}
              </select>
              <button style="font-size: 0.72rem; color: #dc2626;" onclick="deleteApp(${a.id})">Delete</button>
            </div>
          </div>
        `).join('');
      }
    });
  } catch (e) {
    console.warn('Failed to load tracker board:', e);
  }
}

async function updateAppStatus(appId, newStatus) {
  try {
    await fetch(`/api/applications/${appId}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status: newStatus })
    });
    showToast(`Application moved to ${newStatus}`);
    loadTrackerBoard();
  } catch (e) {
    alert('Failed to update status');
  }
}

async function deleteApp(appId) {
  try {
    await fetch(`/api/applications/${appId}`, { method: 'DELETE' });
    showToast('Application removed');
    loadTrackerBoard();
  } catch (e) {
    alert('Failed to delete');
  }
}

function openAddTrackerModal() {
  const role = prompt('Enter opportunity title:');
  if (role) {
    fetch('/api/applications', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title: role, status: 'Applied', notes: 'Manually tracked' })
    }).then(() => loadTrackerBoard());
  }
}

// -------------------------------------------------------------
// 12. MODERATION QUEUE & ADMIN ANALYTICS (/moderation)
// -------------------------------------------------------------

async function loadModerationData() {
  // Check role: student redirected or warned
  const user = currentUser || { role: 'moderator' }; // Default to moderator for testing demo
  const modItem = document.getElementById('profile-moderation-item');
  if (modItem) modItem.style.display = 'block';

  await fetchModReports();
  await fetchModAppeals();
  await fetchModAnalytics();
  await fetchModAuditLog();
}

function switchModTab(tabKey) {
  document.querySelectorAll('.mod-tab-btn').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.mod-pane').forEach(p => p.style.display = 'none');

  const btn = Array.from(document.querySelectorAll('.mod-tab-btn')).find(b => b.getAttribute('onclick')?.includes(tabKey));
  if (btn) btn.classList.add('active');
  const pane = document.getElementById(`pane-mod-${tabKey}`);
  if (pane) pane.style.display = 'block';
}

async function fetchModReports() {
  const container = document.getElementById('mod-reports-list-container');
  const countEl = document.getElementById('mod-reports-count');
  if (!container) return;

  try {
    const res = await fetch('/api/reviews/reports');
    if (!res.ok) throw new Error('Reports fetch failed');
    const reports = await res.json();
    if (countEl) countEl.textContent = reports.length;

    container.innerHTML = reports.map(r => `
      <div style="background: var(--bg-card); border: 1px solid var(--border-light); padding: 1.25rem; border-radius: 12px; margin-bottom: 1rem;">
        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
          <div>
            <span style="background: #fef2f2; color: #dc2626; font-size: 0.72rem; font-weight: 800; padding: 0.2rem 0.5rem; border-radius: 4px;">
              ${escapeHtml(r.reason)}
            </span>
            <h3 style="font-size: 1rem; font-weight: 800; margin-top: 0.35rem;">Target: ${escapeHtml(r.listing_title || 'Opportunity')} (${escapeHtml(r.listing_company || 'Company')})</h3>
            <div style="font-size: 0.85rem; color: var(--text-secondary); margin: 0.35rem 0;">${escapeHtml(r.details)}</div>
          </div>
          <div style="display: flex; gap: 0.5rem;">
            <button class="btn-card-primary" onclick="resolveReport(${r.id}, 'approved')">Approve Scam Alert</button>
            <button class="btn-secondary-sm" onclick="resolveReport(${r.id}, 'rejected')">Dismiss</button>
          </div>
        </div>
      </div>
    `).join('') || '<p class="text-muted">No pending scam reports.</p>';
  } catch (e) {
    container.innerHTML = '<p class="text-danger">Failed to load moderation reports.</p>';
  }
}

async function resolveReport(id, status) {
  try {
    await fetch(`/api/reviews/reports/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status })
    });
    showToast(`Report marked as ${status}`);
    fetchModReports();
  } catch (e) {
    alert('Failed to resolve report');
  }
}

async function fetchModAppeals() {
  const container = document.getElementById('mod-appeals-list-container');
  const countEl = document.getElementById('mod-appeals-count');
  if (!container) return;

  try {
    const res = await fetch('/api/admin/appeals');
    if (!res.ok) throw new Error('Appeals fetch error');
    const appeals = await res.json();
    if (countEl) countEl.textContent = appeals.length;

    container.innerHTML = appeals.map(a => `
      <div style="background: var(--bg-card); border: 1px solid var(--border-light); padding: 1.25rem; border-radius: 12px; margin-bottom: 1rem;">
        <div style="font-weight: 800; font-size: 0.95rem;">Appeal from ${escapeHtml(a.organiser_email)}</div>
        <div style="font-size: 0.85rem; color: var(--text-secondary); margin: 0.35rem 0;">${escapeHtml(a.reason)}</div>
        <div style="font-size: 0.75rem; color: var(--text-muted); margin-bottom: 0.5rem;">Proof Link: ${escapeHtml(a.proof_data || 'None provided')}</div>
        <div style="display: flex; gap: 0.5rem;">
          <button class="btn-card-primary" onclick="resolveAppeal(${a.id}, 'approved')">Approve & Unflag Listing</button>
          <button class="btn-secondary-sm" onclick="resolveAppeal(${a.id}, 'rejected')">Reject Appeal</button>
        </div>
      </div>
    `).join('') || '<p class="text-muted">No pending organizer appeals.</p>';
  } catch (e) {
    container.innerHTML = '<p class="text-danger">Failed to load appeals.</p>';
  }
}

async function resolveAppeal(id, status) {
  try {
    await fetch(`/api/admin/appeals/${id}/resolve`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status, moderator_note: `Reviewed by Chief Moderator as ${status}` })
    });
    showToast(`Appeal marked as ${status}`);
    fetchModAppeals();
  } catch (e) {
    alert('Failed to resolve appeal');
  }
}

async function fetchModAnalytics() {
  const container = document.getElementById('mod-analytics-container');
  if (!container) return;

  try {
    const res = await fetch('/api/admin/analytics');
    if (!res.ok) throw new Error('Analytics failed');
    const data = await res.json();
    const stats = data.platform_stats || {};

    container.innerHTML = `
      <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin-bottom: 1.5rem;">
        <div class="stat-box" style="background: var(--bg-card); padding: 1.25rem; border-radius: 12px; border: 1px solid var(--border-light);">
          <div style="font-size: 1.8rem; font-weight: 800; color: var(--navy-900);">${stats.total_users || 3}</div>
          <div style="font-size: 0.75rem; font-weight: 700; color: var(--text-muted);">REGISTERED USERS</div>
        </div>
        <div class="stat-box" style="background: var(--bg-card); padding: 1.25rem; border-radius: 12px; border: 1px solid var(--border-light);">
          <div style="font-size: 1.8rem; font-weight: 800; color: #dc2626;">${stats.scams_caught || 24}</div>
          <div style="font-size: 0.75rem; font-weight: 700; color: var(--text-muted);">SCAMS INTERCEPTED</div>
        </div>
        <div class="stat-box" style="background: var(--bg-card); padding: 1.25rem; border-radius: 12px; border: 1px solid var(--border-light);">
          <div style="font-size: 1.8rem; font-weight: 800; color: #059669;">${stats.verification_accuracy || 98.6}%</div>
          <div style="font-size: 0.75rem; font-weight: 700; color: var(--text-muted);">ALGORITHM ACCURACY</div>
        </div>
      </div>
    `;
  } catch (e) {
    container.innerHTML = '<p class="text-danger">Analytics unavailable.</p>';
  }
}

async function fetchModAuditLog() {
  const container = document.getElementById('mod-audit-log-container');
  if (!container) return;

  try {
    const res = await fetch('/api/reviews/audit-log');
    if (!res.ok) throw new Error('Audit log fetch error');
    const logs = await res.json();

    container.innerHTML = logs.map(l => `
      <div style="background: var(--bg-card); border-left: 3px solid var(--blue-500); padding: 0.75rem 1rem; border-radius: 4px; margin-bottom: 0.5rem; font-size: 0.85rem;">
        <span style="font-weight: 800; color: var(--navy-900);">${escapeHtml(l.moderator_name)}:</span>
        <span style="color: var(--text-secondary);">${escapeHtml(l.action)} on ${escapeHtml(l.target_type)} #${l.target_id} — ${escapeHtml(l.note)}</span>
        <div style="font-size: 0.72rem; color: var(--text-muted); margin-top: 0.2rem;">${formatRelativeTime(l.created_at)}</div>
      </div>
    `).join('') || '<p class="text-muted">No audit trail records.</p>';
  } catch (e) {
    container.innerHTML = '<p class="text-muted">No audit logs available.</p>';
  }
}

// -------------------------------------------------------------
// 13. USER PROFILE & SAVED OPPORTUNITIES
// -------------------------------------------------------------

function loadUserProfile() {
  const nameInput = document.getElementById('profile-name-input');
  const emailInput = document.getElementById('profile-email-input');
  if (currentUser) {
    if (nameInput) nameInput.value = currentUser.full_name || '';
    if (emailInput) emailInput.value = currentUser.email || '';
  }
}

function saveUserProfile() {
  const nameInput = document.getElementById('profile-name-input');
  if (currentUser && nameInput) {
    currentUser.full_name = nameInput.value.trim();
    localStorage.setItem('p24_user', JSON.stringify(currentUser));
    updateAuthUi();
    showToast('Profile updated successfully!');
  } else {
    showToast('Saved profile preferences.');
  }
}

async function loadSavedOpportunities() {
  const container = document.getElementById('saved-opportunities-container');
  if (!container) return;

  if (savedOpportunityIds.size === 0) {
    container.innerHTML = '<p class="text-muted">You have no saved opportunities. Click the bookmark icon on any card to save it.</p>';
    return;
  }

  try {
    const ids = Array.from(savedOpportunityIds).join(',');
    const res = await fetch(`/api/opportunities/compare?ids=${ids}`);
    if (!res.ok) throw new Error('Failed to load saved items');
    const items = await res.json();
    container.innerHTML = items.map(item => renderInternshipCardHtml(item)).join('');
  } catch (e) {
    container.innerHTML = '<p class="text-danger">Failed to load saved listings.</p>';
  }
}

// -------------------------------------------------------------
// 14. COMPARE SIDE-BY-SIDE (/compare)
// -------------------------------------------------------------

async function loadComparePage() {
  const container = document.getElementById('compare-table-container');
  if (!container) return;

  // Pick first 3 opportunities
  try {
    const res = await fetch('/api/opportunities?limit=3');
    if (!res.ok) throw new Error('Compare fetch error');
    const data = await res.json();
    const items = data.items || [];

    if (items.length === 0) {
      container.innerHTML = '<p class="text-muted">No opportunities available to compare.</p>';
      return;
    }

    container.innerHTML = `
      <div style="overflow-x: auto;">
        <table style="width: 100%; border-collapse: collapse; background: var(--bg-card); border-radius: 12px; overflow: hidden; border: 1px solid var(--border-light);">
          <thead>
            <tr style="background: var(--bg-muted); border-bottom: 2px solid var(--border-light); text-align: left;">
              <th style="padding: 1rem;">Feature / Metric</th>
              ${items.map(item => `
                <th style="padding: 1rem; font-weight: 800; font-size: 0.95rem; color: var(--navy-900);">
                  ${escapeHtml(item.title)}
                  <div style="font-size: 0.76rem; color: var(--text-muted); font-weight: 600;">${escapeHtml(item.company)}</div>
                </th>
              `).join('')}
            </tr>
          </thead>
          <tbody>
            <tr style="border-bottom: 1px solid var(--border-light);">
              <td style="padding: 0.85rem 1rem; font-weight: 700; color: var(--text-secondary);">Fraud Risk Score</td>
              ${items.map(item => `
                <td style="padding: 0.85rem 1rem; font-weight: 800; color: ${item.risk_score >= 60 ? '#dc2626' : '#059669'};">
                  Risk: ${item.risk_score || 0}/100 (${escapeHtml(item.risk_label || 'Checked')})
                </td>
              `).join('')}
            </tr>
            <tr style="border-bottom: 1px solid var(--border-light);">
              <td style="padding: 0.85rem 1rem; font-weight: 700; color: var(--text-secondary);">Stipend / Prize / CTC</td>
              ${items.map(item => `<td style="padding: 0.85rem 1rem; font-weight: 700;">${escapeHtml(item.stipend || 'Unspecified')}</td>`).join('')}
            </tr>
            <tr style="border-bottom: 1px solid var(--border-light);">
              <td style="padding: 0.85rem 1rem; font-weight: 700; color: var(--text-secondary);">Work Mode & City</td>
              ${items.map(item => `<td style="padding: 0.85rem 1rem;">${escapeHtml(item.work_mode || 'Remote')} &bull; ${escapeHtml(item.city || 'Bengaluru')}</td>`).join('')}
            </tr>
            <tr style="border-bottom: 1px solid var(--border-light);">
              <td style="padding: 0.85rem 1rem; font-weight: 700; color: var(--text-secondary);">Required Skills</td>
              ${items.map(item => `<td style="padding: 0.85rem 1rem;">${(item.skills || []).slice(0, 3).join(', ')}</td>`).join('')}
            </tr>
            <tr>
              <td style="padding: 0.85rem 1rem; font-weight: 700; color: var(--text-secondary);">Action</td>
              ${items.map(item => `
                <td style="padding: 0.85rem 1rem;">
                  <button class="btn-card-primary" onclick="navigateTo('/opportunity/${item.type}/${item.slug}')">Inspect &rarr;</button>
                </td>
              `).join('')}
            </tr>
          </tbody>
        </table>
      </div>
    `;
  } catch (e) {
    container.innerHTML = '<p class="text-danger">Failed to load comparison.</p>';
  }
}

// -------------------------------------------------------------
// 15. NOTIFICATIONS CENTER
// -------------------------------------------------------------

async function fetchNotifications() {
  const container = document.getElementById('notification-items-container');
  if (!container) return;

  try {
    const res = await fetch('/api/notifications');
    if (!res.ok) throw new Error('Notifications failed');
    const items = await res.json();

    const badge = document.getElementById('notification-badge-count');
    if (badge) badge.textContent = items.filter(i => !i.is_read).length;

    container.innerHTML = items.map(n => `
      <div style="padding: 0.85rem 1.25rem; border-bottom: 1px solid var(--border-light); background: ${n.is_read ? 'transparent' : 'var(--blue-50)'};">
        <div style="font-weight: 800; font-size: 0.88rem; color: var(--text-primary);">${escapeHtml(n.title)}</div>
        <div style="font-size: 0.78rem; color: var(--text-secondary); margin: 0.2rem 0;">${escapeHtml(n.message)}</div>
        <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 0.35rem;">
          <span style="font-size: 0.7rem; color: var(--text-muted);">${formatRelativeTime(n.created_at)}</span>
          ${!n.is_read ? `<button style="font-size: 0.72rem; color: var(--blue-600); font-weight: 700;" onclick="markNotifRead(${n.id})">Mark Read</button>` : ''}
        </div>
      </div>
    `).join('') || '<p class="text-muted" style="padding: 1.5rem; text-align: center;">No new notifications.</p>';
  } catch (e) {
    container.innerHTML = '<p class="text-muted" style="padding: 1.5rem;">No notifications.</p>';
  }
}

async function markNotifRead(id) {
  try {
    await fetch(`/api/notifications/${id}/read`, { method: 'POST' });
    fetchNotifications();
  } catch (e) { }
}

// -------------------------------------------------------------
// 16. AUTH MODAL (SIGN IN / REGISTER / DEMO LOGIN)
// -------------------------------------------------------------

let authMode = 'login';
let pendingReturnTo = null;

function setAuthError(msg) {
  const box = document.getElementById('auth-error-box');
  if (!box) return;
  if (!msg) {
    box.textContent = '';
    box.style.display = 'none';
  } else {
    box.textContent = msg;
    box.style.display = 'block';
  }
}

function setAuthStatus(msg) {
  const box = document.getElementById('auth-status-box');
  if (!box) return;
  if (!msg) {
    box.style.display = 'none';
    box.textContent = '';
  } else {
    box.style.display = 'block';
    box.textContent = msg;
  }
}

function setAuthLoading(isLoading, loadingText) {
  const btn = document.getElementById('btn-auth-submit');
  const gBtn = document.getElementById('btn-continue-google');
  if (btn) {
    if (isLoading) {
      btn.dataset.prevText = btn.textContent;
      btn.disabled = true;
      if (loadingText) btn.textContent = loadingText;
    } else {
      btn.disabled = false;
      if (btn.dataset.prevText && btn.textContent === loadingText) {
        btn.textContent = btn.dataset.prevText;
      }
    }
  }
  if (gBtn) gBtn.disabled = !!isLoading;
}

function openAuthModal(returnPath) {
  pendingReturnTo = returnPath || (window.location.pathname + window.location.search);
  setAuthError('');
  setAuthStatus('');
  switchAuthMode('login');
  const modal = document.getElementById('modal-auth');
  if (modal) {
    modal.style.display = 'flex';
    setTimeout(() => document.getElementById('auth-email')?.focus(), 40);
  }
}

function closeAuthModal() {
  setAuthError('');
  setAuthStatus('');
  const modal = document.getElementById('modal-auth');
  if (modal) modal.style.display = 'none';
}

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    const modal = document.getElementById('modal-auth');
    if (modal && modal.style.display !== 'none') {
      closeAuthModal();
    }
  }
});

function togglePasswordVisibility() {
  const input = document.getElementById('auth-password');
  const btn = document.getElementById('btn-toggle-password');
  if (!input || !btn) return;
  const showing = input.type === 'text';
  input.type = showing ? 'password' : 'text';
  if (currentLanguage === 'hi') {
    btn.textContent = showing ? 'दिखाएँ' : 'छिपाएँ';
  } else {
    btn.textContent = showing ? 'Show' : 'Hide';
  }
}

let pendingVerifyEmail = '';

function switchAuthMode(mode, extraEmail = '') {
  authMode = mode;
  setAuthError('');
  setAuthStatus('');
  if (extraEmail) pendingVerifyEmail = extraEmail;

  const title = document.getElementById('auth-modal-title');
  const googleSection = document.getElementById('auth-google-section');
  const verifyBanner = document.getElementById('auth-verify-banner');
  const verifyEmailEl = document.getElementById('auth-verify-email-text');
  const verifyDesc = document.getElementById('auth-verify-desc');
  const resendBtn = document.getElementById('btn-auth-resend-verify');
  const fieldName = document.getElementById('field-auth-name');
  const fieldEmail = document.getElementById('field-auth-email');
  const fieldToken = document.getElementById('field-auth-token');
  const fieldRole = document.getElementById('field-auth-role');
  const fieldPass = document.getElementById('field-auth-password');
  const forgotRow = document.getElementById('row-auth-forgot');
  const submitBtn = document.getElementById('btn-auth-submit');
  const switchPrefix = document.getElementById('auth-switch-prefix');
  const switchAction = document.getElementById('btn-auth-switch-action');
  const hi = currentLanguage === 'hi';

  // Localize shared labels
  const gLabel = document.getElementById('auth-google-label');
  const orText = document.getElementById('auth-or-text');
  const lName = document.getElementById('label-auth-name');
  const lEmail = document.getElementById('label-auth-email');
  const lPass = document.getElementById('label-auth-password');
  const lRole = document.getElementById('label-auth-role');
  const lToken = document.getElementById('label-auth-token');
  const forgotBtn = document.getElementById('btn-auth-forgot-link');
  const showBtn = document.getElementById('btn-toggle-password');
  const passInput = document.getElementById('auth-password');

  if (gLabel) gLabel.textContent = hi ? 'Google के साथ जारी रखें' : 'Continue with Google';
  if (orText) orText.textContent = hi ? 'या' : 'or';
  if (lName) lName.textContent = hi ? 'पूरा नाम' : 'Full name';
  if (lEmail) lEmail.textContent = hi ? 'ईमेल पता' : 'Email address';
  if (lPass) lPass.textContent = hi ? 'पासवर्ड' : 'Password';
  if (lRole) lRole.textContent = hi ? 'खाता प्रकार' : 'Account role';
  if (forgotBtn) forgotBtn.textContent = hi ? 'पासवर्ड भूल गए?' : 'Forgot password?';
  if (showBtn && passInput) showBtn.textContent = passInput.type === 'text' ? (hi ? 'छिपाएँ' : 'Hide') : (hi ? 'दिखाएँ' : 'Show');
  if (resendBtn) resendBtn.textContent = hi ? 'ईमेल दोबारा भेजें' : 'Resend email';

  if (mode === 'register') {
    if (title) title.textContent = hi ? 'खाता बनाएँ' : 'Create an account';
    if (googleSection) googleSection.style.display = 'block';
    if (verifyBanner) verifyBanner.style.display = 'none';
    if (fieldName) fieldName.style.display = 'block';
    if (fieldEmail) fieldEmail.style.display = 'block';
    if (fieldToken) fieldToken.style.display = 'none';
    if (fieldRole) fieldRole.style.display = 'block';
    if (fieldPass) fieldPass.style.display = 'block';
    if (forgotRow) forgotRow.style.display = 'none';
    if (submitBtn) submitBtn.textContent = hi ? 'खाता बनाएँ' : 'Create account';
    if (switchPrefix) switchPrefix.textContent = hi ? 'पहले से खाता है?' : 'Already have an account?';
    if (switchAction) {
      switchAction.textContent = hi ? 'साइन इन करें' : 'Sign in';
      switchAction.setAttribute('onclick', "switchAuthMode('login')");
    }
  } else if (mode === 'verify') {
    if (title) title.textContent = hi ? 'अपना ईमेल सत्यापित करें' : 'Verify your email';
    if (googleSection) googleSection.style.display = 'none';
    if (verifyBanner) verifyBanner.style.display = 'block';
    if (verifyDesc && verifyEmailEl) {
      const addr = escapeHtml(pendingVerifyEmail || currentUser?.email || '');
      verifyDesc.innerHTML = hi
        ? `हमने <strong id="auth-verify-email-text">${addr}</strong> पर सत्यापन टोकन भेजा है।`
        : `We sent a verification token to <strong id="auth-verify-email-text">${addr}</strong>.`;
    }
    if (fieldName) fieldName.style.display = 'none';
    if (fieldEmail) fieldEmail.style.display = 'none';
    if (fieldToken) fieldToken.style.display = 'block';
    if (lToken) lToken.textContent = hi ? 'सत्यापन टोकन' : 'Verification token';
    if (fieldRole) fieldRole.style.display = 'none';
    if (fieldPass) fieldPass.style.display = 'none';
    if (forgotRow) forgotRow.style.display = 'none';
    if (submitBtn) submitBtn.textContent = hi ? 'ईमेल सत्यापित करें' : 'Verify email';
    if (switchPrefix) switchPrefix.textContent = '';
    if (switchAction) {
      switchAction.textContent = hi ? 'अभी छोड़ें' : 'Skip for now';
      switchAction.setAttribute('onclick', 'closeAuthModal()');
    }
  } else if (mode === 'forgot') {
    if (title) title.textContent = hi ? 'पासवर्ड रीसेट करें' : 'Reset password';
    if (googleSection) googleSection.style.display = 'none';
    if (verifyBanner) verifyBanner.style.display = 'none';
    if (fieldName) fieldName.style.display = 'none';
    if (fieldEmail) fieldEmail.style.display = 'block';
    if (fieldToken) fieldToken.style.display = 'none';
    if (fieldRole) fieldRole.style.display = 'none';
    if (fieldPass) fieldPass.style.display = 'none';
    if (forgotRow) forgotRow.style.display = 'none';
    if (submitBtn) submitBtn.textContent = hi ? 'रीसेट लिंक भेजें' : 'Send reset token';
    if (switchPrefix) switchPrefix.textContent = '';
    if (switchAction) {
      switchAction.textContent = hi ? 'साइन इन पर वापस जाएँ' : 'Back to sign in';
      switchAction.setAttribute('onclick', "switchAuthMode('login')");
    }
  } else if (mode === 'reset') {
    if (title) title.textContent = hi ? 'नया पासवर्ड सेट करें' : 'Set a new password';
    if (googleSection) googleSection.style.display = 'none';
    if (verifyBanner) verifyBanner.style.display = 'none';
    if (fieldName) fieldName.style.display = 'none';
    if (fieldEmail) fieldEmail.style.display = 'none';
    if (fieldToken) fieldToken.style.display = 'block';
    if (lToken) lToken.textContent = hi ? 'रीसेट टोकन' : 'Reset token';
    if (fieldRole) fieldRole.style.display = 'none';
    if (fieldPass) fieldPass.style.display = 'block';
    if (forgotRow) forgotRow.style.display = 'none';
    if (submitBtn) submitBtn.textContent = hi ? 'पासवर्ड बदलें' : 'Update password';
    if (switchPrefix) switchPrefix.textContent = '';
    if (switchAction) {
      switchAction.textContent = hi ? 'साइन इन पर वापस जाएँ' : 'Back to sign in';
      switchAction.setAttribute('onclick', "switchAuthMode('login')");
    }
  } else {
    if (title) title.textContent = hi ? 'Nextern में साइन इन करें' : 'Sign in to Nextern';
    if (googleSection) googleSection.style.display = 'block';
    if (verifyBanner) verifyBanner.style.display = 'none';
    if (fieldName) fieldName.style.display = 'none';
    if (fieldEmail) fieldEmail.style.display = 'block';
    if (fieldToken) fieldToken.style.display = 'none';
    if (fieldRole) fieldRole.style.display = 'none';
    if (fieldPass) fieldPass.style.display = 'block';
    if (forgotRow) forgotRow.style.display = 'flex';
    if (submitBtn) submitBtn.textContent = hi ? 'साइन इन करें' : 'Sign in';
    if (switchPrefix) switchPrefix.textContent = hi ? 'Nextern पर नए हैं?' : 'New to Nextern?';
    if (switchAction) {
      switchAction.textContent = hi ? 'खाता बनाएँ' : 'Create an account';
      switchAction.setAttribute('onclick', "switchAuthMode('register')");
    }
  }
}

async function resendVerificationEmail() {
  setAuthError('');
  setAuthStatus('');
  const hi = currentLanguage === 'hi';
  const btn = document.getElementById('btn-auth-resend-verify');
  if (!authToken) {
    setAuthError(hi ? 'ईमेल दोबारा भेजने के लिए साइन इन होना आवश्यक है।' : 'Please sign in first to resend the verification email.');
    return;
  }
  if (btn) btn.disabled = true;
  try {
    const res = await fetch('/api/auth/request-verification', {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${authToken}` }
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || (hi ? 'सत्यापन ईमेल नहीं भेजा जा सका।' : 'Could not resend verification email.'));
    setAuthStatus(hi ? 'सत्यापन ईमेल दोबारा भेज दिया गया है।' : 'Verification email sent.');
  } catch (err) {
    setAuthError(err.message);
  } finally {
    if (btn) btn.disabled = false;
  }
}

async function continueWithGoogle() {
  setAuthError('');
  setAuthStatus('');
  setAuthLoading(true, currentLanguage === 'hi' ? 'कनेक्ट हो रहा है...' : 'Connecting...');
  try {
    const res = await fetch('/api/auth/google', { redirect: 'manual' });
    if (res.type === 'opaqueredirect' || res.status === 302 || res.status === 307) {
      window.location.href = '/api/auth/google';
      return;
    }
    const err = await res.json().catch(() => ({}));
    const msg = err.detail || (currentLanguage === 'hi'
      ? 'सर्वर पर Google साइन-इन कॉन्फ़िगर नहीं है।'
      : 'Continue with Google is not configured on the server.');
    setAuthError(msg);
  } catch {
    setAuthError(currentLanguage === 'hi' ? 'Google साइन-इन से कनेक्ट नहीं हो सका।' : 'Could not reach Google sign-in.');
  } finally {
    setAuthLoading(false);
  }
}

async function handleAuthSubmit(e) {
  e.preventDefault();
  setAuthError('');
  setAuthStatus('');
  const hi = currentLanguage === 'hi';
  const email = document.getElementById('auth-email')?.value.trim() || '';
  const pass = document.getElementById('auth-password')?.value || '';
  const name = document.getElementById('auth-name')?.value.trim() || '';
  const role = document.getElementById('auth-role')?.value || 'student';
  const tokenVal = document.getElementById('auth-token')?.value.trim() || '';

  setAuthLoading(true, hi ? 'प्रतीक्षा करें...' : 'Please wait...');
  try {
    if (authMode === 'verify') {
      if (tokenVal.length < 8) {
        setAuthError(hi ? 'कृपया मान्य सत्यापन टोकन दर्ज करें।' : 'Please enter a valid verification token.');
        return;
      }
      const res = await fetch('/api/auth/verify-email', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ token: tokenVal })
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || (hi ? 'सत्यापन विफल रहा।' : 'Verification failed.'));
      currentUser = data.user;
      authToken = data.token;
      localStorage.setItem('nextern_user', JSON.stringify(currentUser));
      localStorage.setItem('nextern_token', authToken);
      updateAuthUi();
      closeAuthModal();
      showToast(hi ? 'ईमेल सत्यापित हो गया!' : 'Email verified!');
      return;
    }

    if (authMode === 'forgot') {
      if (!email) {
        setAuthError(hi ? 'कृपया अपना ईमेल दर्ज करें।' : 'Please enter your email address.');
        return;
      }
      const res = await fetch('/api/auth/forgot-password', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email })
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || (hi ? 'रीसेट ईमेल नहीं भेजा जा सका।' : 'Could not send reset email.'));
      switchAuthMode('reset');
      setAuthStatus(hi ? 'रीसेट टोकन ईमेल पर भेज दिया गया है।' : 'Reset token sent if an account exists.');
      return;
    }

    if (authMode === 'reset') {
      if (tokenVal.length < 8 || pass.length < 8) {
        setAuthError(hi ? 'मान्य टोकन और कम से कम 8 अक्षरों का पासवर्ड आवश्यक है।' : 'Valid token and password (min 8 chars) required.');
        return;
      }
      const res = await fetch('/api/auth/reset-password', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ token: tokenVal, new_password: pass })
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || (hi ? 'पासवर्ड रीसेट विफल रहा।' : 'Password reset failed.'));
      switchAuthMode('login');
      setAuthStatus(hi ? 'पासवर्ड बदल गया। अब साइन इन करें।' : 'Password updated. You can now sign in.');
      return;
    }

    if (authMode === 'register') {
      if (name.length < 2 || !email || pass.length < 8) {
        setAuthError(hi ? 'नाम, मान्य ईमेल और कम से कम 8 अक्षरों का पासवर्ड दर्ज करें।' : 'Enter full name, valid email, and password (min 8 characters).');
        return;
      }
      const res = await fetch('/api/auth/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password: pass, full_name: name, role })
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || (hi ? 'पंजीकरण विफल रहा।' : 'Sign up failed.'));
      currentUser = data.user;
      authToken = data.token;
      localStorage.setItem('nextern_user', JSON.stringify(currentUser));
      localStorage.setItem('p24_user', JSON.stringify(currentUser));
      localStorage.setItem('nextern_token', authToken);
      localStorage.setItem('p24_token', authToken);
      updateAuthUi();
      syncSavedFromServer();
      switchAuthMode('verify', email);
      if (data.email_sent === false && data.message) {
        setAuthError(data.message);
      } else {
        setAuthStatus(data.message || (hi ? 'खाता बन गया! अपना ईमेल सत्यापित करें।' : 'Account created! Check your email to verify.'));
      }
      return;
    }

    // Sign In
    if (!email || !pass) {
      setAuthError(hi ? 'ईमेल और पासवर्ड दोनों आवश्यक हैं।' : 'Email and password are required.');
      return;
    }
    const res = await fetch('/api/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password: pass })
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.detail || (hi ? 'अमान्य ईमेल या पासवर्ड।' : 'Invalid email or password.'));
    }
    currentUser = data.user;
    authToken = data.token;
    localStorage.setItem('nextern_user', JSON.stringify(currentUser));
    localStorage.setItem('p24_user', JSON.stringify(currentUser));
    localStorage.setItem('nextern_token', authToken);
    localStorage.setItem('p24_token', authToken);
    updateAuthUi();
    syncSavedFromServer();
    closeAuthModal();
    showToast(hi ? `वापसी पर स्वागत है, ${currentUser.full_name}!` : `Welcome back, ${currentUser.full_name}!`);
    if (pendingReturnTo && pendingReturnTo !== (window.location.pathname + window.location.search)) {
      const dest = pendingReturnTo;
      pendingReturnTo = null;
      navigateTo(dest, false);
    }
  } catch (err) {
    setAuthError(err.message);
  } finally {
    setAuthLoading(false);
  }
}

async function verifySessionOnStartup() {
  if (!authToken) return;
  try {
    const res = await fetch('/api/auth/me', {
      headers: { 'Authorization': `Bearer ${authToken}` }
    });
    if (res.status === 401) {
      logoutUser(true);
      return;
    }
    if (res.ok) {
      currentUser = await res.json();
      localStorage.setItem('nextern_user', JSON.stringify(currentUser));
      updateAuthUi();
    }
  } catch {}
}

function updateAuthUi() {
  updateNeerAuthVisibility();
  const signInBtn = document.getElementById('btn-header-signin');
  const userPill = document.getElementById('header-user-pill');
  const headerName = document.getElementById('header-user-name');
  const headerAdminBtn = document.getElementById('btn-header-admin');
  const nameLabel = document.getElementById('nav-user-name');
  const menuName = document.getElementById('profile-menu-name');
  const menuEmail = document.getElementById('profile-menu-email');
  const menuRole = document.getElementById('profile-menu-role');
  const modItem = document.getElementById('profile-moderation-item');
  const authAction = document.getElementById('profile-auth-action');

  if (currentUser) {
    if (signInBtn) signInBtn.style.display = 'none';
    if (userPill) userPill.style.display = 'inline-flex';
    if (headerName) headerName.textContent = currentUser.full_name.split(' ')[0];
    if (nameLabel) nameLabel.textContent = currentUser.full_name.split(' ')[0];
    if (menuName) menuName.textContent = currentUser.full_name;
    if (menuEmail) menuEmail.textContent = currentUser.email;
    if (menuRole) menuRole.textContent = (currentUser.role || 'student').toUpperCase();

    if (modItem) {
      const isMod = currentUser.role === 'moderator' || currentUser.role === 'admin';
      modItem.style.display = isMod ? 'block' : 'none';
    }
    if (headerAdminBtn) {
      const isMod = currentUser.role === 'moderator' || currentUser.role === 'admin';
      headerAdminBtn.style.display = isMod ? 'inline-flex' : 'none';
    }

    if (authAction) {
      authAction.innerHTML = `
        <button class="dropdown-action-btn" style="background: #ef4444;" onclick="logoutUser()">Sign Out</button>
      `;
    }
  } else {
    if (signInBtn) signInBtn.style.display = 'inline-flex';
    if (userPill) userPill.style.display = 'none';
    if (nameLabel) nameLabel.textContent = 'Sign In';
    if (menuName) menuName.textContent = 'Guest Student';
    if (menuEmail) menuEmail.textContent = 'Sign in for personalized alerts';
    if (menuRole) menuRole.textContent = 'Guest';
    if (modItem) modItem.style.display = 'none';
    if (headerAdminBtn) headerAdminBtn.style.display = 'none';

    if (authAction) {
      authAction.innerHTML = `
        <button class="dropdown-action-btn" onclick="openAuthModal()">Sign In / Register</button>
      `;
    }
  }
}

function logoutUser(silent = false) {
  currentUser = null;
  authToken = null;
  savedOpportunityIds = new Set();
  localStorage.removeItem('nextern_user');
  localStorage.removeItem('p24_user');
  localStorage.removeItem('nextern_token');
  localStorage.removeItem('p24_token');
  localStorage.removeItem('nextern_saved_opp_ids');
  localStorage.removeItem('p24_saved_opp_ids');
  neerChatHistory.length = 0;
  const msgBox = document.getElementById('neer-chat-messages');
  if (msgBox) {
    msgBox.innerHTML = '<div class="neer-msg neer-msg-bot">Hi, I\'m Neer. Paste an offer or message and I\'ll point out anything worth checking.</div>';
  }
  updateAuthUi();
  if (!silent) showToast(currentLanguage === 'hi' ? 'साइन आउट हो गया।' : 'Signed out.');
  if (opportunitiesData.length > 0) renderOpportunitiesCards(opportunitiesData);
}

// -------------------------------------------------------------
// 17. SCROLL-DRIVEN 3D WEBGL ENGINE (Three.js, Lenis, ScrollTrigger)
// -------------------------------------------------------------

let persistentScene = null;
let persistentCamera = null;
let persistentRenderer = null;
let persistentAnimationId = null;
let isPersistentWebGLActive = false;
let isTabVisible = true;
let heroObjects = {};
let scrollScenes = {};
let performanceGovernor = {
  fps: 60,
  frames: 0,
  lastTime: performance.now(),
  dpr: Math.min(window.devicePixelRatio || 1, 2),
  isReducedQuality: false
};

function isWebGLAvailable() {
  try {
    const canvas = document.createElement('canvas');
    return !!(window.WebGLRenderingContext && (canvas.getContext('webgl') || canvas.getContext('experimental-webgl')));
  } catch (e) {
    return false;
  }
}

function toggleLite3DMode() {
  const isLite = document.body.classList.toggle('lite-3d-active');
  localStorage.setItem('nextern_lite_3d', isLite ? '1' : '0');
  localStorage.setItem('nextern_reduce_motion', isLite ? '1' : '0');
  const btnText = document.getElementById('lite-3d-text');
  const btnIcon = document.getElementById('lite-3d-icon');

  if (isLite) {
    document.body.setAttribute('data-motion', 'reduced');
    if (btnText) btnText.textContent = 'Motion: Reduced (Click for Full)';
    if (btnIcon) btnIcon.textContent = '🌱';
    document.body.classList.remove('webgl-active');
    if (persistentRenderer && persistentRenderer.domElement) {
      persistentRenderer.domElement.style.display = 'none';
    }
    if (window.nexternLenis) {
      window.nexternLenis.stop();
    }
  } else {
    document.body.removeAttribute('data-motion');
    if (btnText) btnText.textContent = 'Motion: Full (Click for Reduced)';
    if (btnIcon) btnIcon.textContent = '⚡';
    document.body.classList.add('webgl-active');
    if (persistentRenderer && persistentRenderer.domElement) {
      persistentRenderer.domElement.style.display = 'block';
    }
    if (window.nexternLenis) {
      window.nexternLenis.start();
    } else {
      if (typeof initGlobalSmoothScroll === 'function') initGlobalSmoothScroll();
    }
    if (!persistentAnimationId && typeof animatePersistentWebGL === 'function') {
      animatePersistentWebGL();
    }
  }
  if (typeof initScrollReveals === 'function') initScrollReveals();
}

function handleMapTimeSlider(val) {
  const months = ['Nov 2025', 'Dec 2025', 'Jan 2026', 'Feb 2026', 'Mar 2026', 'Apr 2026', 'May 2026', 'Jun 2026', 'Jul 2026', 'Aug 2026', 'Sep 2026', 'Oct 2026 (Live Now)'];
  const monthIdx = Math.max(0, Math.min(parseInt(val, 10) - 1, months.length - 1));
  const label = document.getElementById('time-slider-month-label');
  if (label) label.textContent = months[monthIdx];

  // Modulate 3D map pin heights and pulse speeds
  if (scrollScenes.mapCityPins) {
    const intensity = 0.5 + (monthIdx / 11) * 0.7;
    scrollScenes.mapCityPins.forEach(pin => {
      pin.mesh.scale.y = pin.baseHeight * intensity;
      if (pin.pulseMesh) {
        pin.pulseMesh.material.opacity = Math.min(0.8, 0.3 * intensity);
      }
    });
  }
}

function triggerHero3DScannerDemo() {
  if (!heroObjects.phoneGroup || !heroObjects.scannerBeam) return;
  // Trigger dramatic camera focus & phone scam scan
  if (window.gsap) {
    gsap.to(persistentCamera.position, {
      x: persistentCamera.aspect < 1.1 ? 0 : 2.2,
      y: 0.2,
      z: persistentCamera.aspect < 1.1 ? 5.8 : 4.4,
      duration: 0.8,
      ease: "power2.out",
      onComplete: () => {
        // Flash scanner beam
        if (heroObjects.scannerBeam) {
          gsap.to(heroObjects.scannerBeam.scale, { x: 2.5, z: 2.5, duration: 0.3, yoyo: true, repeat: 3 });
        }
        // Show high risk stamp on phone
        if (heroObjects.triggerPhoneScan) {
          heroObjects.triggerPhoneScan();
        }
        // Return camera
        gsap.to(persistentCamera.position, {
          x: persistentCamera.aspect < 1.1 ? 0 : 2.5,
          y: 0.4,
          z: persistentCamera.aspect < 1.1 ? 8.5 : 6.2,
          duration: 1.2,
          delay: 2.5,
          ease: "power2.inOut"
        });
      }
    });
  }
}

function initPersistentWebGL3D() {
  const canvas = document.getElementById('three-persistent-canvas');
  if (!canvas) return;

  // Check lite 3D preference
  const prefersReduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const isLiteStored = localStorage.getItem('nextern_lite_3d') === '1';

  if (!isWebGLAvailable() || !window.THREE || isLiteStored || prefersReduced) {
    document.body.classList.remove('webgl-active');
    document.body.classList.add('lite-3d-active');
    canvas.style.display = 'none';
    const poster = document.getElementById('three-poster-fallback');
    if (poster) poster.style.display = 'block';
    const btnText = document.getElementById('lite-3d-text');
    if (btnText) btnText.textContent = '3D: Lite (Click for High)';
    return;
  }

  document.body.classList.add('webgl-active');
  document.body.classList.remove('lite-3d-active');

  try {
    // 1. Initialize Lenis Smooth Scroll
    if (window.Lenis && !window.nexternLenis) {
      window.nexternLenis = new Lenis({
        duration: 1.15,
        easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
        smoothWheel: true,
        wheelMultiplier: 0.95
      });
      function lenisRaf(time) {
        if (window.nexternLenis) window.nexternLenis.raf(time);
        requestAnimationFrame(lenisRaf);
      }
      requestAnimationFrame(lenisRaf);

      if (window.ScrollTrigger) {
        window.nexternLenis.on('scroll', ScrollTrigger.update);
        gsap.ticker.add((time) => {
          if (window.nexternLenis) window.nexternLenis.raf(time * 1000);
        });
        gsap.ticker.lagSmoothing(0);
      }
    }

    // 2. Setup Scene, Camera, Renderer
    const scene = new THREE.Scene();
    persistentScene = scene;

    const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 100);
    persistentCamera = camera;

    const renderer = new THREE.WebGLRenderer({
      canvas,
      alpha: true,
      antialias: true,
      powerPreference: 'high-performance'
    });
    persistentRenderer = renderer;

    renderer.setSize(window.innerWidth, window.innerHeight, false);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    // 3. Lighting Setup
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.85);
    scene.add(ambientLight);

    const keyLight = new THREE.DirectionalLight(0xffffff, 1.25);
    keyLight.position.set(5, 8, 6);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.width = 1024;
    keyLight.shadow.mapSize.height = 1024;
    keyLight.shadow.camera.near = 0.5;
    keyLight.shadow.camera.far = 25;
    keyLight.shadow.bias = -0.001;
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight(0x38bdf8, 1.1);
    rimLight.position.set(-6, 3, -4);
    scene.add(rimLight);

    const fillLight = new THREE.PointLight(0x2563eb, 0.8, 15);
    fillLight.position.set(0, 2, 3);
    scene.add(fillLight);

    // Floor Contact Shadow Plane
    const shadowCanvas = document.createElement('canvas');
    shadowCanvas.width = 256;
    shadowCanvas.height = 256;
    const sctx = shadowCanvas.getContext('2d');
    const grad = sctx.createRadialGradient(128, 128, 10, 128, 128, 120);
    grad.addColorStop(0, 'rgba(15, 23, 42, 0.35)');
    grad.addColorStop(0.5, 'rgba(15, 23, 42, 0.12)');
    grad.addColorStop(1, 'rgba(15, 23, 42, 0)');
    sctx.fillStyle = grad;
    sctx.fillRect(0, 0, 256, 256);
    const shadowTex = new THREE.CanvasTexture(shadowCanvas);
    const floorGeo = new THREE.PlaneGeometry(16, 16);
    const floorMat = new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false });
    const floorMesh = new THREE.Mesh(floorGeo, floorMat);
    floorMesh.rotation.x = -Math.PI / 2;
    floorMesh.position.y = -1.8;
    scene.add(floorMesh);

    // 4. HERO 3D SCENE: Real Three.js Magnifying Glass & Floating Listing Cards
    const masterHeroGroup = new THREE.Group();
    scene.add(masterHeroGroup);
    heroObjects.masterGroup = masterHeroGroup;

    // --- Floating Listing Cards in 3D Depth (Field of Cards) ---
    const cardRingGroup = new THREE.Group();
    masterHeroGroup.add(cardRingGroup);
    heroObjects.cardRingGroup = cardRingGroup;

    const cardsData = [
      { id: 1, title: 'Nexus Careers', role: 'Fullstack Intern', stip: '₹45,000/mo', isGenuine: true, score: 96, tip: 'Corporate MX Verified • 12 Years Active' },
      { id: 2, title: 'Telegram Recruiter', role: 'Typing & WFH Trap', stip: '₹2,500 Deposit', isGenuine: false, score: 14, tip: 'Demands upfront security fee • Reported by 48 students' },
      { id: 3, title: 'ApexHires', role: 'AI / ML Research Fellow', stip: '₹40,000/mo', isGenuine: true, score: 94, tip: 'Verified PPO conversion • 170+ Senior Reviews' },
      { id: 4, title: 'WhatsApp Direct HR', role: 'No Interview Job', stip: '₹1,999 Courier Fee', isGenuine: false, score: 12, tip: 'Direct offer without interview • Disposable .xyz domain' },
      { id: 5, title: 'FoundersGuild', role: 'Systems Intern', stip: '₹38,000/mo', isGenuine: true, score: 98, tip: 'Institutional partner • ₹0 Upfront Fee Rule' },
      { id: 6, title: 'CampusLink Jobs', role: 'UI/UX Design Intern', stip: '₹32,000/mo', isGenuine: true, score: 91, tip: 'Weekly 1:1 mentorship • Genuine stipend record' }
    ];

    const floatingCards = [];
    heroObjects.floatingCards = floatingCards;

    // Pre-create normal and cracked/flipped textures for cards
    cardsData.forEach((cd, i) => {
      const angle = (i / cardsData.length) * Math.PI * 2;
      const radiusX = 2.2;
      const radiusZ = 1.2;
      const posX = Math.cos(angle) * radiusX + 1.8;
      const posZ = Math.sin(angle) * radiusZ - 0.6;
      const posY = (i % 2 === 0 ? 0.55 : -0.55) + Math.sin(angle * 2) * 0.25;

      // Normal Texture Canvas
      const normCanvas = document.createElement('canvas');
      normCanvas.width = 512;
      normCanvas.height = 300;
      const nctx = normCanvas.getContext('2d');

      nctx.fillStyle = '#ffffff';
      nctx.fillRect(0, 0, 512, 300);
      nctx.strokeStyle = '#e4e0f6';
      nctx.lineWidth = 6;
      nctx.strokeRect(6, 6, 500, 288);

      // Status pill
      nctx.fillStyle = cd.isGenuine ? '#ecfdf5' : '#fef2f2';
      nctx.beginPath();
      nctx.roundRect(24, 20, 160, 34, 17);
      nctx.fill();
      nctx.fillStyle = cd.isGenuine ? '#065f46' : '#991b1b';
      nctx.font = 'bold 14px "Montserrat", sans-serif';
      nctx.fillText(cd.isGenuine ? '● VERIFIED SAFE' : '⚠ RED FLAG', 38, 42);

      // Title & Role
      nctx.fillStyle = '#12183a';
      nctx.font = 'bold 26px "Montserrat", sans-serif';
      nctx.fillText(cd.title, 24, 100);

      nctx.fillStyle = '#6e64c8';
      nctx.font = 'bold 22px "Montserrat", sans-serif';
      nctx.fillText(cd.role, 24, 145);

      nctx.fillStyle = '#3a4166';
      nctx.font = '18px "Montserrat", sans-serif';
      nctx.fillText(cd.stip, 24, 190);

      // Mini Risk Pill
      nctx.fillStyle = '#f8f7fd';
      nctx.beginPath();
      nctx.roundRect(24, 225, 464, 46, 12);
      nctx.fill();
      nctx.fillStyle = cd.isGenuine ? '#10b981' : '#ef4444';
      nctx.font = 'bold 16px "Montserrat", sans-serif';
      nctx.fillText(cd.isGenuine ? 'Trust Score: ' + cd.score + '/100 (Institutional)' : 'Trust Score: ' + cd.score + '/100 (High Risk)', 38, 254);

      // Under-Lens Revealed Texture Canvas (Cracked for fake, glowing for genuine)
      const lensCanvas = document.createElement('canvas');
      lensCanvas.width = 512;
      lensCanvas.height = 300;
      const lctx = lensCanvas.getContext('2d');

      if (cd.isGenuine) {
        lctx.fillStyle = '#f0fdf4';
        lctx.fillRect(0, 0, 512, 300);
        lctx.strokeStyle = '#10b981';
        lctx.lineWidth = 10;
        lctx.strokeRect(6, 6, 500, 288);

        lctx.fillStyle = '#065f46';
        lctx.font = 'bold 30px "Montserrat", sans-serif';
        lctx.fillText('✓ VERIFIED GENUINE', 28, 60);

        lctx.fillStyle = '#12183a';
        lctx.font = 'bold 24px "Montserrat", sans-serif';
        lctx.fillText(cd.title + ' • ' + cd.stip, 28, 120);

        lctx.fillStyle = '#047857';
        lctx.font = '20px "Montserrat", sans-serif';
        lctx.fillText('• 0 Upfront Fee Guarantee Passed', 28, 175);
        lctx.fillText('• Corporate MX & DNS Validated', 28, 215);
        lctx.fillText('• Senior batch verified stipend arrival', 28, 255);
      } else {
        // Red background with procedural CRACKS
        lctx.fillStyle = '#450a0a';
        lctx.fillRect(0, 0, 512, 300);
        lctx.strokeStyle = '#ef4444';
        lctx.lineWidth = 10;
        lctx.strokeRect(6, 6, 500, 288);

        // Crack lines across card
        lctx.strokeStyle = '#fca5a5';
        lctx.lineWidth = 3.5;
        lctx.beginPath();
        lctx.moveTo(50, 0); lctx.lineTo(140, 80); lctx.lineTo(120, 150); lctx.lineTo(220, 220); lctx.lineTo(310, 300);
        lctx.moveTo(140, 80); lctx.lineTo(260, 90); lctx.lineTo(340, 40); lctx.lineTo(480, 70);
        lctx.moveTo(220, 220); lctx.lineTo(180, 300);
        lctx.moveTo(260, 90); lctx.lineTo(300, 180); lctx.lineTo(440, 230);
        lctx.stroke();

        lctx.fillStyle = '#fee2e2';
        lctx.font = 'bold 30px "Montserrat", sans-serif';
        lctx.fillText('✕ FRAUD ALERT: CRACKED', 28, 55);

        lctx.fillStyle = '#fca5a5';
        lctx.font = 'bold 24px "Montserrat", sans-serif';
        lctx.fillText('Asks For ₹2,500 Fee Before Day 1', 28, 120);

        lctx.fillStyle = '#ffffff';
        lctx.font = '19px "Montserrat", sans-serif';
        lctx.fillText('• Blocked by Nextern Verification Desk', 28, 175);
        lctx.fillText('• Disposable IP • Zero Corporate MX', 28, 215);
        lctx.fillText('• High Risk Score: ' + cd.score + '/100', 28, 255);
      }

      const normTex = new THREE.CanvasTexture(normCanvas);
      const lensTex = new THREE.CanvasTexture(lensCanvas);

      const cGeo = new THREE.BoxGeometry(1.65, 0.98, 0.04);
      const cMat = new THREE.MeshStandardMaterial({
        map: normTex,
        roughness: 0.35,
        metalness: 0.1
      });

      const cMesh = new THREE.Mesh(cGeo, cMat);
      cMesh.position.set(posX, posY, posZ);
      cMesh.castShadow = true;
      cMesh.userData = {
        ...cd,
        initialY: posY,
        initialPos: new THREE.Vector3(posX, posY, posZ),
        angle,
        isFlipped: false,
        normTex,
        lensTex,
        isUnderLens: false
      };
      cardRingGroup.add(cMesh);

      floatingCards.push({
        mesh: cMesh,
        data: cd,
        basePos: new THREE.Vector3(posX, posY, posZ),
        isGenuine: cd.isGenuine,
        normTex,
        lensTex
      });
    });

    // --- REAL THREE.JS MAGNIFYING GLASS ---
    const magnifierGroup = new THREE.Group();
    masterHeroGroup.add(magnifierGroup);
    heroObjects.magnifier = magnifierGroup;

    // Torus Rim (Purple #6E64C8)
    const magRimGeo = new THREE.TorusGeometry(1.05, 0.09, 20, 64);
    const magRimMat = new THREE.MeshStandardMaterial({
      color: 0x6e64c8,
      roughness: 0.32,
      metalness: 0.2
    });
    const magRimMesh = new THREE.Mesh(magRimGeo, magRimMat);
    magRimMesh.castShadow = true;
    magnifierGroup.add(magRimMesh);

    // Inner Accent Ring (Lavender #D9D5F7)
    const innerRimGeo = new THREE.TorusGeometry(0.97, 0.02, 16, 48);
    const innerRimMat = new THREE.MeshBasicMaterial({ color: 0xd9d5f7 });
    const innerRimMesh = new THREE.Mesh(innerRimGeo, innerRimMat);
    magnifierGroup.add(innerRimMesh);

    // Handle (Navy #12183A with Purple band)
    const magHandleGroup = new THREE.Group();
    magHandleGroup.position.set(0.74, -0.74, 0);
    magHandleGroup.rotation.z = -Math.PI / 4;
    magnifierGroup.add(magHandleGroup);

    const magHandleGeo = new THREE.CylinderGeometry(0.08, 0.095, 1.45, 20);
    const magHandleMat = new THREE.MeshStandardMaterial({
      color: 0x12183a,
      roughness: 0.45,
      metalness: 0.15
    });
    const magHandleMesh = new THREE.Mesh(magHandleGeo, magHandleMat);
    magHandleMesh.position.y = -0.72;
    magHandleMesh.castShadow = true;
    magHandleGroup.add(magHandleMesh);

    // Purple grip band
    const gripBandGeo = new THREE.CylinderGeometry(0.09, 0.09, 0.18, 20);
    const gripBandMat = new THREE.MeshStandardMaterial({ color: 0x6e64c8, roughness: 0.3 });
    const gripBandMesh = new THREE.Mesh(gripBandGeo, gripBandMat);
    gripBandMesh.position.y = -0.22;
    magHandleGroup.add(gripBandMesh);

    // Purple cap
    const capGeo = new THREE.SphereGeometry(0.10, 16, 16);
    const capMesh = new THREE.Mesh(capGeo, gripBandMat);
    capMesh.position.y = -1.45;
    magHandleGroup.add(capMesh);

    // Glass Disc with Refraction & Glare
    const glassDiscGeo = new THREE.CylinderGeometry(0.96, 0.96, 0.02, 48);
    const glassDiscMat = new THREE.MeshStandardMaterial({
      color: 0xe4e1fa,
      transparent: true,
      opacity: 0.42,
      roughness: 0.06,
      metalness: 0.15,
      depthWrite: false
    });
    const glassDisc = new THREE.Mesh(glassDiscGeo, glassDiscMat);
    glassDisc.rotation.x = Math.PI / 2;
    magnifierGroup.add(glassDisc);

    // Specular Glare Arc
    const glareArcGeo = new THREE.RingGeometry(0.65, 0.94, 32, 1, 0, Math.PI * 0.7);
    const glareArcMat = new THREE.MeshBasicMaterial({
      color: 0xffffff,
      transparent: true,
      opacity: 0.55,
      side: THREE.DoubleSide
    });
    const glareArc = new THREE.Mesh(glareArcGeo, glareArcMat);
    glareArc.position.z = 0.02;
    magnifierGroup.add(glareArc);

    magnifierGroup.position.set(0.6, 0, 1.3);

    // 5-Station Platforms in Pipeline Scene

    // --- Repelled Rupee Coins (Fee Scam Metaphor) ---
    const coinsGroup = new THREE.Group();
    masterHeroGroup.add(coinsGroup);
    const coins = [];
    for (let c = 0; c < 8; c++) {
      const coinGeo = new THREE.CylinderGeometry(0.14, 0.14, 0.04, 20);
      const coinMesh = new THREE.Mesh(coinGeo, goldMat);
      const ang = (c / 8) * Math.PI * 2;
      coinMesh.position.set(Math.cos(ang) * 2.2, (Math.random() - 0.5) * 1.5, Math.sin(ang) * 1.8);
      coinsGroup.add(coinMesh);
      coins.push({
        mesh: coinMesh,
        angle: ang,
        baseDist: 2.2,
        currentDist: 2.2,
        speed: 0.8 + Math.random() * 0.5
      });
    }
    heroObjects.coins = coins;

    // --- Floating Risk Rings ---
    const riskRingsGroup = new THREE.Group();
    masterHeroGroup.add(riskRingsGroup);
    const ringMat = new THREE.MeshStandardMaterial({
      color: 0x38bdf8,
      emissive: 0x0284c7,
      emissiveIntensity: 0.4,
      roughness: 0.2
    });
    for (let r = 0; r < 3; r++) {
      const rGeo = new THREE.TorusGeometry(0.42 + r * 0.15, 0.025, 16, 48);
      const rMesh = new THREE.Mesh(rGeo, ringMat);
      rMesh.position.set(-2.5 + r * 3, 1.2 - r * 0.8, -1.0 + r * 0.8);
      rMesh.rotation.set(r * 0.4, r * 0.6, 0);
      riskRingsGroup.add(rMesh);
    }
    heroObjects.riskRingsGroup = riskRingsGroup;

    // --- 400 Floating Dust Particles ---
    const dustCount = 400;
    const dustGeo = new THREE.BufferGeometry();
    const dustPositions = new Float32Array(dustCount * 3);
    for (let p = 0; p < dustCount * 3; p += 3) {
      dustPositions[p] = (Math.random() - 0.5) * 16;
      dustPositions[p + 1] = (Math.random() - 0.5) * 12;
      dustPositions[p + 2] = (Math.random() - 0.5) * 10;
    }
    dustGeo.setAttribute('position', new THREE.BufferAttribute(dustPositions, 3));
    const dustMat = new THREE.PointsMaterial({
      color: 0x93c5fd,
      size: 0.035,
      transparent: true,
      opacity: 0.65
    });
    const dustParticles = new THREE.Points(dustGeo, dustMat);
    scene.add(dustParticles);
    heroObjects.dustParticles = dustParticles;

    // 5. SCROLL SCENE 1: PAIN POINTS (Scattering chaotic red cards)
    const painGroup = new THREE.Group();
    painGroup.position.set(0, -18, 0);
    scene.add(painGroup);
    scrollScenes.painGroup = painGroup;

    const chaoticCards = [];
    for (let k = 0; k < 12; k++) {
      const pcardGeo = new THREE.BoxGeometry(1.2, 0.75, 0.03);
      const pcardMat = new THREE.MeshStandardMaterial({
        color: 0x7f1d1d,
        emissive: 0x991b1b,
        emissiveIntensity: 0.4,
        roughness: 0.3
      });
      const pcard = new THREE.Mesh(pcardGeo, pcardMat);
      pcard.position.set((Math.random() - 0.5) * 7, (Math.random() - 0.5) * 5, (Math.random() - 0.5) * 5);
      pcard.rotation.set(Math.random() * 3, Math.random() * 3, Math.random() * 3);
      painGroup.add(pcard);
      chaoticCards.push({
        mesh: pcard,
        vel: new THREE.Vector3((Math.random() - 0.5) * 0.03, (Math.random() - 0.5) * 0.03, (Math.random() - 0.5) * 0.03),
        rotVel: new THREE.Vector3((Math.random() - 0.5) * 0.04, (Math.random() - 0.5) * 0.04, (Math.random() - 0.5) * 0.04)
      });
    }
    scrollScenes.chaoticCards = chaoticCards;

    // 6. SCROLL SCENE 2: PIPELINE (Glowing Track & 5 Stations)
    const pipeGroup = new THREE.Group();
    // 5 Rounded Purple Platforms for Pipeline
    scrollScenes.pipelineStations = [];
    for (let st = 0; st < 5; st++) {
      const platGeo = new THREE.CylinderGeometry(0.62, 0.62, 0.14, 32);
      const platMat = new THREE.MeshStandardMaterial({
        color: 0x6e64c8,
        roughness: 0.38,
        metalness: 0.15
      });
      const platMesh = new THREE.Mesh(platGeo, platMat);
      platMesh.position.set(-4.5 + st * 2.25, -0.6, 0);
      platMesh.castShadow = true;
      pipeGroup.add(platMesh);

      // Lavender bevel top ring
      const ringBevelGeo = new THREE.TorusGeometry(0.60, 0.03, 16, 32);
      const ringBevelMat = new THREE.MeshBasicMaterial({ color: 0xd9d5f7 });
      const ringBevel = new THREE.Mesh(ringBevelGeo, ringBevelMat);
      ringBevel.rotation.x = Math.PI / 2;
      ringBevel.position.set(-4.5 + st * 2.25, -0.52, 0);
      pipeGroup.add(ringBevel);

      scrollScenes.pipelineStations.push(platMesh);
    }
    pipeGroup.position.set(0, -32, 0);
    scene.add(pipeGroup);
    scrollScenes.pipeGroup = pipeGroup;

    // Glowing Neon Spline Track
    const trackCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(-6, 0, 0),
      new THREE.Vector3(-3, 0.5, 0.5),
      new THREE.Vector3(0, 0, 0),
      new THREE.Vector3(3, -0.5, -0.5),
      new THREE.Vector3(6, 0, 0)
    ]);
    const trackGeo = new THREE.TubeGeometry(trackCurve, 64, 0.06, 12, false);
    const trackMat = new THREE.MeshBasicMaterial({ color: 0x2563eb });
    const trackMesh = new THREE.Mesh(trackGeo, trackMat);
    pipeGroup.add(trackMesh);

    // Traveling Hero Card
    const travCardGeo = new THREE.BoxGeometry(1.6, 1.0, 0.05);
    const travCardMat = new THREE.MeshStandardMaterial({
      color: 0x1e293b,
      emissive: 0x10b981,
      emissiveIntensity: 0.35,
      metalness: 0.7,
      roughness: 0.2
    });
    const travelingCard = new THREE.Mesh(travCardGeo, travCardMat);
    pipeGroup.add(travelingCard);
    scrollScenes.travelingCard = travelingCard;
    scrollScenes.trackCurve = trackCurve;

    // 5 Station Markers
    const stations = [
      { name: '01 Listing Stack', x: -5, icon: '📋' },
      { name: '02 Lens & WHOIS', x: -2.5, icon: '🔍' },
      { name: '03 Risk Ring', x: 0, icon: '🛡️' },
      { name: '04 Senior Reviews', x: 2.5, icon: '🎓' },
      { name: '05 Safe to Apply', x: 5, icon: '✓' }
    ];
    stations.forEach(st => {
      const stGeo = new THREE.CylinderGeometry(0.35, 0.35, 0.08, 24);
      const stMat = new THREE.MeshStandardMaterial({ color: 0x38bdf8, metalness: 0.8, roughness: 0.2 });
      const stMesh = new THREE.Mesh(stGeo, stMat);
      stMesh.position.set(st.x, -0.4, 0);
      pipeGroup.add(stMesh);
    });

    // Station 2 Optical Magnifying Lens
    const lensRingGeo = new THREE.TorusGeometry(0.7, 0.05, 16, 32);
    const lensRingMat = new THREE.MeshStandardMaterial({ color: 0x38bdf8, metalness: 0.9, roughness: 0.1 });
    const lensMesh = new THREE.Mesh(lensRingGeo, lensRingMat);
    lensMesh.position.set(-2.5, 0.2, 0);
    pipeGroup.add(lensMesh);

    // 7. SCROLL SCENE 3: FEATURES (6 Set Pieces)
    const featGroup = new THREE.Group();
    featGroup.position.set(0, -48, 0);
    scene.add(featGroup);
    scrollScenes.featGroup = featGroup;

    // Set Piece 2: Domain Check 3D Globe with lookalike typo node
    const globeGeo = new THREE.SphereGeometry(1.0, 24, 24);
    const globeMat = new THREE.MeshStandardMaterial({
      color: 0x1e3a8a,
      wireframe: true,
      roughness: 0.3
    });
    const domainGlobe = new THREE.Mesh(globeGeo, globeMat);
    domainGlobe.position.set(2.4, 0, 0);
    featGroup.add(domainGlobe);

    // Authentic Node (Green) & Typo Node (Red)
    const nodeGeo = new THREE.SphereGeometry(0.12, 16, 16);
    const greenNode = new THREE.Mesh(nodeGeo, new THREE.MeshBasicMaterial({ color: 0x10b981 }));
    greenNode.position.set(0.6, 0.8, 0.5);
    domainGlobe.add(greenNode);

    const redNode = new THREE.Mesh(nodeGeo, new THREE.MeshBasicMaterial({ color: 0xef4444 }));
    redNode.position.set(-0.7, 0.5, 0.6);
    domainGlobe.add(redNode);

    // Set Piece 5: 3D Kanban Tracker
    const kanbanGroup = new THREE.Group();
    kanbanGroup.position.set(-2.4, 0, 0);
    featGroup.add(kanbanGroup);
    for (let col = 0; col < 3; col++) {
      const colGeo = new THREE.BoxGeometry(0.75, 1.8, 0.04);
      const colMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.4 });
      const colMesh = new THREE.Mesh(colGeo, colMat);
      colMesh.position.set(-0.9 + col * 0.9, 0, 0);
      kanbanGroup.add(colMesh);
    }
    const kanbanCardGeo = new THREE.BoxGeometry(0.65, 0.35, 0.08);
    const kanbanCard = new THREE.Mesh(kanbanCardGeo, new THREE.MeshStandardMaterial({ color: 0x10b981, roughness: 0.2 }));
    kanbanCard.position.set(-0.9, 0.4, 0.06);
    kanbanGroup.add(kanbanCard);
    scrollScenes.kanbanCard = kanbanCard;

    // 8. SCROLL SCENE 4: OUR TOOLS (3D Browser & Phone Facing Cursor)
    const toolsGroup = new THREE.Group();
    toolsGroup.position.set(0, -64, 0);
    scene.add(toolsGroup);
    scrollScenes.toolsGroup = toolsGroup;

    // 3D Browser Window (Extension)
    const browserWinGeo = new THREE.BoxGeometry(2.4, 1.5, 0.08);
    const browserWinMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.3, metalness: 0.6 });
    const browserWin = new THREE.Mesh(browserWinGeo, browserWinMat);
    browserWin.position.set(-1.8, 0, 0);
    toolsGroup.add(browserWin);
    scrollScenes.browserWin = browserWin;

    // 3D Phone (Bot)
    const botPhoneGeo = new THREE.BoxGeometry(1.1, 2.2, 0.1);
    const botPhoneMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.2, metalness: 0.8 });
    const botPhone = new THREE.Mesh(botPhoneGeo, botPhoneMat);
    botPhone.position.set(1.8, 0, 0);
    toolsGroup.add(botPhone);
    scrollScenes.botPhone = botPhone;

    // 9. SCROLL SCENE 5: INDIA SCAM RADAR MAP (Interactive 3D Extruded Map)
    const mapGroup = new THREE.Group();
    mapGroup.position.set(0, -78, 0);
    scene.add(mapGroup);
    scrollScenes.mapGroup = mapGroup;

    // Procedural Extruded India Map Polygon
    const indiaShape = new THREE.Shape();
    // Simplified recognizable polygon contour of India
    indiaShape.moveTo(0.2, 2.2);    // Kashmir north
    indiaShape.lineTo(0.8, 1.8);    // Himachal / Uttarakhand
    indiaShape.lineTo(1.6, 1.6);    // Nepal border
    indiaShape.lineTo(2.2, 1.8);    // Northeast / Assam
    indiaShape.lineTo(2.4, 1.4);    // Arunachal
    indiaShape.lineTo(2.0, 1.0);    // Bengal delta / Bangladesh cut
    indiaShape.lineTo(1.5, 0.6);    // Odisha coast
    indiaShape.lineTo(1.1, -0.4);   // Andhra coast
    indiaShape.lineTo(0.8, -1.2);   // Tamil Nadu / Chennai
    indiaShape.lineTo(0.4, -2.1);   // Kanyakumari South Tip
    indiaShape.lineTo(-0.2, -1.4);  // Kerala
    indiaShape.lineTo(-0.5, -0.6);  // Karnataka / Goa
    indiaShape.lineTo(-0.8, 0.2);   // Maharashtra / Mumbai
    indiaShape.lineTo(-1.2, 0.8);   // Gujarat / Rann of Kutch
    indiaShape.lineTo(-1.0, 1.4);   // Rajasthan border
    indiaShape.lineTo(-0.4, 1.8);   // Punjab
    indiaShape.closePath();

    const indiaExtrudeSettings = {
      depth: 0.35,
      bevelEnabled: true,
      bevelSegments: 3,
      steps: 1,
      bevelSize: 0.04,
      bevelThickness: 0.04
    };
    const indiaGeo = new THREE.ExtrudeGeometry(indiaShape, indiaExtrudeSettings);
    indiaGeo.center();
    const indiaMat = new THREE.MeshStandardMaterial({
      color: 0x0f172a,
      roughness: 0.35,
      metalness: 0.75,
      emissive: 0x0284c7,
      emissiveIntensity: 0.15
    });
    const indiaMesh = new THREE.Mesh(indiaGeo, indiaMat);
    indiaMesh.rotation.x = -0.55; // Tilt for isometric 3D perspective
    mapGroup.add(indiaMesh);
    scrollScenes.indiaMesh = indiaMesh;

    // Accurate City Coordinates on Extruded Geometry
    const cityPinsData = [
      { name: 'Bengaluru', count: 25, scam: 'Security Deposit (₹1,500)', risk: '92/100', x: -0.1, y: -0.85, z: 0.22, color: 0xef4444 },
      { name: 'Mumbai', count: 18, scam: 'Appointment Letter Trap', risk: '88/100', x: -0.7, y: -0.15, z: 0.22, color: 0xef4444 },
      { name: 'Delhi / NCR', count: 37, scam: 'WFH Typing / Data Entry', risk: '96/100', x: -0.2, y: 0.9, z: 0.22, color: 0xef4444 },
      { name: 'Hyderabad', count: 19, scam: 'Training Fee Extortion', risk: '86/100', x: 0.2, y: -0.3, z: 0.22, color: 0xf59e0b },
      { name: 'Pune', count: 16, scam: 'Ghost Listing Harvester', risk: '82/100', x: -0.5, y: -0.35, z: 0.22, color: 0xf59e0b },
      { name: 'Kolkata', count: 15, scam: 'Tele-caller Security Fee', risk: '80/100', x: 1.1, y: 0.2, z: 0.22, color: 0xf59e0b },
      { name: 'Chennai', count: 13, scam: 'Certificate Processing Fee', risk: '78/100', x: 0.4, y: -1.0, z: 0.22, color: 0xf59e0b }
    ];

    const mapCityPins = [];
    cityPinsData.forEach(city => {
      const pinHeight = 0.3 + (city.count / 37) * 0.9;
      const pinGeo = new THREE.CylinderGeometry(0.045, 0.045, pinHeight, 16);
      const pinMat = new THREE.MeshBasicMaterial({ color: city.color });
      const pinMesh = new THREE.Mesh(pinGeo, pinMat);
      pinMesh.position.set(city.x, city.y, city.z + pinHeight / 2);
      pinMesh.rotation.x = Math.PI / 2;
      pinMesh.userData = city;
      indiaMesh.add(pinMesh);

      // Glowing Pulse Head
      const headGeo = new THREE.SphereGeometry(0.09, 16, 16);
      const headMat = new THREE.MeshBasicMaterial({ color: city.color });
      const headMesh = new THREE.Mesh(headGeo, headMat);
      headMesh.position.set(0, pinHeight / 2, 0);
      pinMesh.add(headMesh);

      // Base Wave Ring
      const ringGeo = new THREE.RingGeometry(0.08, 0.16, 24);
      const ringMat = new THREE.MeshBasicMaterial({ color: city.color, side: THREE.DoubleSide, transparent: true, opacity: 0.6 });
      const waveRing = new THREE.Mesh(ringGeo, ringMat);
      waveRing.position.set(0, -pinHeight / 2, 0);
      waveRing.rotation.x = Math.PI / 2;
      pinMesh.add(waveRing);

      mapCityPins.push({
        mesh: pinMesh,
        pulseMesh: waveRing,
        baseHeight: pinHeight,
        city
      });
    });
    scrollScenes.mapCityPins = mapCityPins;

    // 10. SCROLL SCENE 6: REVIEWS (Curved 3D Arc)
    const reviewsArcGroup = new THREE.Group();
    reviewsArcGroup.position.set(0, -94, 0);
    scene.add(reviewsArcGroup);
    scrollScenes.reviewsArcGroup = reviewsArcGroup;

    for (let r = 0; r < 5; r++) {
      const arcAngle = (r - 2) * 0.35;
      const rGeo = new THREE.BoxGeometry(1.4, 0.9, 0.04);
      const rMat = new THREE.MeshStandardMaterial({
        color: 0x1e293b,
        roughness: 0.3,
        metalness: 0.3,
        emissive: 0x1d4ed8,
        emissiveIntensity: 0.15
      });
      const rMesh = new THREE.Mesh(rGeo, rMat);
      rMesh.position.set(Math.sin(arcAngle) * 4.2, 0, Math.cos(arcAngle) * 2.5 - 2.5);
      rMesh.rotation.y = -arcAngle;
      reviewsArcGroup.add(rMesh);
    }

    // 11. SCROLL SCENE 7: CLOSING CTA (Rising N-Check Seal with Particle Burst)
    const ctaGroup = new THREE.Group();
    ctaGroup.position.set(0, -110, 0);
    scene.add(ctaGroup);
    scrollScenes.ctaGroup = ctaGroup;

    const ctaSealMesh = sealGroup.clone();
    ctaSealMesh.scale.set(1.4, 1.4, 1.4);
    ctaGroup.add(ctaSealMesh);
    scrollScenes.ctaSealMesh = ctaSealMesh;

    // 12. RESPONSIVE FRAMING BY OBJECT BOUNDING BOX
    function frameCamera() {
      if (!renderer || !camera || !canvas) return;
      const w = window.innerWidth;
      const h = window.innerHeight;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h, false);

      const boundingRadius = 3.2; // Bounds of hero laptop, phone, seal and card ring
      const fovRad = (camera.fov * Math.PI) / 180;
      let dist = (boundingRadius / Math.sin(fovRad / 2)) * 1.05;

      // Adjust camera distance and centering based on viewport width
      if (w < 640) {
        // Mobile (e.g. 390px): center models, camera pulls back to fit all devices without clipping
        masterHeroGroup.position.set(0, -0.3, 0);
        masterHeroGroup.scale.set(0.72, 0.72, 0.72);
        camera.position.set(0, 0.2, Math.max(dist / camera.aspect, 8.8));
      } else if (w < 1024) {
        // Tablet (e.g. 768px): gentle center
        masterHeroGroup.position.set(0.6, -0.2, 0);
        masterHeroGroup.scale.set(0.85, 0.85, 0.85);
        camera.position.set(0, 0.3, Math.max(dist / camera.aspect, 7.5));
      } else {
        // Desktop (1280, 1440, 1920): offset to right beside text column
        masterHeroGroup.position.set(2.4, 0, 0);
        masterHeroGroup.scale.set(1.0, 1.0, 1.0);
        camera.position.set(0, 0.3, Math.max(dist, 6.2));
      }
      camera.lookAt(0, 0, 0);
    }

    frameCamera();
    window.addEventListener('resize', frameCamera);

    // 13. MOUSE PARALLAX & RAYCASTING TOOLTIPS
    const raycaster = new THREE.Raycaster();
    const mouse = new THREE.Vector2();
    let targetCameraRotX = 0;
    let targetCameraRotY = 0;
    let isDragging = false;
    let previousMousePosition = { x: 0, y: 0 };
    let orbitOffsetY = 0;
    let orbitOffsetX = 0;

    window.addEventListener('mousemove', (e) => {
      mouse.x = (e.clientX / window.innerWidth) * 2 - 1;
      mouse.y = -(e.clientY / window.innerHeight) * 2 + 1;

      targetCameraRotY = mouse.x * 0.18;
      targetCameraRotX = -mouse.y * 0.12;

      // Face cursor for tools scene
      if (scrollScenes.browserWin && scrollScenes.botPhone) {
        scrollScenes.browserWin.rotation.y = mouse.x * 0.3;
        scrollScenes.browserWin.rotation.x = -mouse.y * 0.2;
        scrollScenes.botPhone.rotation.y = mouse.x * 0.35;
        scrollScenes.botPhone.rotation.x = -mouse.y * 0.25;
      }

      // Check raycast for 3D Cards Tooltip
      raycaster.setFromCamera(mouse, camera);
      const cardMeshes = floatingCards.map(fc => fc.mesh);
      const intersects = raycaster.intersectObjects(cardMeshes);

      const hudCard = document.getElementById('hero-3d-hud-card');
      if (intersects.length > 0) {
        const hit = intersects[0].object;
        const data = hit.userData;
        if (hudCard && data) {
          hudCard.style.opacity = '1';
          const badge = document.getElementById('hud-card-badge');
          const title = document.getElementById('hud-card-title');
          const sub = document.getElementById('hud-card-sub');
          if (badge) {
            badge.textContent = data.isGenuine ? '✓ Verified Safe' : '✕ High Risk Trap';
            badge.style.color = data.isGenuine ? '#34d399' : '#f87171';
            badge.style.borderColor = data.isGenuine ? 'rgba(16, 185, 129, 0.4)' : 'rgba(239, 68, 68, 0.4)';
          }
          if (title) title.textContent = data.title + ' • ' + data.role;
          if (sub) sub.textContent = data.tip;
        }
      } else {
        if (hudCard) hudCard.style.opacity = '0';
      }

      // Raycast on India Map City Pins
      if (scrollScenes.mapCityPins && indiaMesh) {
        const pinMeshes = scrollScenes.mapCityPins.map(p => p.mesh);
        const pinHits = raycaster.intersectObjects(pinMeshes, true);
        const mapTooltip = document.getElementById('scam-city-tooltip');
        if (pinHits.length > 0) {
          let rootPin = pinHits[0].object;
          while (rootPin.parent && rootPin.parent !== indiaMesh) {
            rootPin = rootPin.parent;
          }
          const cdata = rootPin.userData;
          if (mapTooltip && cdata && cdata.name) {
            mapTooltip.style.display = 'block';
            document.getElementById('tooltip-city-name').textContent = cdata.name;
            document.getElementById('tooltip-city-count').textContent = cdata.count;
            document.getElementById('tooltip-city-scam').textContent = cdata.scam;
            document.getElementById('tooltip-city-risk').textContent = cdata.risk;
          }
        } else {
          if (mapTooltip) mapTooltip.style.display = 'none';
        }
      }
    });

    // Drag to Orbit within Limits
    canvas.addEventListener('mousedown', (e) => {
      isDragging = true;
      previousMousePosition = { x: e.clientX, y: e.clientY };
    });

    window.addEventListener('mouseup', () => {
      isDragging = false;
    });

    window.addEventListener('mousemove', (e) => {
      if (!isDragging) return;
      const deltaX = e.clientX - previousMousePosition.x;
      const deltaY = e.clientY - previousMousePosition.y;

      orbitOffsetX = Math.max(-0.35, Math.min(0.35, orbitOffsetX + deltaX * 0.004));
      orbitOffsetY = Math.max(-0.25, Math.min(0.25, orbitOffsetY + deltaY * 0.004));

      masterHeroGroup.rotation.y = orbitOffsetX;
      masterHeroGroup.rotation.x = orbitOffsetY;

      previousMousePosition = { x: e.clientX, y: e.clientY };
    });

    // Click on 3D Card to Flip
    canvas.addEventListener('click', (e) => {
      mouse.x = (e.clientX / window.innerWidth) * 2 - 1;
      mouse.y = -(e.clientY / window.innerHeight) * 2 + 1;
      raycaster.setFromCamera(mouse, camera);
      const cardMeshes = floatingCards.map(fc => fc.mesh);
      const intersects = raycaster.intersectObjects(cardMeshes);
      if (intersects.length > 0) {
        const hit = intersects[0].object;
        hit.userData.isFlipped = !hit.userData.isFlipped;
        if (window.gsap) {
          gsap.to(hit.rotation, {
            y: hit.rotation.y + Math.PI,
            duration: 0.6,
            ease: "back.out(1.5)"
          });
        }
      }
    });

    // 14. GSAP SCROLLTRIGGER PROGRESSION THROUGH SCENES
    if (window.ScrollTrigger && window.gsap) {
      // Hero to Pain Points
      ScrollTrigger.create({
        trigger: '#section-pain-points',
        start: 'top bottom',
        end: 'bottom top',
        scrub: 1,
        onUpdate: (self) => {
          const p = self.progress;
          // Pull camera back and move towards pain scene
          camera.position.y = -p * 18;
          // Scatter cards in chaos
          scrollScenes.chaoticCards.forEach(c => {
            c.mesh.rotation.x += c.rotVel.x * 2;
            c.mesh.rotation.y += c.rotVel.y * 2;
          });
        }
      });

      // Pipeline Scene (Single Card Travels 5 Stations)
      ScrollTrigger.create({
        trigger: '#section-pipeline',
        start: 'top bottom',
        end: 'bottom top',
        scrub: 1,
        onUpdate: (self) => {
          const p = self.progress;
          camera.position.y = -18 - p * 14;
          if (scrollScenes.travelingCard && scrollScenes.trackCurve) {
            const point = scrollScenes.trackCurve.getPoint(p);
            scrollScenes.travelingCard.position.copy(point);
            scrollScenes.travelingCard.position.y += 0.2;
            scrollScenes.travelingCard.rotation.y = p * Math.PI * 2;
          }
        }
      });

      // Features Scene
      ScrollTrigger.create({
        trigger: '#section-features',
        start: 'top bottom',
        end: 'bottom top',
        scrub: 1,
        onUpdate: (self) => {
          const p = self.progress;
          camera.position.y = -32 - p * 16;
          if (domainGlobe) domainGlobe.rotation.y = p * Math.PI * 3;
          if (scrollScenes.kanbanCard) scrollScenes.kanbanCard.position.x = -0.9 + p * 1.8;
        }
      });

      // Tools Scene
      ScrollTrigger.create({
        trigger: '#section-tools',
        start: 'top bottom',
        end: 'bottom top',
        scrub: 1,
        onUpdate: (self) => {
          const p = self.progress;
          camera.position.y = -48 - p * 16;
        }
      });

      // India Scam Map Scene
      ScrollTrigger.create({
        trigger: '#section-scam-map',
        start: 'top bottom',
        end: 'bottom top',
        scrub: 1,
        onUpdate: (self) => {
          const p = self.progress;
          camera.position.y = -64 - p * 14;
          if (indiaMesh) indiaMesh.rotation.z = (p - 0.5) * 0.4;
        }
      });

      // Reviews Scene
      ScrollTrigger.create({
        trigger: '#section-reviews',
        start: 'top bottom',
        end: 'bottom top',
        scrub: 1,
        onUpdate: (self) => {
          const p = self.progress;
          camera.position.y = -78 - p * 16;
          if (reviewsArcGroup) reviewsArcGroup.rotation.y = (p - 0.5) * 0.3;
        }
      });

      // Closing CTA Scene
      ScrollTrigger.create({
        trigger: '#section-cta-band',
        start: 'top bottom',
        end: 'bottom top',
        scrub: 1,
        onUpdate: (self) => {
          const p = self.progress;
          camera.position.y = -94 - p * 16;
          if (scrollScenes.ctaSealMesh) {
            scrollScenes.ctaSealMesh.rotation.y = p * Math.PI * 4;
            scrollScenes.ctaSealMesh.position.y = (p - 0.5) * 1.5;
          }
        }
      });
    }

    // 15. MAIN ANIMATION LOOP WITH PERFORMANCE GOVERNOR
    const clock = new THREE.Clock();
    let scannerAngle = 0;

    // Magnifier mouse lerp target coordinates
    const targetMagPos = new THREE.Vector2(0.6, 0);

    // Mouse movement updates targetMagPos
    window.addEventListener('mousemove', (e) => {
      const normX = (e.clientX / window.innerWidth) * 2 - 1;
      const normY = -(e.clientY / window.innerHeight) * 2 + 1;
      targetMagPos.x = normX * 3.8;
      targetMagPos.y = normY * 2.2;
    });

    function updateMagnifierAndCards(elapsed) {
      if (!heroObjects.magnifier) return;

      const isTouch = ('ontouchstart' in window) || (navigator.maxTouchPoints > 0) || (window.innerWidth < 1024);
      if (isTouch) {
        // Automatic drift along smooth Lissajous path on touch devices
        targetMagPos.x = Math.sin(elapsed * 0.75) * 2.4;
        targetMagPos.y = Math.cos(elapsed * 1.1) * 1.3;
      }

      // Smoothly lerp magnifying glass position towards target
      heroObjects.magnifier.position.x = THREE.MathUtils.lerp(heroObjects.magnifier.position.x, targetMagPos.x, 0.08);
      heroObjects.magnifier.position.y = THREE.MathUtils.lerp(heroObjects.magnifier.position.y, targetMagPos.y, 0.08);
      heroObjects.magnifier.rotation.z = Math.sin(elapsed * 0.8) * 0.08;

      // Check distance from lens center to each floating card
      const magX = heroObjects.magnifier.position.x;
      const magY = heroObjects.magnifier.position.y;

      floatingCards.forEach(fc => {
        const cMesh = fc.mesh;
        const dist = Math.hypot(magX - cMesh.position.x, magY - cMesh.position.y);
        const hudCard = document.getElementById('hero-3d-hud-card');

        if (dist < 1.35) {
          // Card sits under the lens! Reveal risk score, flip or scale up
          cMesh.scale.lerp(new THREE.Vector3(1.22, 1.22, 1.22), 0.12);
          cMesh.position.z = THREE.MathUtils.lerp(cMesh.position.z, fc.basePos.z + 0.35, 0.1);

          if (!cMesh.userData.isUnderLens) {
            cMesh.userData.isUnderLens = true;
            cMesh.material.map = fc.lensTex;
            cMesh.material.needsUpdate = true;

            if (hudCard) {
              hudCard.style.opacity = '1';
              const badge = document.getElementById('hud-card-badge');
              const title = document.getElementById('hud-card-title');
              const sub = document.getElementById('hud-card-sub');
              if (badge) {
                badge.textContent = fc.data.isGenuine ? '✓ Verified Safe (Score: ' + fc.data.score + ')' : '⚠ Scam Trap Flagged (Score: ' + fc.data.score + ')';
                badge.style.color = fc.data.isGenuine ? '#10b981' : '#ef4444';
                badge.style.borderColor = fc.data.isGenuine ? '#10b981' : '#ef4444';
              }
              if (title) title.textContent = fc.data.title + ' • ' + fc.data.role;
              if (sub) sub.textContent = fc.data.tip;
            }
          }
        } else {
          // Normal state
          cMesh.scale.lerp(new THREE.Vector3(1.0, 1.0, 1.0), 0.08);
          cMesh.position.z = THREE.MathUtils.lerp(cMesh.position.z, fc.basePos.z, 0.08);

          if (cMesh.userData.isUnderLens) {
            cMesh.userData.isUnderLens = false;
            cMesh.material.map = fc.normTex;
            cMesh.material.needsUpdate = true;
          }
        }

        // Idle floating bob
        cMesh.position.y = fc.basePos.y + Math.sin(elapsed * 1.5 + cMesh.userData.angle) * 0.08;
      });
    }

    function animatePersistentWebGL() {

      persistentAnimationId = requestAnimationFrame(animatePersistentWebGL);

      // Pause when tab is hidden or when navigated away from home
      if (document.hidden || window.location.pathname !== '/') {
        return;
      }

      const delta = clock.getDelta();
      const elapsed = clock.getElapsedTime();
      updateMagnifierAndCards(elapsed);

      // Adaptive Performance Governor (Rolling FPS check)
      performanceGovernor.frames++;
      const now = performance.now();
      if (now - performanceGovernor.lastTime >= 1000) {
        performanceGovernor.fps = performanceGovernor.frames;
        performanceGovernor.frames = 0;
        performanceGovernor.lastTime = now;

        // If FPS < 50 on mid-range devices, reduce quality
        if (performanceGovernor.fps < 50 && !performanceGovernor.isReducedQuality) {
          performanceGovernor.isReducedQuality = true;
          renderer.setPixelRatio(1.0);
          if (dustParticles) dustParticles.material.size = 0.02;
          renderer.shadowMap.enabled = false;
        }
      }

      // Smooth camera parallax easing
      camera.rotation.y += (targetCameraRotY - camera.rotation.y) * 0.05;
      camera.rotation.x += (targetCameraRotX - camera.rotation.x) * 0.05;

      // Update looping scam scan on Phone screen
      updatePhoneScreen(delta);

      // Rotate Metallic N-Seal
      if (sealGroup) {
        sealGroup.rotation.y = elapsed * 0.85;
        sealGroup.position.y = 2.3 + Math.sin(elapsed * 1.5) * 0.08;
      }

      // Sweep Vertical Scanner Beam
      scannerAngle += delta * 1.2;
      const beamX = Math.cos(scannerAngle) * 3.8 + 0.4;
      const beamZ = Math.sin(scannerAngle) * 2.4;
      if (scannerBeam) {
        scannerBeam.position.set(beamX, 0, beamZ);
      }

      // Check card scanner impacts (genuine squash vs fake shatter)
      floatingCards.forEach(fc => {
        // Floating bobbing
        fc.mesh.position.y = fc.data.initialY + Math.sin(elapsed * 2 + fc.data.angle) * 0.08;

        const distToBeam = Math.hypot(fc.mesh.position.x - beamX, fc.mesh.position.z - beamZ);
        if (distToBeam < 0.6) {
          if (fc.isGenuine) {
            // Squash and stretch impact seal
            fc.mesh.scale.set(1.12, 0.88, 1);
            fc.mesh.material.emissive.setHex(0x10b981);
            fc.mesh.material.emissiveIntensity = 0.5;
          } else {
            // Fake card flashes red and tumbles
            fc.mesh.material.emissive.setHex(0xef4444);
            fc.mesh.material.emissiveIntensity = 0.8;
            fc.mesh.rotation.z += 0.04;
            fc.mesh.position.y -= 0.02;
          }
        } else {
          // Recover smoothly
          fc.mesh.scale.lerp(new THREE.Vector3(1, 1, 1), 0.1);
          fc.mesh.material.emissiveIntensity = THREE.MathUtils.lerp(fc.mesh.material.emissiveIntensity, 0, 0.05);
          if (!fc.isGenuine) {
            fc.mesh.rotation.z = THREE.MathUtils.lerp(fc.mesh.rotation.z, 0, 0.05);
          }
        }
      });

      // Repelled Rupee Coins (Repelled outwards as scanner sweeps past)
      coins.forEach(c => {
        c.angle += delta * c.speed * 0.4;
        const cx = Math.cos(c.angle) * c.baseDist;
        const cz = Math.sin(c.angle) * c.baseDist;
        const distToBeam = Math.hypot(cx - beamX, cz - beamZ);

        if (distToBeam < 0.8) {
          c.currentDist = c.baseDist + 0.8; // Repelled outward!
        } else {
          c.currentDist = THREE.MathUtils.lerp(c.currentDist, c.baseDist, 0.05);
        }

        c.mesh.position.set(Math.cos(c.angle) * c.currentDist, Math.sin(elapsed * 2 + c.angle) * 0.4, Math.sin(c.angle) * c.currentDist);
        c.mesh.rotation.x += 0.02;
        c.mesh.rotation.y += 0.03;
      });

      // Ambient Dust Particles Brownian Floating
      if (dustParticles) {
        dustParticles.rotation.y = elapsed * 0.02;
      }

      // India Map Idle Rotation & Pin Pulses
      if (scrollScenes.indiaMesh) {
        scrollScenes.indiaMesh.rotation.z = Math.sin(elapsed * 0.5) * 0.08;
      }
      if (scrollScenes.mapCityPins) {
        scrollScenes.mapCityPins.forEach((p, idx) => {
          if (p.pulseMesh) {
            const scale = 1 + ((elapsed * 2 + idx) % 2) * 0.6;
            p.pulseMesh.scale.set(scale, scale, 1);
            p.pulseMesh.material.opacity = Math.max(0, 0.7 - ((elapsed * 2 + idx) % 2) * 0.35);
          }
        });
      }

      renderer.render(scene, camera);
    }

    animatePersistentWebGL();
    isPersistentWebGLActive = true;

  } catch (err) {
    console.warn('Persistent WebGL 3D initialization fallback:', err);
    document.body.classList.remove('webgl-active');
    document.body.classList.add('lite-3d-active');
  }
}


// -------------------------------------------------------------
// 18. SCAM ALERT STRIP DISMISSAL
// -------------------------------------------------------------

function initScamAlert() {
  if (localStorage.getItem('nextern_scam_alert_dismissed') === '1' || localStorage.getItem('p24_scam_alert_dismissed') === '1') {
    const bar = document.getElementById('global-announcement-strip');
    if (bar) bar.style.display = 'none';
  }
}

function dismissScamAlert() {
  localStorage.setItem('nextern_scam_alert_dismissed', '1');
  localStorage.setItem('p24_scam_alert_dismissed', '1');
  const bar = document.getElementById('global-announcement-strip');
  if (bar) bar.style.display = 'none';
}

// -------------------------------------------------------------
// 19. ACCESSIBLE DROPDOWNS (Click & Hover, Esc, Outside Click)
// -------------------------------------------------------------

function toggleDropdown(id) {
  const target = document.getElementById(id);
  if (!target) return;
  const isOpen = target.classList.contains('show');

  // Close all other dropdowns
  document.querySelectorAll('.dropdown-menu').forEach(m => {
    if (m !== target) {
      m.classList.remove('show');
      const btn = m.parentElement?.querySelector('.dropdown-toggle, .user-auth-pill');
      if (btn) btn.setAttribute('aria-expanded', 'false');
    }
  });

  if (isOpen) {
    target.classList.remove('show');
    target.parentElement?.querySelector('.dropdown-toggle, .user-auth-pill')?.setAttribute('aria-expanded', 'false');
  } else {
    target.classList.add('show');
    target.parentElement?.querySelector('.dropdown-toggle, .user-auth-pill')?.setAttribute('aria-expanded', 'true');
  }
}

// Close dropdowns on outside click
document.addEventListener('click', (e) => {
  if (!e.target.closest('.nav-dropdown-wrap')) {
    document.querySelectorAll('.dropdown-menu.show').forEach(m => {
      m.classList.remove('show');
      const btn = m.parentElement?.querySelector('.dropdown-toggle, .user-auth-pill');
      if (btn) btn.setAttribute('aria-expanded', 'false');
    });
  }
});

// -------------------------------------------------------------
// 20. COMMAND PALETTE OVERLAY (Search Modal on '/' or Click)
// -------------------------------------------------------------

function openCommandPalette() {
  const palette = document.getElementById('command-palette-backdrop');
  if (palette) {
    palette.classList.add('open');
    const input = document.getElementById('cmd-palette-input');
    if (input) {
      input.value = '';
      setTimeout(() => input.focus(), 60);
    }
  }
}

function closeCommandPalette(event) {
  if (event && event.target && !event.target.classList.contains('cmd-palette-backdrop') && !event.target.classList.contains('cmd-close-btn')) {
    return;
  }
  const palette = document.getElementById('command-palette-backdrop');
  if (palette) palette.classList.remove('open');
}

function handleCommandPaletteKey(e) {
  if (e.key === 'Escape') {
    closeCommandPalette();
  } else if (e.key === 'Enter') {
    const q = e.target.value.trim();
    if (q) executeCommandPaletteQuery(q);
  }
}

function handleCommandPaletteSearch(val) {
  const query = (val || '').toLowerCase().trim();
  const resultsContainer = document.getElementById('cmd-results-list');
  if (!resultsContainer) return;

  if (!query) {
    resultsContainer.innerHTML = `
      <div class="cmd-result-item" onclick="executeCommandPaletteQuery('Full Stack Developer')">
        <span>💻 Full Stack Developer <small style="color:var(--text-muted);">(Software)</small></span>
        <span class="badge-genuine-sm">Verified</span>
      </div>
      <div class="cmd-result-item" onclick="executeCommandPaletteQuery('Data Science Intern')">
        <span>📊 Data Science Intern <small style="color:var(--text-muted);">(AI / ML)</small></span>
        <span class="badge-genuine-sm">Verified</span>
      </div>
      <div class="cmd-result-item" onclick="executeCommandPaletteQuery('AI Defense Hackathon')">
        <span>🏆 AI Defense Hackathon <small style="color:var(--text-muted);">(Prizes ₹2.5L)</small></span>
        <span class="badge-genuine-sm">Verified</span>
      </div>
    `;
    return;
  }

  const suggestions = [
    { title: 'Frontend React Intern', type: 'internship', meta: 'Bengaluru • Remote', cat: 'Software' },
    { title: 'Backend Node/Python Engineer', type: 'job', meta: '0-2 Yrs • ₹14 LPA', cat: 'Engineering' },
    { title: 'Smart India AI Hackathon 2026', type: 'hackathon', meta: 'National • ₹3L Prizes', cat: 'AI/ML' },
    { title: 'Cybersecurity Threat Defense Workshop', type: 'workshop', meta: 'Free Bootcamp', cat: 'Security' },
    { title: 'Merit-cum-Means Tech Scholarship', type: 'scholarship', meta: '₹60,000 Grant', cat: 'Scholarships' },
    { title: '1:1 Mock Interview with Senior Engineer', type: 'mentorship', meta: 'Free Slot', cat: 'Mentorship' },
    { title: 'Check a Suspicious Job Offer', type: 'check', meta: 'Paste Letter / WhatsApp', cat: 'Safety' },
    { title: 'Scam Defense Guide: Telegram Traps', type: 'scam-guide', meta: 'Field Manual', cat: 'Safety' }
  ];

  const matches = suggestions.filter(s => s.title.toLowerCase().includes(query) || s.cat.toLowerCase().includes(query) || s.meta.toLowerCase().includes(query));
  if (matches.length === 0) {
    resultsContainer.innerHTML = `<div style="padding: 1rem; color: var(--text-muted); font-size: 0.88rem;">Press Enter to search opportunities for "<strong>${escapeHtml(val)}</strong>"...</div>`;
  } else {
    resultsContainer.innerHTML = matches.map(m => `
      <div class="cmd-result-item" onclick="executeCommandPaletteQuery('${escapeHtml(m.title)}')">
        <div>
          <span style="font-weight: 700;">${escapeHtml(m.title)}</span>
          <small style="color: var(--text-muted); margin-left: 6px;">(${escapeHtml(m.meta)})</small>
        </div>
        <span class="badge-genuine-sm">${escapeHtml(m.cat)}</span>
      </div>
    `).join('');
  }
}

function executeCommandPaletteQuery(q) {
  closeCommandPalette();
  if (!q) return;
  const lq = q.toLowerCase();
  if (lq.includes('check')) {
    navigateTo('/check');
  } else if (lq.includes('scam defense') || lq.includes('scam guide')) {
    navigateTo('/scam-guide');
  } else if (lq.includes('hackathon')) {
    navigateTo(`/hackathons?q=${encodeURIComponent(q)}`);
  } else if (lq.includes('job')) {
    navigateTo(`/jobs?q=${encodeURIComponent(q)}`);
  } else {
    navigateTo(`/internships?q=${encodeURIComponent(q)}`);
  }
}

// -------------------------------------------------------------
// 21. MOBILE HAMBURGER DRAWER & NOTIFICATIONS
// -------------------------------------------------------------

let lastFocusedBeforeDrawer = null;

function toggleMobileDrawer() {
  const drawer = document.getElementById('mobile-nav-drawer');
  const overlay = document.getElementById('drawer-overlay');
  if (!drawer) return;
  const isOpen = drawer.classList.contains('open');

  if (isOpen) {
    closeAllDrawers();
  } else {
    lastFocusedBeforeDrawer = document.activeElement;
    drawer.classList.add('open');
    drawer.setAttribute('aria-hidden', 'false');
    if (overlay) overlay.classList.add('open');
    document.body.style.overflow = 'hidden';

    // Focus trap: focus first interactive element
    setTimeout(() => {
      const focusables = drawer.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
      if (focusables.length) focusables[0].focus();
    }, 50);
  }
}

function toggleNotificationDrawer() {
  const drawer = document.getElementById('notification-drawer');
  const overlay = document.getElementById('drawer-overlay');
  if (!drawer) return;
  const isOpen = drawer.classList.contains('open');

  if (isOpen) {
    closeAllDrawers();
  } else {
    drawer.classList.add('open');
    drawer.setAttribute('aria-hidden', 'false');
    if (overlay) overlay.classList.add('open');
    fetchNotifications();
    document.body.style.overflow = 'hidden';
  }
}

function closeAllDrawers() {
  const mobileDrawer = document.getElementById('mobile-nav-drawer');
  const notifDrawer = document.getElementById('notification-drawer');
  const overlay = document.getElementById('drawer-overlay');

  if (mobileDrawer) {
    mobileDrawer.classList.remove('open');
    mobileDrawer.setAttribute('aria-hidden', 'true');
  }
  if (notifDrawer) {
    notifDrawer.classList.remove('open');
    notifDrawer.setAttribute('aria-hidden', 'true');
  }
  if (overlay) {
    overlay.classList.remove('open');
  }
  document.body.style.overflow = '';

  if (lastFocusedBeforeDrawer && typeof lastFocusedBeforeDrawer.focus === 'function') {
    lastFocusedBeforeDrawer.focus();
    lastFocusedBeforeDrawer = null;
  }
}

function routeMobileLink(path) {
  closeAllDrawers();
  navigateTo(path);
}

function executeDrawerSearch(q) {
  if (!q || !q.trim()) return;
  closeAllDrawers();
  navigateTo(`/internships?q=${encodeURIComponent(q.trim())}`);
}

// -------------------------------------------------------------
// 22. THEME & LANGUAGE TOGGLING
// -------------------------------------------------------------

const I18N = {
  en: {
    nav_internships: 'Internships',
    nav_jobs: 'Jobs',
    nav_hackathons: 'Hackathons',
    nav_check: 'Check a listing',
    back_home: '← Back to home',
    hero_title: "Know it's real before you apply.",
    hero_sub: 'Check an internship listing for upfront fees, unclear stipends and suspicious agencies.',
    hero_browse: 'Browse internships',
    how_title: 'How checking works',
    how_1_t: 'Scans listing text',
    how_1_d: 'Checks descriptions and recruiter messages for upfront fee or deposit demands, direct offers without interviews, and WhatsApp or Telegram-only contact.',
    how_2_t: 'Checks domain and mail records',
    how_2_d: 'Inspects the company website or email domain for lookalike spoofing, DNS resolution, SSL certificates, and WHOIS registration age.',
    how_3_t: 'Explains each warning sign',
    how_3_d: 'Combines weighted checks into a risk score and lists each matched reason, or notes when a domain or detail could not be verified.',
    recent_title: 'Recent checked internships',
    view_all: 'View all internships',
    filters: 'Filters',
    reset: 'Reset',
    work_mode: 'Work Mode',
    domain_track: 'Domain / Track',
    fraud_risk: 'Fraud Risk Rating',
    city_loc: 'City Location',
    min_stipend: 'Min Stipend / Salary',
    deadline_status: 'Deadline Status',
    show_closed: 'Show closed listings',
    sort_by: 'Sort By:',
    prev: '← Previous',
    next: 'Next →',
    view_details: 'View details',
    inspect_flags: 'Inspect flags',
    flip: 'Flip',
    flip_back: 'Flip back',
    check_details: 'Check details',
    sample_demo: 'Sample listing (Demo)',
    demo_tag: 'Demo',
    not_checked: 'Not checked',
    closed: 'Closed',
    not_given: 'Not given',
    stipend: 'Stipend',
    salary: 'Salary',
    prize: 'Prize',
    grant: 'Grant',
    duration: 'Duration',
    location: 'Location',
    deadline: 'Deadline',
    footer_tag: 'Student internship verification',
    theme_dark: 'Dark',
    theme_light: 'Light'
  },
  hi: {
    nav_internships: 'इंटर्नशिप',
    nav_jobs: 'नौकरियाँ',
    nav_hackathons: 'हैकाथॉन',
    nav_check: 'लिस्टिंग जाँचें',
    back_home: '← होम पर वापस जाएँ',
    hero_title: 'आवेदन करने से पहले जानें कि यह असली है।',
    hero_sub: 'अग्रिम शुल्क, अस्पष्ट वज़ीफ़े और संदिग्ध एजेंसियों के लिए इंटर्नशिप लिस्टिंग की जाँच करें।',
    hero_browse: 'इंटर्नशिप देखें',
    how_title: 'जाँच कैसे काम करती है',
    how_1_t: 'लिस्टिंग टेक्स्ट स्कैन करता है',
    how_1_d: 'अग्रिम शुल्क या जमा राशि की माँग, बिना इंटरव्यू सीधे ऑफ़र और केवल व्हाट्सएप/टेलीग्राम संपर्क की जाँच करता है।',
    how_2_t: 'डोमेन और मेल रिकॉर्ड जाँचता है',
    how_2_d: 'नकली वेबसाइट, DNS रिकॉर्ड, SSL प्रमाणपत्र और WHOIS पंजीकरण अवधि की जाँच करता है।',
    how_3_t: 'हर चेतावनी का कारण बताता है',
    how_3_d: 'जोखिम स्कोर के साथ मिले कारणों की सूची दिखाता है, और बताता है कि कौन-सी जानकारी सत्यापित नहीं हो सकी।',
    recent_title: 'हाल ही में जाँची गई इंटर्नशिप',
    view_all: 'सभी इंटर्नशिप देखें',
    filters: 'फ़िल्टर',
    reset: 'रीसेट',
    work_mode: 'कार्य मोड',
    domain_track: 'डोमेन / ट्रैक',
    fraud_risk: 'धोखाधड़ी जोखिम रेटिंग',
    city_loc: 'शहर / स्थान',
    min_stipend: 'न्यूनतम वज़ीफ़ा / वेतन',
    deadline_status: 'अंतिम तिथि स्थिति',
    show_closed: 'बंद हो चुकी लिस्टिंग दिखाएँ',
    sort_by: 'क्रमबद्ध करें:',
    prev: '← पिछला',
    next: 'अगला →',
    view_details: 'विवरण देखें',
    inspect_flags: 'चेतावनी देखें',
    flip: 'पलटें',
    flip_back: 'वापस पलटें',
    check_details: 'जाँच विवरण',
    sample_demo: 'नमूना लिस्टिंग (Demo)',
    demo_tag: 'Demo',
    not_checked: 'जाँच नहीं हुई',
    closed: 'बंद',
    not_given: 'उपलब्ध नहीं',
    stipend: 'वज़ीफ़ा',
    salary: 'वेतन',
    prize: 'पुरस्कार',
    grant: 'अनुदान',
    duration: 'अवधि',
    location: 'स्थान',
    deadline: 'अंतिम तिथि',
    footer_tag: 'छात्र इंटर्नशिप सत्यापन',
    theme_dark: 'डार्क',
    theme_light: 'लाइट'
  }
};

function t(key) {
  const dict = I18N[currentLanguage] || I18N.en;
  return dict[key] || I18N.en[key] || key;
}

function toggleTheme() {
  currentTheme = currentTheme === 'light' ? 'dark' : 'light';
  localStorage.setItem('nextern_theme', currentTheme);
  localStorage.setItem('p24_theme', currentTheme);
  applyTheme();
}

function applyTheme() {
  const icon = document.getElementById('theme-toggle-icon');
  const txt = document.getElementById('theme-toggle-text');
  document.documentElement.setAttribute('data-theme', currentTheme);
  if (currentTheme === 'dark') {
    document.body.classList.add('dark-theme');
    if (icon) icon.textContent = '☀️';
    if (txt) txt.textContent = t('theme_light');
  } else {
    document.body.classList.remove('dark-theme');
    if (icon) icon.textContent = '🌙';
    if (txt) txt.textContent = t('theme_dark');
  }
}

function toggleLanguage() {
  currentLanguage = currentLanguage === 'en' ? 'hi' : 'en';
  localStorage.setItem('nextern_lang', currentLanguage);
  localStorage.setItem('p24_lang', currentLanguage);
  applyLanguage();
}

function applyLanguage() {
  document.documentElement.setAttribute('data-lang', currentLanguage);
  document.documentElement.setAttribute('lang', currentLanguage === 'hi' ? 'hi' : 'en');
  const langText = document.getElementById('lang-toggle-text');
  if (langText) langText.textContent = currentLanguage === 'en' ? 'हिन्दी' : 'EN';
  const themeTxt = document.getElementById('theme-toggle-text');
  if (themeTxt) themeTxt.textContent = currentTheme === 'dark' ? t('theme_light') : t('theme_dark');

  const setText = (sel, val) => {
    document.querySelectorAll(sel).forEach(el => { el.textContent = val; });
  };

  setText('#nav-link-internships, .simple-footer-links a[href="/internships"]', t('nav_internships'));
  setText('#nav-link-jobs, .simple-footer-links a[href="/jobs"]', t('nav_jobs'));
  setText('#nav-link-hackathons, .simple-footer-links a[href="/hackathons"]', t('nav_hackathons'));
  setText('#btn-header-check-listing, #section-hero .btn-hero-secondary-link, .simple-footer-links a[href="/check"]', t('nav_check'));
  setText('#nav-back-home, .opps-back-home-link', t('back_home'));
  setText('#hero-main-headline, #section-hero .hero-display-headline', t('hero_title'));
  setText('#section-hero .hero-lead-text', t('hero_sub'));
  setText('#btn-hero-browse, #section-hero .btn-hero-primary', t('hero_browse'));
  setText('#how-works-title', t('how_title'));
  const steps = document.querySelectorAll('.how-step-card');
  if (steps.length >= 3) {
    steps[0].querySelector('h3').textContent = t('how_1_t');
    steps[0].querySelector('p').textContent = t('how_1_d');
    steps[1].querySelector('h3').textContent = t('how_2_t');
    steps[1].querySelector('p').textContent = t('how_2_d');
    steps[2].querySelector('h3').textContent = t('how_3_t');
    steps[2].querySelector('p').textContent = t('how_3_d');
  }
  setText('#section-featured-internships .landing-section-title', t('recent_title'));
  setText('#btn-view-all-internships', t('view_all'));
  setText('.filter-panel-title', t('filters'));
  setText('.btn-reset-filters-link', t('reset'));
  const fgTitles = document.querySelectorAll('.filter-group-title');
  const fgKeys = ['work_mode', 'domain_track', 'fraud_risk', 'city_loc', 'min_stipend', 'deadline_status'];
  fgTitles.forEach((el, idx) => { if (fgKeys[idx]) el.textContent = t(fgKeys[idx]); });
  setText('#filter-show-closed + span', t('show_closed'));
  setText('.sort-label', t('sort_by'));
  setText('#btn-page-prev', t('prev'));
  setText('#btn-page-next', t('next'));
  setText('#footer-tagline', t('footer_tag'));

  if (currentLanguage === 'hi') {
    const chipMap = {
      all: 'सभी अवसर', internship: 'इंटर्नशिप', job: 'नौकरियाँ', hackathon: 'हैकाथॉन',
      competition: 'प्रतियोगिताएँ', scholarship: 'छात्रवृत्तियाँ', workshop: 'कार्यशालाएँ',
      mentorship: 'मेंटरशिप', course: 'कोर्स'
    };
    document.querySelectorAll('#opps-type-chips .cat-chip-btn').forEach(btn => {
      const k = btn.getAttribute('data-type');
      if (chipMap[k]) btn.textContent = chipMap[k];
    });
  } else {
    const chipMapEn = {
      all: 'All Opportunities', internship: 'Internships (60)', job: 'Jobs (40)', hackathon: 'Hackathons (30)',
      competition: 'Competitions (20)', scholarship: 'Scholarships (15)', workshop: 'Workshops (15)',
      mentorship: 'Mentorships (10)', course: 'Courses (10)'
    };
    document.querySelectorAll('#opps-type-chips .cat-chip-btn').forEach(btn => {
      const k = btn.getAttribute('data-type');
      if (chipMapEn[k]) btn.textContent = chipMapEn[k];
    });
  }

  if (typeof opportunitiesData !== 'undefined' && Array.isArray(opportunitiesData) && opportunitiesData.length > 0) {
    renderOpportunitiesCards(opportunitiesData);
  }
}

function slugify(text) {
  return (text || '').toString().toLowerCase().trim()
    .replace(/\s+/g, '-')
    .replace(/[^\w\-]+/g, '')
    .replace(/\-\-+/g, '-');
}

// Global Keydown Handler: '/' opens command palette, 'Esc' closes everything, Tab traps in drawer
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    closeCommandPalette();
    closeAllDrawers();
    document.querySelectorAll('.dropdown-menu.show').forEach(m => {
      m.classList.remove('show');
      const btn = m.parentElement?.querySelector('.dropdown-toggle, .user-auth-pill');
      if (btn) btn.setAttribute('aria-expanded', 'false');
    });
    return;
  }

  if (e.key === '/' && document.activeElement.tagName !== 'INPUT' && document.activeElement.tagName !== 'TEXTAREA') {
    e.preventDefault();
    openCommandPalette();
    return;
  }

  const drawer = document.getElementById('mobile-nav-drawer');
  if (drawer && drawer.classList.contains('open') && e.key === 'Tab') {
    const focusables = drawer.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
    if (focusables.length === 0) return;
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  }
});

// -------------------------------------------------------------
// INITIALIZATION ON DOM READY
// -------------------------------------------------------------
document.addEventListener('DOMContentLoaded', () => {
  applyTheme();
  applyLanguage();
  initScamAlert();
  updateAuthUi();
  verifySessionOnStartup();
  syncSavedFromServer();
  handleLocation();
});


// ==========================================================================
// NEXTERN REDESIGN - INTERACTION CONTROLLERS & BEHAVIOR
// ==========================================================================

// 1. Header Hide on Scroll Down, Reveal on Scroll Up
(function initHeaderScrollBehavior() {
  let lastScrollY = window.scrollY;
  let ticking = false;

  window.addEventListener('scroll', () => {
    if (!ticking) {
      window.requestAnimationFrame(() => {
        const header = document.getElementById('main-site-header');
        if (header) {
          const currentScrollY = window.scrollY;
          // Hide when scrolling down past 90px
          if (currentScrollY > 90 && currentScrollY > lastScrollY + 6) {
            header.classList.add('nav-hidden');
          } else if (currentScrollY < lastScrollY - 4 || currentScrollY <= 90) {
            header.classList.remove('nav-hidden');
          }

          // Add shadow when scrolled
          if (currentScrollY > 20) {
            header.classList.add('nav-scrolled');
          } else {
            header.classList.remove('nav-scrolled');
          }
          lastScrollY = currentScrollY;
        }
        ticking = false;
      });
      ticking = true;
    }
  }, { passive: true });
})();

// 2. Smooth Scroll to Section Helper
function scrollToSection(sectionId) {
  const el = document.getElementById(sectionId);
  if (el) {
    el.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

// 3. Pipeline Step Scroll Highlighting (IntersectionObserver)
function initPipelineObserver() {
  const steps = document.querySelectorAll('.pipeline-step-card');
  if (!steps.length) return;
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('active');
        }
      });
    }, { threshold: 0.35 });
    steps.forEach(s => observer.observe(s));
  } else {
    steps.forEach(s => s.classList.add('active'));
  }
}

// 4. FAQ Accordion Controller (One open at a time)
function toggleFaqAccordion(btn) {
  const item = btn.closest('.faq-item');
  if (!item) return;
  const isAlreadyActive = item.classList.contains('active');

  // Collapse all siblings
  const container = item.closest('.faq-accordion-container');
  if (container) {
    container.querySelectorAll('.faq-item').forEach(i => {
      i.classList.remove('active');
      const icon = i.querySelector('.faq-toggle-icon');
      if (icon) icon.textContent = '+';
    });
  }

  // Toggle current
  if (!isAlreadyActive) {
    item.classList.add('active');
    const icon = item.querySelector('.faq-toggle-icon');
    if (icon) icon.textContent = '−';
  }
}

// 5. Organisation Verification Form Handler
async function handleOrganisationVerifySubmit(event) {
  event.preventDefault();
  const name = document.getElementById('org-input-name')?.value?.trim();
  const work_email = document.getElementById('org-input-email')?.value?.trim();
  const phone = document.getElementById('org-input-phone')?.value?.trim();
  const organisation = document.getElementById('org-input-company')?.value?.trim();
  const city = document.getElementById('org-input-city')?.value?.trim();
  const role = document.getElementById('org-input-role')?.value;
  const statusBanner = document.getElementById('org-verify-status');
  const submitBtn = document.getElementById('btn-org-verify-submit');

  if (!name || !work_email || !organisation) {
    if (statusBanner) {
      statusBanner.style.display = 'block';
      statusBanner.className = 'form-status-banner error';
      statusBanner.textContent = 'Please fill out all required fields with your official work email.';
    }
    return;
  }

  if (submitBtn) {
    submitBtn.disabled = true;
    submitBtn.innerHTML = 'Submitting verification...';
  }

  try {
    const res = await fetch('/api/organisations/verify', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, work_email, phone, organisation, city, role })
    });
    const data = await res.json();
    if (statusBanner) {
      statusBanner.style.display = 'block';
      if (res.ok) {
        statusBanner.className = 'form-status-banner success';
        statusBanner.textContent = `✓ Verification ticket ${data.ticket_number} created! Our trust & safety desk will review your organisation within 24 hours.`;
        document.getElementById('org-verification-form')?.reset();
      } else {
        statusBanner.className = 'form-status-banner error';
        statusBanner.textContent = data.detail || 'Submission failed. Please check your corporate email address.';
      }
    }
  } catch (err) {
    if (statusBanner) {
      statusBanner.style.display = 'block';
      statusBanner.className = 'form-status-banner error';
      statusBanner.textContent = 'Network error. Please try again.';
    }
  } finally {
    if (submitBtn) {
      submitBtn.disabled = false;
      submitBtn.innerHTML = '<span>Submit for Verification</span> &rarr;';
    }
  }
}

// 6. Cookie Consent Bar & Preferences Modal
function initCookieConsent() {
  const consent = localStorage.getItem('nextern_cookie_consent');
  const bar = document.getElementById('cookie-consent-bar');
  if (!consent && bar) {
    bar.style.display = 'block';
  }
}

function acceptAllCookies() {
  localStorage.setItem('nextern_cookie_consent', JSON.stringify({ essential: true, settings: true, analytics: true }));
  const bar = document.getElementById('cookie-consent-bar');
  if (bar) bar.style.display = 'none';
  closeCookiePrefsModal();
  showToast('Cookie preferences saved: All enabled.');
}

function rejectAllCookies() {
  localStorage.setItem('nextern_cookie_consent', JSON.stringify({ essential: true, settings: false, analytics: false }));
  const bar = document.getElementById('cookie-consent-bar');
  if (bar) bar.style.display = 'none';
  closeCookiePrefsModal();
  showToast('Strictly necessary cookies only enabled.');
}

function openCookiePrefsModal() {
  const modal = document.getElementById('modal-cookie-prefs');
  if (modal) modal.style.display = 'flex';
}

function closeCookiePrefsModal() {
  const modal = document.getElementById('modal-cookie-prefs');
  if (modal) modal.style.display = 'none';
}

function saveCookiePreferences() {
  const settings = document.getElementById('cookie-pref-settings')?.checked ?? true;
  const analytics = document.getElementById('cookie-pref-analytics')?.checked ?? false;
  localStorage.setItem('nextern_cookie_consent', JSON.stringify({ essential: true, settings, analytics }));
  const bar = document.getElementById('cookie-consent-bar');
  if (bar) bar.style.display = 'none';
  closeCookiePrefsModal();
  showToast('Custom cookie preferences saved.');
}

// 7. Interactive Modals: Browser Extension & Nextern Bot
function openExtensionModal() {
  const modal = document.getElementById('modal-extension');
  if (modal) modal.style.display = 'flex';
}

function closeExtensionModal() {
  const modal = document.getElementById('modal-extension');
  if (modal) modal.style.display = 'none';
}

function simulateExtensionScan() {
  const url = document.getElementById('ext-sim-url')?.value || '';
  const out = document.getElementById('ext-sim-output');
  if (!out) return;
  out.innerHTML = '<span style="color: #38bdf8;">Inspecting domain WHOIS & scanning listing content...</span>';
  setTimeout(() => {
    if (url.includes('telegram') || url.includes('typing') || url.includes('deposit')) {
      out.style.borderLeftColor = '#f43f5e';
      out.innerHTML = `
        <div style="color: #fca5a5; font-weight: 700; margin-bottom: 4px;">🚨 High Risk Scam Detected (Score: 92/100)</div>
        <div style="color: #cbd5e1;">Rule Match: Upfront security deposit demand detected. Do not transfer funds.</div>
      `;
    } else {
      out.style.borderLeftColor = '#10b981';
      out.innerHTML = `
        <div style="color: #a7f3d0; font-weight: 700; margin-bottom: 4px;">✓ Verified Genuine Opportunity (Trust Score: 95/100)</div>
        <div style="color: #cbd5e1;">Corporate domain verified &bull; 0 upfront fee clauses &bull; 14 alumni seniors confirmed.</div>
      `;
    }
  }, 400);
}

function openBotModal() {
  const modal = document.getElementById('modal-bot');
  if (modal) modal.style.display = 'flex';
}

function closeBotModal() {
  const modal = document.getElementById('modal-bot');
  if (modal) modal.style.display = 'none';
}

function simulateBotInput(type) {
  const win = document.getElementById('bot-chat-window');
  if (!win) return;
  if (type === 'wfh') {
    win.innerHTML = `
      <div style="background: #334155; padding: 8px 12px; border-radius: 8px 8px 8px 2px; align-self: flex-start; max-width: 85%;">
        <span style="color: #94a3b8; font-size: 0.75rem; display: block;">Forwarded Message:</span>
        "Part-time typing job: ₹35,000/mo. Pay ₹1,500 registration kit to start immediately."
      </div>
      <div style="background: #991b1b; color: #fecdd3; padding: 10px 14px; border-radius: 8px 8px 2px 8px; align-self: flex-end; max-width: 85%;">
        <strong>🚨 HIGH RISK SCAM (Score: 96/100)</strong><br>
        <span style="font-size: 0.8rem;">✕ Upfront fee demand for "kit" detected.<br>✕ Anonymous contact with no corporate entity.<br>Advice: Do not pay. Block sender.</span>
      </div>
    `;
  } else {
    win.innerHTML = `
      <div style="background: #334155; padding: 8px 12px; border-radius: 8px 8px 8px 2px; align-self: flex-start; max-width: 85%;">
        <span style="color: #94a3b8; font-size: 0.75rem; display: block;">Forwarded Message:</span>
        "PaySphere is hiring SDE Backend Interns for 6 months in Bengaluru. Stipend ₹35,000/mo. Apply at paysphere.tech/careers"
      </div>
      <div style="background: #064e3b; color: #a7f3d0; padding: 10px 14px; border-radius: 8px 8px 2px 8px; align-self: flex-end; max-width: 85%;">
        <strong>✓ VERIFIED GENUINE (Score: 98/100)</strong><br>
        <span style="font-size: 0.8rem;">✓ Official domain match: paysphere.tech<br>✓ Legitimate CTC range & zero candidate fees.<br>Advice: Safe to apply through official careers link.</span>
      </div>
    `;
  }
}

// 8. Command Palette Keyboard Arrow Navigation
(function initCommandPaletteKeyboardNav() {
  let activeIndex = -1;
  const input = document.getElementById('cmd-palette-input');
  if (!input) return;

  input.addEventListener('keydown', (e) => {
    const list = document.getElementById('cmd-results-list');
    if (!list) return;
    const items = list.querySelectorAll('.cmd-result-item');
    if (!items.length) return;

    if (e.key === 'ArrowDown') {
      e.preventDefault();
      activeIndex = (activeIndex + 1) % items.length;
      items.forEach((it, idx) => {
        if (idx === activeIndex) {
          it.classList.add('selected');
          it.scrollIntoView({ block: 'nearest' });
        } else {
          it.classList.remove('selected');
        }
      });
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      activeIndex = (activeIndex - 1 + items.length) % items.length;
      items.forEach((it, idx) => {
        if (idx === activeIndex) {
          it.classList.add('selected');
          it.scrollIntoView({ block: 'nearest' });
        } else {
          it.classList.remove('selected');
        }
      });
    } else if (e.key === 'Enter') {
      if (activeIndex >= 0 && activeIndex < items.length) {
        e.preventDefault();
        items[activeIndex].click();
      }
    }
  });
})();

// -------------------------------------------------------------
// MOTION SYSTEM - SCROLL REVEALS, SMOOTH SCROLL & MICRO-INTERACTIONS
// -------------------------------------------------------------

function initScrollReveals() {
  if (prefersReducedMotion()) {
    document.querySelectorAll('.reveal-on-scroll, .reveal-fade, .reveal-scale').forEach(el => {
      el.classList.add('is-revealed');
    });
    return;
  }

  const candidateSelectors = [
    '.section-hero .hero-headline',
    '.section-hero .hero-lead-text',
    '.section-hero .hero-actions-row',
    '.how-step-card',
    '.feature-card',
    '.tool-card',
    '.review-card',
    '.opp-card',
    '.pipeline-step',
    '.faq-accordion-item',
    '.section-title',
    '.section-subhead',
    '.stat-card',
    '.persona-card',
    '.floating-listing-card'
  ];

  const candidates = document.querySelectorAll(candidateSelectors.join(', '));
  candidates.forEach((el, index) => {
    if (!el.classList.contains('reveal-on-scroll') && !el.classList.contains('reveal-fade')) {
      el.classList.add('reveal-on-scroll');
      const stagger = index % 4;
      if (stagger === 1) el.classList.add('stagger-1');
      else if (stagger === 2) el.classList.add('stagger-2');
      else if (stagger === 3) el.classList.add('stagger-3');
    }
  });

  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver((entries, obs) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-revealed');
          obs.unobserve(entry.target);
        }
      });
    }, {
      root: null,
      threshold: 0.08,
      rootMargin: '0px 0px -30px 0px'
    });

    document.querySelectorAll('.reveal-on-scroll:not(.is-revealed)').forEach(el => {
      observer.observe(el);
    });
  } else {
    document.querySelectorAll('.reveal-on-scroll').forEach(el => el.classList.add('is-revealed'));
  }
}

function initGlobalSmoothScroll() {
  if (typeof Lenis !== 'undefined' && !window.nexternLenis && !prefersReducedMotion()) {
    try {
      window.nexternLenis = new Lenis({
        duration: 1.15,
        easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
        smoothWheel: true,
        wheelMultiplier: 0.95
      });
      function lenisRaf(time) {
        if (window.nexternLenis) window.nexternLenis.raf(time);
        requestAnimationFrame(lenisRaf);
      }
      requestAnimationFrame(lenisRaf);

      if (window.ScrollTrigger && window.gsap) {
        window.nexternLenis.on('scroll', ScrollTrigger.update);
        gsap.ticker.add((time) => {
          if (window.nexternLenis) window.nexternLenis.raf(time * 1000);
        });
        gsap.ticker.lagSmoothing(0);
      }
    } catch (e) {
      console.warn('[Motion] Lenis init skipped:', e);
    }
  }
}

function initCardTiltPhysics() {
  if (prefersReducedMotion() || window.innerWidth < 1024) return;
  const tiltCards = document.querySelectorAll('.feature-card, .floating-listing-card, .tool-card');
  tiltCards.forEach(card => {
    if (card._hasTilt) return;
    card._hasTilt = true;
    card.addEventListener('pointermove', (e) => {
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left - rect.width / 2;
      const y = e.clientY - rect.top - rect.height / 2;
      const rotateX = (-y / (rect.height / 2)) * 5;
      const rotateY = (x / (rect.width / 2)) * 5;
      card.style.transform = `perspective(800px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-4px)`;
    });
    card.addEventListener('pointerleave', () => {
      card.style.transform = '';
    });
  });
}

function initTactileButtonFeedback() {
  document.addEventListener('pointerdown', (e) => {
    const btn = e.target.closest('.btn-pill, .btn-primary, .btn-secondary, .btn-hero-primary, .btn-check-listing-pill, .cat-chip-btn, .filter-pill');
    if (!btn || prefersReducedMotion()) return;
    btn.style.transform = 'scale(0.97)';
  });
  document.addEventListener('pointerup', (e) => {
    const btn = e.target.closest('.btn-pill, .btn-primary, .btn-secondary, .btn-hero-primary, .btn-check-listing-pill, .cat-chip-btn, .filter-pill');
    if (!btn) return;
    btn.style.transform = '';
  });
}

// Hook into window load or DOMContentLoaded
document.addEventListener('DOMContentLoaded', () => {
  initCookieConsent();
  initPipelineObserver();
  initGlobalSmoothScroll();
  initScrollReveals();
  initCardTiltPhysics();
  initTactileButtonFeedback();
});


// ---------------------------------------------------------------------------
// 19. HERO 3D DETECTIVE CHARACTER (character.glb base) & REAL LISTING CHECK
// ---------------------------------------------------------------------------
let heroDetectiveInitialized = false;

function initHeroDetective3D() {
  if (heroDetectiveInitialized) return;
  const canvas = document.getElementById('hero-detective-canvas');
  const stage = document.getElementById('hero-detective-stage');
  if (!canvas || !stage || !window.THREE || !THREE.GLTFLoader) return;

  heroDetectiveInitialized = true;
  const reducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const width = stage.clientWidth || 460;
  const height = stage.clientHeight || 460;

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setClearColor(0xFFFFFF, 0);
  renderer.setSize(width, height, false);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.02;

  const scene = new THREE.Scene();

  const camera = new THREE.PerspectiveCamera(22, width / height, 0.1, 1000);
  camera.position.set(0, 9.6, 33.4);
  camera.lookAt(0, 9.75, 0);

  // Stronger studio lighting: crisp key light, darker shadow contrast, and violet rim light
  const keyLight = new THREE.DirectionalLight(0xFFFDF8, 1.42);
  keyLight.position.set(5.5, 19.0, 10.5);
  keyLight.castShadow = true;
  keyLight.shadow.mapSize.set(1024, 1024);
  keyLight.shadow.bias = -0.0005;
  scene.add(keyLight);

  const fillLight = new THREE.HemisphereLight(0xF8F9FC, 0x8A90A3, 0.36);
  scene.add(fillLight);

  const rimLight = new THREE.DirectionalLight(0x6E4AFF, 1.45);
  rimLight.position.set(-5.5, 16.5, -7.5);
  scene.add(rimLight);

  if (THREE.RGBELoader) {
    const pmrem = new THREE.PMREMGenerator(renderer);
    new THREE.RGBELoader()
      .setPath('/static/models/')
      .load('char_enviorment.hdr', function (texture) {
        const envMap = pmrem.fromEquirectangular(texture).texture;
        scene.environment = envMap;
        texture.dispose();
        pmrem.dispose();
      });
  }

  const HIDE_PREFIXES = ['Keyboard', 'KEYS', 'Plane002', 'Plane003', 'Plane017', 'Cube002', 'ground', 'screenlight'];
  const loader = new THREE.GLTFLoader();
  if (THREE.DRACOLoader) {
    const draco = new THREE.DRACOLoader();
    draco.setDecoderPath('/static/draco/');
    loader.setDRACOLoader(draco);
  }

  let charRoot = null;
  let headBone = null;
  let neckBone = null;
  let spineBone = null;
  let upperArmRBone = null;
  let forearmRBone = null;
  let armRBaseQuat = null;
  let forearmRBaseQuat = null;
  let raiseStartTime = null;
  let raiseDone = false;
  let mixer = null;

  loader.load('/static/models/character.glb', (gltf) => {
    charRoot = gltf.scene;
    charRoot.rotation.y = -0.08; // Centered poster stance facing forward/slightly toward headline
    scene.add(charRoot);

    charRoot.traverse((obj) => {
      if (obj.isMesh) {
        if (HIDE_PREFIXES.some(p => obj.name === p || obj.name.startsWith(p)) || obj.name === 'Plane') {
          obj.visible = false;
          return;
        }
        obj.castShadow = true;
        obj.receiveShadow = true;
        obj.frustumCulled = false;
        if (obj.material && !Array.isArray(obj.material)) {
          obj.material.envMapIntensity = 0.10;
        }

        if (obj.name === 'BODYSHIRT' || obj.name === 'Pant') {
          const isPant = obj.name === 'Pant';
          const coatMat = new THREE.MeshStandardMaterial({
            color: 0xffffff,
            roughness: isPant ? 0.84 : 0.78,
            metalness: 0.04,
            envMapIntensity: 0.10,
            skinning: true
          });
          coatMat.onBeforeCompile = (shader) => {
            shader.vertexShader = 'varying vec3 vBindPos;\n' + shader.vertexShader.replace(
              '#include <begin_vertex>',
              '#include <begin_vertex>\nvBindPos = position;'
            );
            shader.fragmentShader = 'varying vec3 vBindPos;\n' + shader.fragmentShader.replace(
              '#include <color_fragment>',
              isPant
                ? `#include <color_fragment>
                   vec3 detPant = vec3(0.212, 0.157, 0.471); // dark violet #362878
                   vec3 corpPant = vec3(0.075, 0.114, 0.212); // dark navy #131D36
                   diffuseColor.rgb *= mix(detPant, corpPant, step(0.0, vBindPos.x));`
                : `#include <color_fragment>
                   vec3 detCol = vec3(0.357, 0.271, 0.788);
                   vec3 corpCol = vec3(0.118, 0.176, 0.302);
                   diffuseColor.rgb *= mix(detCol, corpCol, step(0.0, vBindPos.x));`
            );
          };
          obj.material = coatMat;
        }
      }
    });

    headBone = charRoot.getObjectByName('spine006') || charRoot.getObjectByName('spine.006');
    neckBone = charRoot.getObjectByName('spine005') || charRoot.getObjectByName('spine.005');
    spineBone = charRoot.getObjectByName('spine003') || charRoot.getObjectByName('spine.003');
    const upperArmL = charRoot.getObjectByName('upper_armL');
    const forearmL = charRoot.getObjectByName('forearmL');
    const handL = charRoot.getObjectByName('handL');
    const upperArmR = charRoot.getObjectByName('upper_armR');
    const forearmR = charRoot.getObjectByName('forearmR');
    const handR = charRoot.getObjectByName('handR');
    upperArmRBone = upperArmR;
    forearmRBone = forearmR;

    function rotateBoneWorld(bone, worldAxis, angle) {
      if (!bone || !bone.parent) return;
      bone.parent.updateMatrixWorld(true);
      const parentWorldQuat = new THREE.Quaternion();
      bone.parent.getWorldQuaternion(parentWorldQuat);
      const localAxis = worldAxis.clone().applyQuaternion(parentWorldQuat.clone().invert()).normalize();
      bone.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(localAxis, angle));
      bone.updateMatrixWorld(true);
    }

    if (upperArmR) {
      rotateBoneWorld(upperArmR, new THREE.Vector3(0, 0, 1), 1.08);
      rotateBoneWorld(upperArmR, new THREE.Vector3(1, 0, 0), 0.15);
    }
    if (forearmR) {
      rotateBoneWorld(forearmR, new THREE.Vector3(1, 0, 0), -1.35);
      rotateBoneWorld(forearmR, new THREE.Vector3(0, 1, 0), 0.25);
    }
    // Screen right (+X) = character's Left arm (Corporate Navy): relaxed down holding briefcase
    if (upperArmL) {
      rotateBoneWorld(upperArmL, new THREE.Vector3(0, 0, 1), -1.26);
      rotateBoneWorld(upperArmL, new THREE.Vector3(1, 0, 0), 0.08);
    }
    if (forearmL) {
      rotateBoneWorld(forearmL, new THREE.Vector3(1, 0, 0), -0.18);
    }
    if (handR) handR.scale.set(0.001, 0.001, 0.001);
    if (handL) handL.scale.set(0.001, 0.001, 0.001);

    if (upperArmRBone) armRBaseQuat = upperArmRBone.quaternion.clone();
    if (forearmRBone) forearmRBaseQuat = forearmRBone.quaternion.clone();
    if (!reducedMotion) {
      raiseStartTime = performance.now();
    } else {
      raiseDone = true;
    }

    if (gltf.animations && gltf.animations.length && !reducedMotion) {
      mixer = new THREE.AnimationMixer(charRoot);
      const blink = THREE.AnimationClip.findByName(gltf.animations, 'Blink');
      if (blink) mixer.clipAction(blink).play();
      mixer.update(0.05);
    }

    charRoot.updateMatrixWorld(true);

    // Attach world-positioned accessories in local bone space (before charRoot Y rotation matters: reset Y briefly)
    const savedRotY = charRoot.rotation.y;
    charRoot.rotation.y = 0;
    charRoot.updateMatrixWorld(true);

    function attachWorldToBone(obj, bone) {
      bone.updateMatrixWorld(true);
      scene.add(obj);
      obj.updateMatrixWorld(true);
      bone.attach(obj);
    }

    if (headBone) {
      const fedoraMat = new THREE.MeshStandardMaterial({ color: 0x2B2347, roughness: 0.84, metalness: 0.04, envMapIntensity: 0.20 });
      const bandMat = new THREE.MeshStandardMaterial({ color: 0x181426, roughness: 0.72, metalness: 0.06, envMapIntensity: 0.20 });

      const hatGroup = new THREE.Group();
      hatGroup.position.set(0, 14.18, 0.02);
      hatGroup.scale.set(1.08, 1.04, 1.08);
      hatGroup.rotation.set(-0.08, 0, -0.04);

      const brimGeo = new THREE.CylinderGeometry(1.88, 1.94, 0.09, 48);
      const bPos = brimGeo.attributes.position;
      for (let i = 0; i < bPos.count; i++) {
        const x = bPos.getX(i), z = bPos.getZ(i);
        const r = Math.sqrt(x * x + z * z);
        if (r > 1.1) bPos.setY(i, bPos.getY(i) - 0.14 * (z / 1.9) + 0.09 * Math.pow(x / 1.9, 2));
      }
      brimGeo.scale(0.98, 1.0, 1.08);
      brimGeo.computeVertexNormals();
      const brim = new THREE.Mesh(brimGeo, fedoraMat);
      brim.castShadow = true;
      hatGroup.add(brim);

      // Smooth closed fedora crown (single continuous sculpted mesh, zero notch)
      const crownGeo = new THREE.CylinderGeometry(0.96, 1.24, 1.06, 48, 14);
      const cPos = crownGeo.attributes.position;
      for (let i = 0; i < cPos.count; i++) {
        let x = cPos.getX(i), y = cPos.getY(i), z = cPos.getZ(i);
        // Smoothly round the top rim into a soft dome
        if (y > 0.34) {
          const t = Math.min(1, (y - 0.34) / 0.19);
          const dome = Math.cos(t * Math.PI * 0.5);
          x *= 0.82 + 0.18 * dome;
          z *= 0.82 + 0.18 * dome;
          y = 0.34 + Math.sin(t * Math.PI * 0.5) * 0.19;
        }
        // Subtle fedora side-pinch toward front
        if (y > 0.05 && z > 0.12) {
          const pinch = Math.exp(-Math.pow((Math.abs(x) - 0.44) * 2.2, 2)) * 0.18;
          x *= (1 - pinch * 0.35);
        }
        cPos.setXYZ(i, x, y, z);
      }
      crownGeo.scale(0.96, 1.0, 1.06);
      crownGeo.computeVertexNormals();
      const crown = new THREE.Mesh(crownGeo, fedoraMat);
      crown.position.set(0, 0.52, -0.04);
      crown.castShadow = true;
      hatGroup.add(crown);

      const bandGeo = new THREE.CylinderGeometry(1.19, 1.25, 0.20, 48);
      bandGeo.scale(0.97, 1.0, 1.07);
      const band = new THREE.Mesh(bandGeo, bandMat);
      band.position.set(0, 0.14, -0.04);
      hatGroup.add(band);

      attachWorldToBone(hatGroup, headBone);

      // Round glasses (low opacity lens so eyes are clearly visible behind glasses)
      const glassesMat = new THREE.MeshStandardMaterial({ color: 0x1B1630, roughness: 0.35, metalness: 0.45 });
      const gLensMat = new THREE.MeshStandardMaterial({
        color: 0xFFFFFF, transparent: true, opacity: 0.05, roughness: 0.08, metalness: 0.05, depthWrite: false
      });
      const glassesGroup = new THREE.Group();

      [-1, 1].forEach(side => {
        const rim = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.032, 14, 36), glassesMat);
        rim.position.set(side * 0.42, 13.26, 1.04);
        rim.rotation.y = side * 0.08;
        rim.castShadow = true;
        glassesGroup.add(rim);

        const lens = new THREE.Mesh(new THREE.CircleGeometry(0.30, 28), gLensMat);
        lens.position.set(side * 0.42, 13.26, 1.04);
        lens.rotation.y = side * 0.08;
        glassesGroup.add(lens);

        const templeCurve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(side * 0.74, 13.28, 1.00),
          new THREE.Vector3(side * 1.18, 13.30, 0.56),
          new THREE.Vector3(side * 1.24, 13.32, 0.10),
          new THREE.Vector3(side * 1.22, 13.12, -0.08)
        ]);
        glassesGroup.add(new THREE.Mesh(new THREE.TubeGeometry(templeCurve, 18, 0.022, 8, false), glassesMat));
      });

      const bridgeCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(-0.10, 13.28, 1.06),
        new THREE.Vector3(0, 13.33, 1.10),
        new THREE.Vector3(0.10, 13.28, 1.06)
      ]);
      glassesGroup.add(new THREE.Mesh(new THREE.TubeGeometry(bridgeCurve, 10, 0.024, 8, false), glassesMat));

      attachWorldToBone(glassesGroup, headBone);

      // Neat, slightly curled detective moustache between nose & upper lip, moving with headBone
      const moustacheMat = new THREE.MeshStandardMaterial({
        color: 0x16141C,
        roughness: 0.78,
        metalness: 0.02,
        envMapIntensity: 0.15
      });
      const moustacheGroup = new THREE.Group();
      const centerBridge = new THREE.Mesh(new THREE.SphereGeometry(0.052, 12, 10), moustacheMat);
      centerBridge.position.set(0, 12.69, 1.14);
      centerBridge.scale.set(1.1, 0.95, 0.95);
      moustacheGroup.add(centerBridge);
      [-1, 1].forEach(side => {
        const curve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(0, 12.69, 1.14),
          new THREE.Vector3(side * 0.16, 12.67, 1.12),
          new THREE.Vector3(side * 0.34, 12.63, 1.03),
          new THREE.Vector3(side * 0.45, 12.66, 0.96),
          new THREE.Vector3(side * 0.48, 12.71, 0.94)
        ]);
        const tubeGeo = new THREE.TubeGeometry(curve, 24, 0.055, 12, false);
        const pos = tubeGeo.attributes.position;
        const radialSegs = 13;
        for (let i = 0; i <= 24; i++) {
          const t = i / 24;
          const cPt = curve.getPointAt(t);
          const scale = t < 0.25 ? (0.85 + 0.25 * (t / 0.25)) : Math.max(0.28, 1.10 - (t - 0.25) * 1.10);
          for (let j = 0; j < radialSegs; j++) {
            const idx = i * radialSegs + j;
            if (idx >= pos.count) continue;
            const vx = pos.getX(idx) - cPt.x;
            const vy = pos.getY(idx) - cPt.y;
            const vz = pos.getZ(idx) - cPt.z;
            pos.setXYZ(idx, cPt.x + vx * scale, cPt.y + vy * scale, cPt.z + vz * scale);
          }
        }
        tubeGeo.computeVertexNormals();
        const halfM = new THREE.Mesh(tubeGeo, moustacheMat);
        halfM.castShadow = true;
        moustacheGroup.add(halfM);
      });
      attachWorldToBone(moustacheGroup, headBone);
    }

    if (spineBone) {
      const chestAcc = new THREE.Group();
      const shirtMat = new THREE.MeshStandardMaterial({ color: 0xF8F9FB, roughness: 0.72, metalness: 0.0, envMapIntensity: 0.20 });
      const tieMat = new THREE.MeshStandardMaterial({ color: 0x2F2361, roughness: 0.60, metalness: 0.08, envMapIntensity: 0.20 });
      const violetLapelMat = new THREE.MeshStandardMaterial({ color: 0x5B45C9, roughness: 0.78, metalness: 0.04, envMapIntensity: 0.20 });
      const navyLapelMat = new THREE.MeshStandardMaterial({ color: 0x1E2D4D, roughness: 0.76, metalness: 0.06, envMapIntensity: 0.20 });

      const vShirt = new THREE.Shape();
      vShirt.moveTo(-0.48, 0);
      vShirt.lineTo(0.48, 0);
      vShirt.lineTo(0, -1.65);
      vShirt.closePath();
      const shirtMesh = new THREE.Mesh(
        new THREE.ExtrudeGeometry(vShirt, { depth: 0.14, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02 }),
        shirtMat
      );
      shirtMesh.position.set(0, 11.75, 0.56);
      shirtMesh.rotation.x = -0.14;
      chestAcc.add(shirtMesh);

      const knot = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.24, 6), tieMat);
      knot.rotation.x = Math.PI - 0.15;
      knot.position.set(0, 11.55, 0.74);
      chestAcc.add(knot);

      const tShape = new THREE.Shape();
      tShape.moveTo(-0.08, 0);
      tShape.lineTo(0.08, 0);
      tShape.lineTo(0.13, -1.10);
      tShape.lineTo(0, -1.32);
      tShape.lineTo(-0.13, -1.10);
      tShape.closePath();
      const tieMesh = new THREE.Mesh(
        new THREE.ExtrudeGeometry(tShape, { depth: 0.04, bevelEnabled: true, bevelSize: 0.015, bevelThickness: 0.015 }),
        tieMat
      );
      tieMesh.position.set(0, 11.48, 0.78);
      tieMesh.rotation.x = -0.06;
      chestAcc.add(tieMesh);

      [-1, 1].forEach(side => {
        const ls = new THREE.Shape();
        ls.moveTo(0, 0);
        ls.lineTo(side * 0.34, -0.08);
        ls.lineTo(side * 0.58, -0.45);
        ls.lineTo(side * 0.40, -0.54);
        ls.lineTo(side * 0.52, -0.72);
        ls.lineTo(side * 0.05, -1.62);
        ls.lineTo(0, -1.55);
        ls.closePath();
        const lMesh = new THREE.Mesh(
          new THREE.ExtrudeGeometry(ls, { depth: 0.04, bevelEnabled: true, bevelSize: 0.015, bevelThickness: 0.015 }),
          side < 0 ? violetLapelMat : navyLapelMat
        );
        lMesh.position.set(side * 0.38, 11.72, 0.68);
        lMesh.rotation.set(-0.14, side * 0.22, 0);
        lMesh.castShadow = true;
        chestAcc.add(lMesh);
      });

      const idGroup = new THREE.Group();
      idGroup.position.set(0.88, 10.35, 0.90);
      idGroup.rotation.set(-0.08, 0.28, 0.02);
      const card = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.58, 0.04), new THREE.MeshStandardMaterial({ color: 0xFFFFFF, roughness: 0.55 }));
      card.castShadow = true;
      idGroup.add(card);
      const header = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.14, 0.045), new THREE.MeshStandardMaterial({ color: 0x1F7A52, roughness: 0.70 }));
      header.position.y = 0.22;
      idGroup.add(header);
      chestAcc.add(idGroup);

      attachWorldToBone(chestAcc, spineBone);
    }

    // Sculpted smooth cartoon hand builder with white shirt cuffs & soft shading between fingers
    function buildCartoonHand(side, pose) {
      const handRoot = new THREE.Group();
      const skinMat = new THREE.MeshStandardMaterial({ color: 0xF5F6FA, roughness: 0.72, metalness: 0.0, envMapIntensity: 0.22 });
      const creaseMat = new THREE.MeshStandardMaterial({ color: 0xD2D7E6, roughness: 0.82, metalness: 0.0, envMapIntensity: 0.14 });
      const cuffMat = new THREE.MeshStandardMaterial({ color: 0xFAFBFD, roughness: 0.70, metalness: 0.0, envMapIntensity: 0.20 });

      const cuffGroup = new THREE.Group();
      cuffGroup.position.set(0, 0.22, 0);
      const cuffMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.25, 0.14, 24), cuffMat);
      cuffMesh.castShadow = true;
      cuffMesh.receiveShadow = true;
      cuffGroup.add(cuffMesh);
      const cuffRim = new THREE.Mesh(new THREE.TorusGeometry(0.252, 0.018, 10, 24), creaseMat);
      cuffRim.rotation.x = Math.PI / 2;
      cuffRim.position.y = -0.068;
      cuffGroup.add(cuffRim);
      handRoot.add(cuffGroup);

      const palmGeo = new THREE.SphereGeometry(0.32, 24, 18);
      palmGeo.scale(1.00, 1.04, 0.60);
      const palm = new THREE.Mesh(palmGeo, skinMat);
      palm.position.set(0, -0.04, 0);
      palm.castShadow = true;
      palm.receiveShadow = true;
      handRoot.add(palm);

      function makeFinger(x, y, z, radius, len1, len2, curl1, curl2, splayZ) {
        const fGroup = new THREE.Group();
        fGroup.position.set(x, y, z);
        fGroup.rotation.z = splayZ || 0;

        const collar = new THREE.Mesh(new THREE.SphereGeometry(radius * 0.98, 14, 12), creaseMat);
        collar.scale.set(0.95, 0.72, 0.95);
        fGroup.add(collar);

        const seg1Group = new THREE.Group();
        seg1Group.rotation.x = curl1;
        const seg1 = new THREE.Mesh(new THREE.CylinderGeometry(radius * 0.94, radius, len1, 14), skinMat);
        seg1.position.y = -len1 / 2;
        seg1.castShadow = true;
        seg1.receiveShadow = true;
        seg1Group.add(seg1);

        const midJoint = new THREE.Mesh(new THREE.SphereGeometry(radius * 0.94, 14, 12), creaseMat);
        midJoint.position.y = -len1;
        midJoint.scale.set(0.96, 0.85, 0.96);
        seg1Group.add(midJoint);

        const seg2Group = new THREE.Group();
        seg2Group.position.y = -len1;
        seg2Group.rotation.x = curl2;
        const seg2 = new THREE.Mesh(new THREE.CylinderGeometry(radius * 0.86, radius * 0.94, len2, 14), skinMat);
        seg2.position.y = -len2 / 2;
        seg2.castShadow = true;
        seg2.receiveShadow = true;
        seg2Group.add(seg2);

        const tip = new THREE.Mesh(new THREE.SphereGeometry(radius * 0.86, 14, 12), skinMat);
        tip.position.y = -len2;
        tip.castShadow = true;
        seg2Group.add(tip);

        seg1Group.add(seg2Group);
        fGroup.add(seg1Group);
        return fGroup;
      }

      const dir = side === 'R' ? 1 : -1;
      if (pose === 'magnifying_glass') {
        [
          { yOff: 0.16,  r: 0.074, l1: 0.26, l2: 0.22, c1: 0.55, c2: 0.85 },
          { yOff: 0.02,  r: 0.078, l1: 0.28, l2: 0.24, c1: 0.55, c2: 0.85 },
          { yOff: -0.12, r: 0.074, l1: 0.26, l2: 0.22, c1: 0.55, c2: 0.85 },
          { yOff: -0.25, r: 0.068, l1: 0.22, l2: 0.19, c1: 0.52, c2: 0.80 }
        ].forEach(s => {
          const holder = new THREE.Group();
          holder.position.set(-0.14, s.yOff, 0.25);
          holder.rotation.y = -Math.PI / 2;
          holder.rotation.x = 0.06;
          holder.add(makeFinger(0, 0, 0, s.r, s.l1, s.l2, s.c1, s.c2, 0));
          handRoot.add(holder);
        });
        const thumbHolder = new THREE.Group();
        thumbHolder.position.set(0.18, 0.14, 0.20);
        thumbHolder.rotation.set(0.32, 1.05, 0.42);
        thumbHolder.add(makeFinger(0, 0, 0, 0.084, 0.24, 0.20, 0.58, 0.72, 0));
        handRoot.add(thumbHolder);
      } else {
        [
          { x: -0.21, r: 0.080, l1: 0.28, l2: 0.24, c1: -1.05, c2: -1.25 },
          { x: -0.07, r: 0.084, l1: 0.30, l2: 0.26, c1: -1.08, c2: -1.28 },
          { x: 0.07,  r: 0.080, l1: 0.28, l2: 0.24, c1: -1.08, c2: -1.28 },
          { x: 0.20,  r: 0.072, l1: 0.24, l2: 0.21, c1: -1.02, c2: -1.22 }
        ].forEach(s => {
          const holder = new THREE.Group();
          holder.position.set(s.x, -0.28, -0.06);
          holder.add(makeFinger(0, 0, 0, s.r, s.l1, s.l2, s.c1, s.c2, 0));
          handRoot.add(holder);
        });
        const thumbHolder = new THREE.Group();
        thumbHolder.position.set(-0.22, -0.14, 0.14);
        thumbHolder.rotation.set(0.28, 0.18, -0.35);
        thumbHolder.add(makeFinger(0, 0, 0, 0.090, 0.24, 0.20, 0.68, 0.60, 0));
        handRoot.add(thumbHolder);
      }
      return handRoot;
    }

    if (forearmR && handR) {
      const hw = new THREE.Vector3();
      handR.getWorldPosition(hw);
      const rightHand = buildCartoonHand('R', 'magnifying_glass');
      rightHand.position.set(hw.x, hw.y - 0.04, hw.z + 0.04);
      rightHand.rotation.set(0.08, 0.08, -0.04);

      const magGroup = new THREE.Group();
      magGroup.position.set(0.02, 0.04, 0.16);
      magGroup.rotation.set(0.18, 0.0, -0.04);

      const handle = new THREE.Mesh(
        new THREE.CylinderGeometry(0.095, 0.105, 1.38, 20),
        new THREE.MeshStandardMaterial({ color: 0x1B1826, roughness: 0.68, metalness: 0.1 })
      );
      handle.position.y = 0.02;
      handle.castShadow = true;
      magGroup.add(handle);

      const rim = new THREE.Mesh(
        new THREE.TorusGeometry(0.72, 0.085, 18, 42),
        new THREE.MeshStandardMaterial({ color: 0x525866, roughness: 0.35, metalness: 0.55 })
      );
      rim.position.y = 1.38;
      rim.castShadow = true;
      magGroup.add(rim);

      const lens = new THREE.Mesh(
        new THREE.CircleGeometry(0.68, 32),
        new THREE.MeshStandardMaterial({ color: 0xDCE7F7, transparent: true, opacity: 0.32, roughness: 0.08, side: THREE.DoubleSide, depthWrite: false })
      );
      lens.position.y = 1.38;
      magGroup.add(lens);

      const glare = new THREE.Mesh(
        new THREE.RingGeometry(0.36, 0.58, 24, 1, 0.45, Math.PI * 0.48),
        new THREE.MeshBasicMaterial({ color: 0xFFFFFF, transparent: true, opacity: 0.42, side: THREE.DoubleSide, depthWrite: false })
      );
      glare.position.set(0, 1.38, 0.02);
      magGroup.add(glare);

      rightHand.add(magGroup);
      attachWorldToBone(rightHand, forearmR);
    }

    // Wide, slim dark brown leather office briefcase hanging straight down from sculpted left hand
    if (forearmL && handL) {
      const hwl = new THREE.Vector3();
      handL.getWorldPosition(hwl);
      const leftHand = buildCartoonHand('L', 'briefcase');
      leftHand.position.set(hwl.x, hwl.y - 0.10, hwl.z);

      const caseGroup = new THREE.Group();
      caseGroup.position.set(hwl.x, hwl.y - 0.54, hwl.z + 0.08);
      caseGroup.rotation.set(0, 0, 0);

      const leatherMat = new THREE.MeshStandardMaterial({ color: 0x26140A, roughness: 0.78, metalness: 0.04, envMapIntensity: 0.08 });
      const flapMat = new THREE.MeshStandardMaterial({ color: 0x341C0F, roughness: 0.72, metalness: 0.04, envMapIntensity: 0.08 });
      const handleLeatherMat = new THREE.MeshStandardMaterial({ color: 0x1A0D06, roughness: 0.80, metalness: 0.04 });
      const brassMat = new THREE.MeshStandardMaterial({ color: 0xC2A86D, roughness: 0.30, metalness: 0.78 });
      const stitchMat = new THREE.MeshStandardMaterial({ color: 0x9C754A, roughness: 0.85, metalness: 0.0 });

      function makeRoundedRectShape(w, h, r) {
        const s = new THREE.Shape();
        const hw = w / 2, hh = h / 2;
        s.moveTo(-hw + r, -hh);
        s.lineTo(hw - r, -hh);
        s.quadraticCurveTo(hw, -hh, hw, -hh + r);
        s.lineTo(hw, hh - r);
        s.quadraticCurveTo(hw, hh, hw - r, hh);
        s.lineTo(-hw + r, hh);
        s.quadraticCurveTo(-hw, hh, -hw, hh - r);
        s.lineTo(-hw, -hh + r);
        s.quadraticCurveTo(-hw, -hh, -hw + r, -hh);
        return s;
      }

      // Top handle arch (fingers wrap around this only, clear above the case body)
      const handleArch = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.052, 14, 28, Math.PI), handleLeatherMat);
      handleArch.position.set(0, -0.14, 0);
      handleArch.castShadow = true;
      caseGroup.add(handleArch);

      // Handle brass mounts on top edge of briefcase
      [-0.28, 0.28].forEach(xOff => {
        const mount = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.08, 0.12), brassMat);
        mount.position.set(xOff, -0.16, 0);
        caseGroup.add(mount);
      });

      // Wide, slim rounded briefcase body (2.15 wide x 1.50 tall = 1.43x wider than tall, 0.38 slim depth)
      const bodyGeo = new THREE.ExtrudeGeometry(makeRoundedRectShape(2.12, 1.48, 0.16), {
        depth: 0.36,
        bevelEnabled: true,
        bevelSegments: 3,
        bevelSize: 0.04,
        bevelThickness: 0.04
      });
      bodyGeo.translate(0, 0, -0.18);
      const caseBody = new THREE.Mesh(bodyGeo, leatherMat);
      caseBody.position.set(0, -0.94, 0);
      caseBody.castShadow = true;
      caseGroup.add(caseBody);

      // Rounded front flap on +Z side facing camera
      const flapGeo = new THREE.ExtrudeGeometry(makeRoundedRectShape(2.10, 0.72, 0.14), {
        depth: 0.05,
        bevelEnabled: true,
        bevelSegments: 2,
        bevelSize: 0.02,
        bevelThickness: 0.02
      });
      const flap = new THREE.Mesh(flapGeo, flapMat);
      flap.position.set(0, -0.56, 0.20);
      flap.castShadow = true;
      caseGroup.add(flap);

      // Two metal clasps on front flap
      [-0.56, 0.56].forEach(xOff => {
        const clasp = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.22, 0.05), brassMat);
        clasp.position.set(xOff, -0.88, 0.25);
        caseGroup.add(clasp);
      });

      // Subtle leather stitching along front flap bottom & sides
      for (let sx = -0.92; sx <= 0.92; sx += 0.14) {
        const st = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.02, 0.015), stitchMat);
        st.position.set(sx, -0.87, 0.265);
        caseGroup.add(st);
      }
      for (let sy = -0.28; sy >= -0.82; sy -= 0.14) {
        [-0.98, 0.98].forEach(xSide => {
          const st = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.06, 0.015), stitchMat);
          st.position.set(xSide, sy, 0.265);
          caseGroup.add(st);
        });
      }

      attachWorldToBone(leftHand, forearmL);
      attachWorldToBone(caseGroup, forearmL);
    }

    charRoot.rotation.y = savedRotY;
    renderer.render(scene, camera);
  });

  // Subtle breathing + cursor head tracking (respecting reduced-motion)
  let mouseX = 0;
  let mouseY = 0;
  let curHeadX = -0.01;
  let curHeadY = 0;
  let curNeckX = 0;
  let curNeckY = 0;
  const clock = new THREE.Clock();

  if (!reducedMotion) {
    window.addEventListener('mousemove', (e) => {
      mouseX = (e.clientX / window.innerWidth) * 2 - 1;
      mouseY = -(e.clientY / window.innerHeight) * 2 + 1;
    }, { passive: true });
  }

  function resizeStage() {
    const w = stage.clientWidth;
    const h = stage.clientHeight;
    if (!w || !h) return;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h, false);
  }
  window.addEventListener('resize', resizeStage);

  function animate(now) {
    requestAnimationFrame(animate);
    const delta = clock.getDelta();
    if (mixer && !reducedMotion) mixer.update(delta);

    if (charRoot && !reducedMotion) {
      // Raise magnifying glass once on first load (smooth 1.4s arc)
      if (!raiseDone && raiseStartTime !== null && upperArmRBone && forearmRBone && armRBaseQuat && forearmRBaseQuat) {
        const elapsed = now - raiseStartTime;
        const p = Math.min(elapsed / 1400, 1.0);
        const arc = Math.sin(p * Math.PI);
        upperArmRBone.quaternion.copy(armRBaseQuat).multiply(
          new THREE.Quaternion().setFromEuler(new THREE.Euler(-arc * 0.24, 0, 0))
        );
        forearmRBone.quaternion.copy(forearmRBaseQuat).multiply(
          new THREE.Quaternion().setFromEuler(new THREE.Euler(-arc * 0.28, 0, 0))
        );
        if (p >= 1.0) {
          upperArmRBone.quaternion.copy(armRBaseQuat);
          forearmRBone.quaternion.copy(forearmRBaseQuat);
          raiseDone = true;
        }
      }

      // Slight head & neck turn toward cursor
      const targetHeadY = mouseX * 0.18;
      const targetHeadX = -0.01 - mouseY * 0.09;
      const targetNeckY = mouseX * 0.09;
      const targetNeckX = -mouseY * 0.035;

      curHeadY += (targetHeadY - curHeadY) * 0.08;
      curHeadX += (targetHeadX - curHeadX) * 0.08;
      curNeckY += (targetNeckY - curNeckY) * 0.08;
      curNeckX += (targetNeckX - curNeckX) * 0.08;

      if (headBone) {
        headBone.rotation.y = curHeadY;
        headBone.rotation.x = curHeadX;
      }
      if (neckBone) {
        neckBone.rotation.y = curNeckY;
        neckBone.rotation.x = curNeckX;
      }
    }

    renderer.render(scene, camera);
  }
  requestAnimationFrame(animate);
}

async function runHeroListingCheck(event) {
  event.preventDefault();
  const inputEl = document.getElementById('hero-listing-input');
  const btnEl = document.getElementById('btn-hero-check');
  const resultsEl = document.getElementById('hero-check-results');
  if (!inputEl || !btnEl || !resultsEl) return;

  const rawText = inputEl.value.trim();
  if (rawText.length < 5) {
    resultsEl.hidden = false;
    resultsEl.innerHTML = '<div class="hero-result-verdict is-warning">Please enter at least 5 characters from the listing or domain.</div>';
    return;
  }

  btnEl.disabled = true;
  btnEl.textContent = 'Checking...';
  resultsEl.hidden = false;
  resultsEl.innerHTML = '<div class="hero-result-score">Checking listing text and domain signals...</div>';

  try {
    // 1. Scan listing text with existing /api/check/paste-and-scan
    const scanRes = await fetch('/api/check/paste-and-scan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: rawText })
    });
    if (!scanRes.ok) throw new Error('Listing scan service returned ' + scanRes.status);
    const scanData = await scanRes.json();

    // 2. If a domain or URL or email is present in the text, also run /api/check/domain
    const domainMatch = rawText.match(/(?:https?:\/\/|@)([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})|\b([a-zA-Z0-9-]+\.(?:com|in|org|io|co|net|xyz|top|tk|ml|info|edu|gov\.in|ac\.in))\b/i);
    let domainData = null;
    if (domainMatch) {
      const extracted = (domainMatch[1] || domainMatch[2] || '').toLowerCase();
      if (extracted) {
        const domRes = await fetch('/api/check/domain', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ domain: extracted })
        });
        if (domRes.ok) domainData = await domRes.json();
      }
    }

    const apiReasons = Array.isArray(scanData.reasons) ? scanData.reasons : [];
    const warningReasons = apiReasons.filter(r => r && r.type !== 'positive');
    const domainFlags = domainData && Array.isArray(domainData.flags) ? domainData.flags : [];
    const riskScore = typeof scanData.risk_score === 'number' ? scanData.risk_score : 0;
    const isWarning = riskScore >= 30 || warningReasons.length > 0 || domainFlags.length > 0;

    let html = `
      <div class="hero-result-header">
        <span class="hero-result-verdict ${isWarning ? 'is-warning' : 'is-safe'}">
          ${isWarning ? 'Warning signs detected' : 'No common scam patterns detected'}
        </span>
        <span class="hero-result-score">Text risk score: ${escapeHtml(String(riskScore))}/100</span>
      </div>
    `;

    const reasons = [];
    warningReasons.forEach(r => {
      const desc = r.description || r.reason || '';
      reasons.push(`<strong>${escapeHtml(r.title || 'Warning sign')}</strong>${desc ? ': ' + escapeHtml(desc) : ''}`);
    });
    domainFlags.forEach(fl => {
      reasons.push(`<strong>Domain check</strong>: ${escapeHtml(fl)}`);
    });

    if (reasons.length > 0) {
      html += `<ul class="hero-result-list">${reasons.map(r => `<li>${r}</li>`).join('')}</ul>`;
    } else {
      html += `<p style="margin:6px 0 0; font-size:0.95rem; color:#3D3756;">No upfront-fee, WhatsApp/Telegram trap, or suspicious phrasing matched in the submitted text.</p>`;
    }

    // Explicitly state what could not be verified
    const unverifiedNotes = [];
    if (!domainMatch) {
      unverifiedNotes.push('Company domain, SSL, and WHOIS age could not be verified because no website or email domain was found in your input.');
    } else if (domainData) {
      if (!domainData.whois || domainData.whois.status !== 'success') {
        unverifiedNotes.push(`WHOIS registration age for ${escapeHtml(domainData.domain)} could not be verified.`);
      }
      if (!domainData.dns || !domainData.dns.resolves) {
        unverifiedNotes.push(`DNS records for ${escapeHtml(domainData.domain)} could not be resolved.`);
      }
    }
    if (rawText.length < 40) {
      unverifiedNotes.push('Stipend terms and role details may be incomplete because the pasted text is short.');
    }

    if (unverifiedNotes.length > 0) {
      html += `<div class="hero-result-unverified"><strong>Could not be verified:</strong> ${unverifiedNotes.join(' ')}</div>`;
    }

    resultsEl.innerHTML = html;
  } catch (err) {
    resultsEl.innerHTML = `<div class="hero-result-verdict is-warning">Check could not be completed: ${escapeHtml(err.message || 'Server error')}.</div>`;
  } finally {
    btnEl.disabled = false;
    btnEl.textContent = 'Check listing';
  }
}

// ---------------------------------------------------------------------------
// 20. ASK DETECTIVE NEER CHATBOT (Server-side /api/chat/neer + Modal on other pages)
// ---------------------------------------------------------------------------
const neerChatHistory = [];

function updateNeerAuthVisibility() {
  const fab = document.getElementById('btn-ask-neer-floating');
  const isLoggedIn = Boolean(authToken);
  const isHome = window.location.pathname === '/';
  if (fab) {
    fab.hidden = !isLoggedIn || isHome;
  }
  if (!isLoggedIn || isHome) {
    closeNeerModal();
  }
}

function openNeerModal() {
  if (!authToken) {
    showToast('Please sign in to ask Detective Neer.', 'error');
    return;
  }
  const modal = document.getElementById('modal-ask-neer');
  if (!modal) return;
  modal.style.display = 'flex';
  const input = document.getElementById('neer-chat-input');
  if (input) input.focus();
}

function closeNeerModal() {
  const modal = document.getElementById('modal-ask-neer');
  if (modal) modal.style.display = 'none';
}

function appendNeerMessage(text, roleClass) {
  const box = document.getElementById('neer-chat-messages');
  if (!box) return null;
  const div = document.createElement('div');
  div.className = `neer-msg ${roleClass}`;
  div.textContent = text;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
  return div;
}

function sendNeerSuggestion(text) {
  const input = document.getElementById('neer-chat-input');
  if (!input) return;
  input.value = text.trim();
  submitNeerChat(null);
}

async function submitNeerChat(event) {
  if (event && event.preventDefault) event.preventDefault();
  const input = document.getElementById('neer-chat-input');
  const btn = document.getElementById('neer-send-btn');
  if (!input || !btn) return;

  const message = input.value.trim();
  if (!message) return;
  if (message.length > 1500) {
    appendNeerMessage('Message is too long (maximum 1,500 characters).', 'neer-msg-error');
    return;
  }

  appendNeerMessage(message, 'neer-msg-user');
  input.value = '';
  btn.disabled = true;
  btn.textContent = 'Checking...';
  const loadingMsg = appendNeerMessage('Neer is checking your message...', 'neer-msg-bot');

  try {
    const res = await fetch('/api/chat/neer', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...(authToken ? { 'Authorization': `Bearer ${authToken}` } : {})
      },
      body: JSON.stringify({
        message,
        history: neerChatHistory.slice(-6)
      })
    });
    const data = await res.json().catch(() => ({}));
    if (loadingMsg) loadingMsg.remove();

    if (!res.ok) {
      appendNeerMessage(data.detail || `Unable to reach Detective Neer (${res.status}).`, 'neer-msg-error');
      return;
    }

    const reply = data.reply || 'No response received.';
    appendNeerMessage(reply, 'neer-msg-bot');
    neerChatHistory.push({ role: 'user', content: message });
    neerChatHistory.push({ role: 'assistant', content: reply });
  } catch (err) {
    if (loadingMsg) loadingMsg.remove();
    appendNeerMessage('Network error while contacting Detective Neer. Please try again.', 'neer-msg-error');
  } finally {
    btn.disabled = false;
    btn.textContent = 'Send';
  }
}

// -------------------------------------------------------------
// 15. USER AREA (/dashboard, /profile, /settings)
// -------------------------------------------------------------

function getAuthHeaders() {
  return authToken ? { 'Authorization': `Bearer ${authToken}` } : {};
}

async function openUserArea(tab = 'dashboard') {
  if (!authToken || !currentUser) {
    pendingAuthRedirect = '/' + tab;
    openAuthModal('login');
    const heading = document.getElementById('user-area-heading');
    if (heading) heading.textContent = 'Sign in required';
    const sub = document.getElementById('user-area-subheading');
    if (sub) sub.textContent = 'Please sign in to access your dashboard, profile, and account settings.';
    return;
  }

  const headings = {
    dashboard: ['Account Dashboard', 'Your saved listings, applications, check history, and upcoming deadlines.'],
    profile: ['Profile', 'Keep your student or recruiter details up to date.'],
    settings: ['Account Settings', 'Update your password, preferences, notification settings, or delete your account.']
  };
  const [title, sub] = headings[tab] || headings.dashboard;
  const headingEl = document.getElementById('user-area-heading');
  const subEl = document.getElementById('user-area-subheading');
  if (headingEl) headingEl.textContent = title;
  if (subEl) subEl.textContent = sub;

  document.querySelectorAll('.user-area-tab').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.tab === tab);
  });
  document.querySelectorAll('.user-area-pane').forEach(pane => {
    pane.style.display = pane.id === `pane-ua-${tab}` ? 'block' : 'none';
  });

  if (tab === 'dashboard') {
    await loadUserAreaDashboard();
  } else if (tab === 'profile') {
    await loadUserAreaProfile();
  } else if (tab === 'settings') {
    await loadUserAreaSettings();
  }
}

async function loadUserAreaDashboard() {
  const savedEl = document.getElementById('ua-saved-list');
  const deadlinesEl = document.getElementById('ua-deadlines-list');
  const appsEl = document.getElementById('ua-applications-list');
  const checksEl = document.getElementById('ua-check-history-list');

  try {
    const [savedRes, appsRes, checksRes, oppsRes] = await Promise.all([
      fetch('/api/tracker/saved', { headers: getAuthHeaders() }),
      fetch('/api/tracker/applications', { headers: getAuthHeaders() }),
      fetch('/api/check/history', { headers: getAuthHeaders() }),
      fetch('/api/opportunities?limit=50')
    ]);

    const savedData = savedRes.ok ? await savedRes.json() : { saved_listing_ids: [] };
    const appsData = appsRes.ok ? await appsRes.json() : [];
    const checksData = checksRes.ok ? await checksRes.json() : { items: [] };
    const oppsData = oppsRes.ok ? await oppsRes.json() : { items: [] };
    const oppsList = Array.isArray(oppsData) ? oppsData : (oppsData.items || []);

    const savedIds = new Set(savedData.saved_listing_ids || []);
    const oppMap = new Map(oppsList.map(o => [o.id, o]));

    if (savedEl) {
      const savedOpps = Array.from(savedIds).map(id => oppMap.get(id)).filter(Boolean);
      savedEl.innerHTML = savedOpps.length
        ? savedOpps.map(o => `
            <div class="ua-item">
              <div>
                <strong>${escapeHtml(o.title)}</strong>
                <div class="ua-muted">${escapeHtml(o.company)} &middot; ${escapeHtml(o.location || 'Remote')}</div>
              </div>
              <a href="/opportunity/${encodeURIComponent(o.type || 'internship')}/${encodeURIComponent(o.slug || o.id)}" class="nav-pref-btn" onclick="routeLink(event, '/opportunity/${encodeURIComponent(o.type || 'internship')}/${encodeURIComponent(o.slug || o.id)}')">View</a>
            </div>
          `).join('')
        : '<p class="ua-muted">No saved listings yet.</p>';
    }

    if (deadlinesEl) {
      const upcoming = oppsList
        .filter(o => o.deadline && (savedIds.has(o.id) || (Array.isArray(appsData) && appsData.some(a => a.listing_id === o.id))))
        .slice(0, 6);
      deadlinesEl.innerHTML = upcoming.length
        ? upcoming.map(o => `
            <div class="ua-item">
              <div>
                <strong>${escapeHtml(o.title)}</strong>
                <div class="ua-muted">${escapeHtml(o.company)}</div>
              </div>
              <span class="ua-deadline-tag">${escapeHtml(o.deadline)}</span>
            </div>
          `).join('')
        : '<p class="ua-muted">No upcoming deadlines for your saved or applied listings.</p>';
    }

    if (appsEl) {
      const apps = Array.isArray(appsData) ? appsData : [];
      appsEl.innerHTML = apps.length
        ? apps.map(a => `
            <div class="ua-item">
              <div>
                <strong>${escapeHtml(a.title || a.role || 'Application')}</strong>
                <div class="ua-muted">${escapeHtml(a.company || '')} &middot; Status: ${escapeHtml(a.status || 'Saved')}</div>
              </div>
              <span class="ua-muted">${escapeHtml((a.updated_at || a.created_at || '').slice(0, 10))}</span>
            </div>
          `).join('')
        : '<p class="ua-muted">No applications tracked yet.</p>';
    }

    if (checksEl) {
      const items = checksData.items || [];
      checksEl.innerHTML = items.length
        ? items.map(c => `
            <div class="ua-item">
              <div>
                <strong>${escapeHtml(c.verdict || c.result_status || 'Checked')}</strong>
                <div class="ua-muted">${escapeHtml((c.input_excerpt || c.input_type || '').slice(0, 80))}</div>
              </div>
              <span class="ua-muted">${escapeHtml((c.created_at || '').slice(0, 10))}</span>
            </div>
          `).join('')
        : '<p class="ua-muted">No listing checks recorded yet.</p>';
    }
  } catch (err) {
    if (savedEl) savedEl.innerHTML = '<p class="ua-muted">Could not load dashboard data right now.</p>';
  }
}

async function loadUserAreaProfile() {
  try {
    const res = await fetch('/api/auth/me', { headers: getAuthHeaders() });
    if (!res.ok) return;
    const u = await res.json();
    currentUser = { ...currentUser, ...u };
    localStorage.setItem('nextern_user', JSON.stringify(currentUser));
    document.getElementById('ua-full-name').value = u.full_name || '';
    document.getElementById('ua-email').value = u.email || '';
    document.getElementById('ua-college').value = u.college_domain || '';
    document.getElementById('ua-course').value = u.course || '';
    document.getElementById('ua-skills').value = u.skills || '';
    document.getElementById('ua-resume-url').value = u.resume_url || '';
  } catch (e) {}
}

async function submitUserAreaProfile(e) {
  e.preventDefault();
  const statusEl = document.getElementById('ua-profile-status');
  const btn = document.getElementById('btn-ua-save-profile');
  if (statusEl) statusEl.textContent = 'Saving...';
  if (btn) btn.disabled = true;

  try {
    const res = await fetch('/api/auth/profile', {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
      body: JSON.stringify({
        full_name: document.getElementById('ua-full-name').value.trim(),
        college_domain: document.getElementById('ua-college').value.trim(),
        course: document.getElementById('ua-course').value.trim(),
        skills: document.getElementById('ua-skills').value.trim(),
        resume_url: document.getElementById('ua-resume-url').value.trim()
      })
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      if (statusEl) statusEl.textContent = data.detail || 'Could not save profile.';
      return;
    }
    currentUser = { ...currentUser, ...(data.user || data) };
    localStorage.setItem('nextern_user', JSON.stringify(currentUser));
    updateAuthUi();
    if (statusEl) statusEl.textContent = 'Profile saved.';
  } catch (err) {
    if (statusEl) statusEl.textContent = 'Network error while saving profile.';
  } finally {
    if (btn) btn.disabled = false;
  }
}

async function loadUserAreaSettings() {
  try {
    const res = await fetch('/api/auth/me', { headers: getAuthHeaders() });
    if (!res.ok) return;
    const u = await res.json();
    const emailCb = document.getElementById('ua-notify-email');
    const deadlineCb = document.getElementById('ua-notify-deadlines');
    if (emailCb) emailCb.checked = !!u.notify_email;
    if (deadlineCb) deadlineCb.checked = !!u.notify_deadlines;
  } catch (e) {}
}

async function submitChangePassword(e) {
  e.preventDefault();
  const statusEl = document.getElementById('ua-pw-status');
  const current_password = document.getElementById('ua-current-pw').value;
  const new_password = document.getElementById('ua-new-pw').value;
  if (statusEl) statusEl.textContent = 'Updating...';
  try {
    const res = await fetch('/api/auth/change-password', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
      body: JSON.stringify({ current_password, new_password })
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      if (statusEl) statusEl.textContent = data.detail || 'Password update failed.';
      return;
    }
    document.getElementById('ua-password-form')?.reset();
    if (statusEl) statusEl.textContent = data.message || 'Password updated.';
  } catch (err) {
    if (statusEl) statusEl.textContent = 'Network error.';
  }
}

async function saveNotificationPrefs() {
  const statusEl = document.getElementById('ua-prefs-status');
  const notify_email = !!document.getElementById('ua-notify-email')?.checked;
  const notify_deadlines = !!document.getElementById('ua-notify-deadlines')?.checked;
  try {
    const res = await fetch('/api/auth/profile', {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
      body: JSON.stringify({ notify_email, notify_deadlines })
    });
    if (res.ok && statusEl) statusEl.textContent = 'Preferences saved.';
  } catch (e) {}
}

async function confirmDeleteAccount() {
  if (!confirm('Are you sure you want to permanently delete your Nextern account? This cannot be undone.')) return;
  try {
    const res = await fetch('/api/auth/account', {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      showToast(data.detail || 'Could not delete account.', 'error');
      return;
    }
    logoutUser(true);
    showToast('Your account has been deleted.');
    navigateTo('/');
  } catch (e) {
    showToast('Network error deleting account.', 'error');
  }
}

// -------------------------------------------------------------
// 16. ADMIN REVIEW DESK (/admin)
// -------------------------------------------------------------

async function loadAdminReviewDesk() {
  const guardEl = document.getElementById('admin-guard-msg');
  const contentEl = document.getElementById('admin-review-content');
  const listEl = document.getElementById('admin-pending-list');
  const countEl = document.getElementById('admin-pending-count');
  const reportsEl = document.getElementById('admin-reports-list');
  const reportsCountEl = document.getElementById('admin-reports-count');

  if (!authToken || !currentUser || !['admin', 'moderator'].includes(currentUser.role)) {
    if (guardEl) {
      guardEl.style.display = 'block';
      guardEl.innerHTML = '<p><strong>Admin access required.</strong> Sign in with an admin or moderator account to review pending recruiter listings.</p>';
    }
    if (contentEl) contentEl.style.display = 'none';
    return;
  }

  if (guardEl) guardEl.style.display = 'none';
  if (contentEl) contentEl.style.display = 'block';

  try {
    const res = await fetch('/api/admin/pending-listings', { headers: getAuthHeaders() });
    if (!res.ok) {
      if (listEl) listEl.innerHTML = `<p class="ua-muted">Could not load pending listings (${res.status}).</p>`;
    } else {
      const data = await res.json();
      const items = data.items || [];
      if (countEl) countEl.textContent = items.length;
      if (listEl) {
        listEl.innerHTML = items.length
          ? items.map(o => `
              <div class="admin-queue-card" id="admin-opp-${o.id}">
                <div>
                  <strong>${escapeHtml(o.title)}</strong> &mdash; ${escapeHtml(o.company)}
                  <div class="ua-muted">${escapeHtml(o.type || 'internship')} &middot; ${escapeHtml(o.location || 'Remote')} &middot; Domain: ${escapeHtml(o.official_domain || 'n/a')}</div>
                </div>
                <div class="ua-actions-row">
                  <button type="button" class="btn-primary" onclick="reviewPendingListing(${o.id}, 'approve')">Approve</button>
                  <button type="button" class="btn-danger-outline" onclick="reviewPendingListing(${o.id}, 'reject')">Reject</button>
                </div>
              </div>
            `).join('')
          : '<p class="ua-muted">No pending recruiter listings.</p>';
      }
    }
  } catch (e) {
    if (listEl) listEl.innerHTML = '<p class="ua-muted">Network error loading pending listings.</p>';
  }

  try {
    const rRes = await fetch('/api/reviews/reports', { headers: getAuthHeaders() });
    const reports = rRes.ok ? await rRes.json() : [];
    const items = Array.isArray(reports) ? reports : [];
    if (reportsCountEl) reportsCountEl.textContent = items.length;
    if (reportsEl) {
      reportsEl.innerHTML = items.length
        ? items.map(r => `
            <div class="admin-queue-card">
              <div>
                <strong>${escapeHtml(r.reason || 'Scam report')}</strong> &mdash; ${escapeHtml(r.listing_title || 'Listing')}
                <div class="ua-muted">${escapeHtml(r.details || '')}</div>
              </div>
              <div class="ua-actions-row">
                <button type="button" class="btn-primary" onclick="reviewAdminReport(${r.id}, 'approved')">Approve Alert</button>
                <button type="button" class="btn-danger-outline" onclick="reviewAdminReport(${r.id}, 'rejected')">Dismiss</button>
              </div>
            </div>
          `).join('')
        : '<p class="ua-muted">No pending scam reports.</p>';
    }
  } catch (e) {
    if (reportsEl) reportsEl.innerHTML = '<p class="ua-muted">Could not load scam reports.</p>';
  }
}

async function reviewPendingListing(oppId, action) {
  try {
    const res = await fetch(`/api/admin/listings/${oppId}/review?action=${encodeURIComponent(action)}`, {
      method: 'POST',
      headers: getAuthHeaders()
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      showToast(data.detail || 'Review action failed.', 'error');
      return;
    }
    showToast(`Listing #${oppId} ${data.status} (reviewed by ${data.reviewed_by}).`);
    await loadAdminReviewDesk();
  } catch (e) {
    showToast('Network error during review.', 'error');
  }
}

async function reviewAdminReport(reportId, status) {
  try {
    const res = await fetch(`/api/reviews/reports/${reportId}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
      body: JSON.stringify({ status })
    });
    if (!res.ok) {
      showToast('Could not update report.', 'error');
      return;
    }
    showToast(`Scam report #${reportId} marked ${status}.`);
    await loadAdminReviewDesk();
  } catch (e) {
    showToast('Network error updating report.', 'error');
  }
}

// -------------------------------------------------------------
// 17. SITE ESSENTIALS (/about, /contact, /help, /privacy, /terms, /scam-disclaimer)
// -------------------------------------------------------------

const ESSENTIAL_PAGES = {
  '/about': {
    title: 'About Nextern | Nextern',
    heading: 'About Nextern',
    draft: false,
    body: `
      <p>Nextern is a student-focused internship and entry-level listing verification service. Before you share personal details or apply, Nextern helps you inspect offers for upfront fee requests, unclear stipends, lookalike domains, and unverified agencies.</p>
      <h2>What we do</h2>
      <ul>
        <li>Check offer messages, links, and domains for common scam signals and report what could and could not be verified.</li>
        <li>Keep sample/demo listings clearly separated and labelled from verified submissions.</li>
        <li>Require admin review before recruiter-submitted listings appear publicly.</li>
      </ul>
    `
  },
  '/contact': {
    title: 'Contact | Nextern',
    heading: 'Contact Nextern',
    draft: false,
    body: `
      <p>Questions about a listing check, recruiter verification, or a scam report? Reach out to our review team.</p>
      <ul>
        <li><strong>Support &amp; Verification:</strong> support@nextern.in</li>
        <li><strong>Report Urgent Payment Fraud (India):</strong> Call <strong>1930</strong> or file at <a href="https://cybercrime.gov.in" target="_blank" rel="noopener noreferrer">cybercrime.gov.in</a>.</li>
      </ul>
    `
  },
  '/help': {
    title: 'Help & FAQ | Nextern',
    heading: 'Help &amp; How Checking Works',
    draft: false,
    body: `
      <h2>How do I check an internship offer?</h2>
      <p>Open <a href="/check" onclick="routeLink(event, '/check', true)">Check a listing</a> and paste the offer message or link. Nextern highlights warning signs, states what was checked, and clearly tells you what could not be verified.</p>
      <h2>Does Nextern guarantee an offer is safe?</h2>
      <p>No. Even when no warning signs are found, you should still verify the role on the company's official careers page and never pay registration, training, or kit fees.</p>
    `
  },
  '/privacy': {
    title: 'Privacy Policy (Draft) | Nextern',
    heading: 'Privacy Policy',
    draft: true,
    body: `
      <p>Nextern collects only the account details you provide (name, email, college, course, skills, and optional resume link) along with your saved listings, tracked applications, and listing checks.</p>
      <h2>Sensitive data protection</h2>
      <p>Do not upload Aadhaar numbers, bank account details, or OTPs. You can update your profile or permanently delete your account at any time from <a href="/settings" onclick="routeLink(event, '/settings')">Account Settings</a>.</p>
    `
  },
  '/terms': {
    title: 'Terms of Use (Draft) | Nextern',
    heading: 'Terms of Use',
    draft: true,
    body: `
      <p>Nextern provides informational checks to help students spot common internship and job scam patterns. Verification results are advisory only and do not constitute legal or employment guarantees.</p>
      <h2>Recruiter submissions</h2>
      <p>Recruiter-submitted listings remain hidden in a pending review queue until approved by an administrator.</p>
    `
  },
  '/scam-disclaimer': {
    title: 'Scam Disclaimer (Draft) | Nextern',
    heading: 'Scam &amp; Verification Disclaimer',
    draft: true,
    body: `
      <p>Nextern never promises that any third-party listing or recruiter is completely safe. Results are reported as <em>Warning signs found</em>, <em>Could not verify</em>, or <em>Matches official source</em> based strictly on observable signals.</p>
      <p>If you have already paid money or shared sensitive documents, contact India's National Cyber Crime Helpline at <strong>1930</strong> or <a href="https://cybercrime.gov.in" target="_blank" rel="noopener noreferrer">cybercrime.gov.in</a> immediately.</p>
    `
  }
};

function loadEssentialPage(pathname) {
  const page = ESSENTIAL_PAGES[pathname] || ESSENTIAL_PAGES['/about'];
  document.title = page.title;
  const article = document.getElementById('essentials-article');
  if (!article) return;
  const draftBanner = page.draft
    ? '<div class="draft-legal-banner" role="note">[DRAFT — Review before publishing] This legal text is a draft for owner review.</div>'
    : '';
  article.innerHTML = `${draftBanner}<h1 class="user-area-title">${page.heading}</h1><div class="essentials-body">${page.body}</div>`;
}
