"""
Appends interaction and state management logic for the redesigned Nextern Home Page.
"""

new_js = """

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
        "PaySphere is hiring SDE Backend Interns for 6 months in Bengaluru. Stipend ₹35,000/mo. Apply at paysphere.com/careers"
      </div>
      <div style="background: #064e3b; color: #a7f3d0; padding: 10px 14px; border-radius: 8px 8px 2px 8px; align-self: flex-end; max-width: 85%;">
        <strong>✓ VERIFIED GENUINE (Score: 98/100)</strong><br>
        <span style="font-size: 0.8rem;">✓ Official domain match: paysphere.com<br>✓ Legitimate CTC range & zero candidate fees.<br>Advice: Safe to apply through official careers link.</span>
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

// Hook into window load or DOMContentLoaded
document.addEventListener('DOMContentLoaded', () => {
  initCookieConsent();
  initPipelineObserver();
});

"""

with open("templates/app.js", "a", encoding="utf-8") as f:
    f.write(new_js)

print(f"Appended new JS controllers successfully ({len(new_js)} bytes).")
