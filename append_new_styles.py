"""
Appends comprehensive modern CSS tokens, layout rules, and component styles
for the rebuilt Nextern Home Page matching AttendHRM rhythm & layout parity.
"""

new_css = """

/* ==========================================================================
   NEXTERN REDESIGN - ATTENDHRM PARITY TOKENS & SECTION COMPONENT STYLES
   Layout-level parity with Nextern brand blue (#1d4ed8), slate typography,
   rich shadows, responsive grid rhythm, and interaction polish.
   ========================================================================== */

/* --- 1. Global Container & Header Behavior --- */
.site-header {
  position: sticky;
  top: 0;
  width: 100%;
  background: #ffffff;
  border-bottom: 1px solid rgba(226, 232, 240, 0.9);
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04), 0 4px 12px rgba(15, 23, 42, 0.02);
  z-index: 1000;
  transition: transform 0.28s cubic-bezier(0.16, 1, 0.3, 1), background-color 0.2s ease, box-shadow 0.2s ease;
  height: 74px;
}

body.dark-theme .site-header {
  background: #0f172a;
  border-bottom: 1px solid rgba(51, 65, 85, 0.8);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
}

.site-header.nav-hidden {
  transform: translateY(-100%);
}

.site-header.nav-scrolled {
  box-shadow: 0 4px 20px -2px rgba(15, 23, 42, 0.08);
}

.header-container {
  max-width: 1320px;
  margin: 0 auto;
  padding: 0 32px;
  height: 100%;
}

@media (max-width: 768px) {
  .header-container {
    padding: 0 16px;
  }
}

.header-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  gap: 1.5rem;
}

/* Primary Nav & Mega-Menus */
.primary-nav {
  display: flex;
  align-items: center;
  gap: 0.25rem;
}

.nav-item {
  position: relative;
}

.nav-item-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.5rem 0.85rem;
  border-radius: 9999px;
  font-size: 0.92rem;
  font-weight: 600;
  color: #334155;
  transition: all 0.18s ease;
  background: transparent;
  cursor: pointer;
  border: none;
}

body.dark-theme .nav-item-btn {
  color: #cbd5e1;
}

.nav-item-btn:hover,
.nav-item.has-mega-menu:hover .nav-item-btn {
  color: #1d4ed8;
  background: rgba(29, 78, 216, 0.06);
}

body.dark-theme .nav-item-btn:hover,
body.dark-theme .nav-item.has-mega-menu:hover .nav-item-btn {
  color: #60a5fa;
  background: rgba(96, 165, 250, 0.1);
}

.chevron-icon {
  transition: transform 0.2s ease;
  opacity: 0.7;
}

.nav-item.has-mega-menu:hover .chevron-icon {
  transform: rotate(180deg);
}

/* Mega-Menu Panel Common */
.mega-panel {
  position: absolute;
  top: calc(100% + 8px);
  left: 50%;
  transform: translateX(-50%) translateY(8px);
  background: #ffffff;
  border: 1px solid rgba(29, 78, 216, 0.12);
  border-radius: 20px;
  box-shadow: 0 20px 50px -14px rgba(29, 78, 216, 0.18), 0 6px 16px -6px rgba(15, 23, 42, 0.08);
  padding: 1.5rem;
  opacity: 0;
  visibility: hidden;
  pointer-events: none;
  transition: opacity 0.2s ease, transform 0.2s ease, visibility 0.2s;
  z-index: 1050;
}

body.dark-theme .mega-panel {
  background: #1e293b;
  border-color: rgba(96, 165, 250, 0.2);
  box-shadow: 0 20px 50px -10px rgba(0, 0, 0, 0.5);
}

.nav-item.has-mega-menu:hover .mega-panel,
.nav-item.has-mega-menu:focus-within .mega-panel {
  opacity: 1;
  visibility: visible;
  pointer-events: auto;
  transform: translateX(-50%) translateY(0);
}

.mega-col-label {
  font-size: 0.72rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #1d4ed8;
  margin-bottom: 0.75rem;
  padding-bottom: 0.4rem;
  border-bottom: 2px solid rgba(29, 78, 216, 0.15);
}

body.dark-theme .mega-col-label {
  color: #60a5fa;
  border-bottom-color: rgba(96, 165, 250, 0.2);
}

.mega-view-all-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.4rem;
  padding: 0.65rem 1rem;
  background: rgba(29, 78, 216, 0.06);
  color: #1d4ed8;
  font-size: 0.85rem;
  font-weight: 700;
  border-radius: 10px;
  text-decoration: none;
  margin-top: 1rem;
  transition: all 0.18s ease;
}

.mega-view-all-btn:hover {
  background: #1d4ed8;
  color: #ffffff;
}

/* Mega-Menu 1: Product */
.mega-panel-product {
  width: min(980px, calc(100vw - 48px));
}

.product-grid {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 1.5rem;
}

.feature-menu-list {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}

.feature-row-item {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  padding: 0.5rem 0.65rem;
  border-radius: 10px;
  text-decoration: none;
  transition: background 0.15s ease;
}

.feature-row-item:hover {
  background: rgba(29, 78, 216, 0.05);
}

body.dark-theme .feature-row-item:hover {
  background: rgba(255, 255, 255, 0.05);
}

.menu-icon-box {
  width: 34px;
  height: 34px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.1rem;
  flex-shrink: 0;
  background: rgba(29, 78, 216, 0.08);
}

.menu-row-title {
  display: block;
  font-size: 0.9rem;
  font-weight: 700;
  color: #0f172a;
  line-height: 1.25;
}

body.dark-theme .menu-row-title {
  color: #f8fafc;
}

.menu-row-desc {
  display: block;
  font-size: 0.78rem;
  color: #64748b;
  line-height: 1.35;
  margin-top: 2px;
}

body.dark-theme .menu-row-desc {
  color: #94a3b8;
}

.product-cards-col {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
}

.product-image-card {
  border: 1px solid #e2e8f0;
  border-radius: 14px;
  overflow: hidden;
  background: #f8fafc;
  cursor: pointer;
  transition: all 0.2s ease;
}

body.dark-theme .product-image-card {
  border-color: #334155;
  background: #0f172a;
}

.product-image-card:hover {
  border-color: #1d4ed8;
  transform: translateY(-2px);
  box-shadow: 0 8px 24px -4px rgba(29, 78, 216, 0.14);
}

.product-image-card img {
  width: 100%;
  height: 100px;
  object-fit: cover;
  display: block;
  background: #1e293b;
}

.image-card-body {
  padding: 0.75rem 0.85rem;
}

.image-card-title {
  font-size: 0.88rem;
  font-weight: 700;
  color: #0f172a;
}

body.dark-theme .image-card-title {
  color: #f8fafc;
}

.image-card-desc {
  font-size: 0.76rem;
  color: #64748b;
  margin-top: 2px;
}

.image-card-link {
  display: inline-block;
  font-size: 0.78rem;
  font-weight: 700;
  color: #1d4ed8;
  margin-top: 0.4rem;
}

.mega-footer-strip {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0.5rem;
  padding-top: 1rem;
  margin-top: 1rem;
  border-top: 1px solid #e2e8f0;
}

body.dark-theme .mega-footer-strip {
  border-top-color: #334155;
}

.mega-trust-item {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.78rem;
  font-weight: 600;
  color: #334155;
}

body.dark-theme .mega-trust-item {
  color: #cbd5e1;
}

.trust-check-icon {
  color: #10b981;
  font-weight: 800;
}

/* Mega-Menu 2: Opportunities */
.mega-panel-opps {
  width: min(720px, calc(100vw - 48px));
}

.opps-menu-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.75rem;
}

.opp-menu-row {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  padding: 0.65rem;
  border-radius: 10px;
  text-decoration: none;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  transition: all 0.18s ease;
}

body.dark-theme .opp-menu-row {
  background: #0f172a;
  border-color: #334155;
}

.opp-menu-row:hover {
  background: rgba(29, 78, 216, 0.05);
  border-color: #1d4ed8;
}

.opp-icon {
  font-size: 1.25rem;
  flex-shrink: 0;
}

.opp-title {
  font-size: 0.88rem;
  font-weight: 700;
  color: #0f172a;
}

body.dark-theme .opp-title {
  color: #f8fafc;
}

.opp-badge {
  display: inline-block;
  background: rgba(29, 78, 216, 0.1);
  color: #1d4ed8;
  font-size: 0.72rem;
  font-weight: 800;
  padding: 1px 6px;
  border-radius: 10px;
  margin-left: 4px;
}

.opp-desc {
  font-size: 0.76rem;
  color: #64748b;
  margin-top: 2px;
}

/* Mega-Menu 3: Resources */
.mega-panel-resources {
  width: min(1080px, calc(100vw - 48px));
}

.resources-grid {
  display: grid;
  grid-template-columns: 1.1fr 1.1fr 1fr;
  gap: 1.5rem;
}

.res-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.res-link {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.84rem;
  color: #334155;
  text-decoration: none;
  padding: 0.35rem 0.4rem;
  border-radius: 6px;
  transition: all 0.15s ease;
}

body.dark-theme .res-link {
  color: #cbd5e1;
}

.res-link:hover {
  color: #1d4ed8;
  background: rgba(29, 78, 216, 0.05);
}

.tag-trending {
  background: #fef3c7;
  color: #b45309;
  font-size: 0.68rem;
  font-weight: 800;
  padding: 1px 5px;
  border-radius: 4px;
  text-transform: uppercase;
}

.res-more-link {
  display: inline-block;
  font-size: 0.8rem;
  font-weight: 700;
  color: #1d4ed8;
  margin-top: 0.5rem;
  text-decoration: none;
}

.resources-help-strip {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  background: rgba(29, 78, 216, 0.05);
  border: 1px solid rgba(29, 78, 216, 0.12);
  border-radius: 12px;
  padding: 0.75rem 1.25rem;
  margin-top: 1.25rem;
}

body.dark-theme .resources-help-strip {
  background: rgba(96, 165, 250, 0.08);
}

.help-strip-text {
  font-size: 0.85rem;
  color: #1e3a8a;
}

body.dark-theme .help-strip-text {
  color: #93c5fd;
}

.btn-help-strip {
  padding: 0.45rem 0.85rem;
  background: #1d4ed8;
  color: #ffffff;
  border-radius: 9999px;
  font-size: 0.8rem;
  font-weight: 700;
  text-decoration: none;
  white-space: nowrap;
}

/* Mega-Menu 4: Domains */
.mega-panel-domains {
  width: min(640px, calc(100vw - 48px));
}

.domains-menu-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.75rem;
}

.domain-menu-item {
  display: flex;
  align-items: flex-start;
  gap: 0.65rem;
  padding: 0.65rem;
  border-radius: 10px;
  text-decoration: none;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  transition: all 0.18s ease;
}

body.dark-theme .domain-menu-item {
  background: #0f172a;
  border-color: #334155;
}

.domain-menu-item:hover {
  border-color: #1d4ed8;
  background: rgba(29, 78, 216, 0.05);
}

.domain-title {
  font-size: 0.86rem;
  font-weight: 700;
  color: #0f172a;
}

body.dark-theme .domain-title {
  color: #f8fafc;
}

.domain-meta {
  font-size: 0.75rem;
  color: #64748b;
  margin-top: 2px;
}

/* Mega-Menu 5: Company */
.mega-panel-company {
  width: min(520px, calc(100vw - 48px));
}

.company-menu-grid {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.company-menu-item {
  padding: 0.65rem 0.85rem;
  border-radius: 10px;
  text-decoration: none;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  transition: all 0.18s ease;
}

body.dark-theme .company-menu-item {
  background: #0f172a;
  border-color: #334155;
}

.company-menu-item:hover {
  border-color: #1d4ed8;
  background: rgba(29, 78, 216, 0.05);
}

.comp-item-title {
  font-size: 0.88rem;
  font-weight: 700;
  color: #0f172a;
}

body.dark-theme .comp-item-title {
  color: #f8fafc;
}

.comp-item-desc {
  font-size: 0.78rem;
  color: #64748b;
  margin-top: 2px;
}

/* Header Action Buttons */
.header-actions {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.nav-search-trigger {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.45rem 0.85rem;
  border-radius: 9999px;
  background: #f1f5f9;
  border: 1px solid #cbd5e1;
  color: #64748b;
  font-size: 0.85rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.18s ease;
}

body.dark-theme .nav-search-trigger {
  background: #1e293b;
  border-color: #475569;
  color: #94a3b8;
}

.nav-search-trigger:hover {
  border-color: #1d4ed8;
  color: #1d4ed8;
  background: #ffffff;
}

.nav-search-trigger kbd {
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 4px;
  padding: 1px 5px;
  font-size: 0.72rem;
  font-family: monospace;
}

body.dark-theme .nav-search-trigger kbd {
  background: #0f172a;
  border-color: #475569;
}

.btn-check-listing-nav {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0.55rem 1.25rem;
  border-radius: 9999px;
  background: #1d4ed8;
  color: #ffffff;
  font-size: 0.88rem;
  font-weight: 700;
  text-decoration: none;
  box-shadow: 0 4px 14px -3px rgba(29, 78, 216, 0.4);
  transition: all 0.18s ease;
  white-space: nowrap;
}

.btn-check-listing-nav:hover {
  background: #1e40af;
  transform: translateY(-1px);
  box-shadow: 0 6px 18px -3px rgba(29, 78, 216, 0.5);
  color: #ffffff;
}

.mobile-hamburger-btn {
  background: none;
  border: none;
  padding: 6px;
  cursor: pointer;
  color: #0f172a;
  display: inline-flex;
}

body.dark-theme .mobile-hamburger-btn {
  color: #f8fafc;
}

/* --- SECTION 2: HERO SECTION --- */
.section-hero {
  position: relative;
  overflow: hidden;
  padding-top: 80px;
  padding-bottom: 60px;
  background: radial-gradient(ellipse 70% 60% at 50% 10%, rgba(29, 78, 216, 0.05), transparent 75%);
}

.hero-container {
  max-width: 1320px;
  margin: 0 auto;
}

.hero-grid {
  display: grid;
  grid-template-columns: 1.15fr 1fr;
  align-items: center;
  gap: 3.5rem;
}

@media (max-width: 1024px) {
  .hero-grid {
    grid-template-columns: 1fr;
    gap: 2.5rem;
    text-align: center;
  }
  .hero-actions-row,
  .hero-rating-strip {
    justify-content: center;
  }
}

.hero-display-headline {
  font-size: clamp(2.2rem, 4.2vw, 3.6rem);
  font-weight: 800;
  line-height: 1.12;
  letter-spacing: -0.035em;
  color: #0f172a;
  margin: 0 0 1.25rem 0;
}

body.dark-theme .hero-display-headline {
  color: #ffffff;
}

.hero-highlight-text {
  color: #1d4ed8;
  position: relative;
  display: inline-block;
}

body.dark-theme .hero-highlight-text {
  color: #3b82f6;
}

.hero-lead-text {
  font-size: clamp(1rem, 1.25vw, 1.18rem);
  line-height: 1.6;
  color: #475569;
  max-width: 580px;
  margin: 0 0 2rem 0;
}

body.dark-theme .hero-lead-text {
  color: #94a3b8;
}

@media (max-width: 1024px) {
  .hero-lead-text {
    margin-left: auto;
    margin-right: auto;
  }
}

.hero-actions-row {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
  margin-bottom: 2rem;
}

.btn-hero-primary {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0.85rem 1.75rem;
  border-radius: 9999px;
  background: #1d4ed8;
  color: #ffffff;
  font-size: 1rem;
  font-weight: 700;
  text-decoration: none;
  box-shadow: 0 8px 24px -4px rgba(29, 78, 216, 0.45);
  transition: all 0.2s ease;
}

.btn-hero-primary:hover {
  background: #1e40af;
  transform: translateY(-2px);
  box-shadow: 0 12px 30px -4px rgba(29, 78, 216, 0.55);
  color: #ffffff;
}

.btn-hero-secondary {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.85rem 1.5rem;
  border-radius: 9999px;
  background: #ffffff;
  color: #0f172a;
  border: 1.5px solid #cbd5e1;
  font-size: 0.98rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
}

body.dark-theme .btn-hero-secondary {
  background: #1e293b;
  color: #f8fafc;
  border-color: #475569;
}

.btn-hero-secondary:hover {
  border-color: #1d4ed8;
  color: #1d4ed8;
  transform: translateY(-2px);
}

.hero-rating-strip {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.5rem 0;
}

.hero-stars-row {
  color: #f59e0b;
  font-size: 1.15rem;
  letter-spacing: 2px;
}

.hero-rating-text {
  font-size: 0.88rem;
  color: #475569;
}

body.dark-theme .hero-rating-text {
  color: #94a3b8;
}

/* Product Composite (Laptop + Overlapping Phone + 3D Scanner Scene) */
.product-composite-stage {
  position: relative;
  width: 100%;
  max-width: 580px;
  margin: 0 auto;
  perspective: 1200px;
}

.hero-3d-scene-wrap {
  position: absolute;
  top: -15%;
  left: -10%;
  width: 120%;
  height: 130%;
  z-index: 1;
  pointer-events: none;
  opacity: 0.65;
}

.hero-3d-scene-wrap canvas {
  width: 100% !important;
  height: 100% !important;
}

.composite-laptop-frame {
  position: relative;
  z-index: 2;
  transform: rotateY(-8deg) rotateX(4deg);
  transform-style: preserve-3d;
  transition: transform 0.4s ease;
}

.composite-laptop-frame:hover {
  transform: rotateY(-4deg) rotateX(2deg) translateY(-4px);
}

.laptop-screen {
  background: #0f172a;
  border-radius: 14px 14px 0 0;
  padding: 8px 8px 0 8px;
  border: 2px solid #334155;
  box-shadow: 0 30px 70px -15px rgba(29, 78, 216, 0.22), 0 10px 24px -5px rgba(15, 23, 42, 0.08);
  overflow: hidden;
}

.laptop-screen img {
  width: 100%;
  height: auto;
  display: block;
  border-radius: 8px 8px 0 0;
}

.laptop-base {
  height: 12px;
  background: linear-gradient(180deg, #334155 0%, #1e293b 100%);
  border-radius: 0 0 16px 16px;
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.2);
}

.composite-phone-frame {
  position: absolute;
  bottom: -24px;
  right: -24px;
  width: 220px;
  z-index: 4;
  transform: translate3d(0, 0, 40px);
  animation: floatPhone 4s ease-in-out infinite;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.35);
  border-radius: 32px;
}

@keyframes floatPhone {
  0%, 100% { transform: translateY(0px) translate3d(0, 0, 40px); }
  50% { transform: translateY(-8px) translate3d(0, 0, 40px); }
}

@media (max-width: 640px) {
  .composite-phone-frame {
    width: 160px;
    bottom: -16px;
    right: -8px;
  }
}

.phone-screen {
  border-radius: 28px;
  overflow: hidden;
  background: #ffffff;
}

.phone-screen img {
  width: 100%;
  height: auto;
  display: block;
}

/* --- SECTION 3: MARQUEE BAND --- */
.section-marquee-band {
  background: #f8fafc;
  border-top: 1px solid #e2e8f0;
  border-bottom: 1px solid #e2e8f0;
  padding: 28px 0;
  overflow: hidden;
}

body.dark-theme .section-marquee-band {
  background: #0f172a;
  border-color: #1e293b;
}

.marquee-track-wrap {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  overflow: hidden;
}

.marquee-track-wrap.second-track {
  margin-top: 14px;
}

.marquee-header-strip {
  flex-shrink: 0;
  padding-left: 2rem;
  z-index: 2;
}

.marquee-pill-label {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 9999px;
  background: #eff6ff;
  color: #1d4ed8;
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  white-space: nowrap;
}

body.dark-theme .marquee-pill-label {
  background: rgba(29, 78, 216, 0.2);
  color: #60a5fa;
}

.marquee-pill-label.alt {
  background: #f0fdf4;
  color: #047857;
}

body.dark-theme .marquee-pill-label.alt {
  background: rgba(16, 185, 129, 0.2);
  color: #34d399;
}

.marquee-scroller {
  flex: 1;
  display: flex;
  overflow: hidden;
  mask-image: linear-gradient(to right, transparent, black 10%, black 90%, transparent);
}

.marquee-inner {
  display: flex;
  align-items: center;
  gap: 1.75rem;
  white-space: nowrap;
  animation: marqueeScroll 36s linear infinite;
  will-change: transform;
}

.marquee-inner.reverse {
  animation: marqueeScrollReverse 36s linear infinite;
}

@keyframes marqueeScroll {
  0% { transform: translateX(0); }
  100% { transform: translateX(-50%); }
}

@keyframes marqueeScrollReverse {
  0% { transform: translateX(-50%); }
  100% { transform: translateX(0); }
}

.marquee-item {
  font-size: 0.95rem;
  font-weight: 600;
  color: #475569;
}

body.dark-theme .marquee-item {
  color: #94a3b8;
}

.marquee-dot {
  color: #cbd5e1;
}

/* --- COMMON SECTION STYLING --- */
.section-heading-block {
  text-align: center;
  max-width: 720px;
  margin: 0 auto 3.5rem auto;
}

.section-title {
  font-size: clamp(1.8rem, 2.8vw, 2.5rem);
  font-weight: 800;
  letter-spacing: -0.025em;
  color: #0f172a;
  margin: 0 0 0.85rem 0;
  line-height: 1.2;
}

body.dark-theme .section-title {
  color: #ffffff;
}

.section-subhead {
  font-size: clamp(0.95rem, 1.15vw, 1.12rem);
  color: #475569;
  line-height: 1.55;
  margin: 0;
}

body.dark-theme .section-subhead {
  color: #94a3b8;
}

/* --- SECTION 4: PAIN POINTS --- */
.section-pain-points {
  padding: 80px 0;
}

.pain-points-grid {
  display: grid;
  grid-template-columns: 1fr 1.15fr;
  align-items: center;
  gap: 3.5rem;
}

@media (max-width: 1024px) {
  .pain-points-grid {
    grid-template-columns: 1fr;
    gap: 2.5rem;
  }
}

.pain-illustration-col img {
  width: 100%;
  height: auto;
  border-radius: 16px;
  box-shadow: 0 10px 30px -5px rgba(15, 23, 42, 0.08);
}

.pain-bullets-col {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

.pain-bullet-item {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
}

.bullet-icon-box.danger {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #fee2e2;
  color: #dc2626;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.85rem;
  font-weight: 800;
  flex-shrink: 0;
  margin-top: 2px;
}

.bullet-title {
  font-size: 1rem;
  font-weight: 700;
  color: #0f172a;
  margin: 0 0 4px 0;
}

body.dark-theme .bullet-title {
  color: #f8fafc;
}

.bullet-desc {
  font-size: 0.88rem;
  color: #64748b;
  margin: 0;
  line-height: 1.45;
}

body.dark-theme .bullet-desc {
  color: #94a3b8;
}

.pain-comparison-link-wrap {
  margin-top: 1rem;
}

.comparison-hub-link {
  font-size: 0.95rem;
  font-weight: 700;
  color: #1d4ed8;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
}

.comparison-hub-link:hover {
  text-decoration: underline;
}

/* --- SECTION 5: THE PIPELINE --- */
.section-pipeline {
  padding: 80px 0;
  background: #f8fafc;
  border-top: 1px solid #e2e8f0;
  border-bottom: 1px solid #e2e8f0;
}

body.dark-theme .section-pipeline {
  background: #0f172a;
  border-color: #1e293b;
}

.pipeline-track-container {
  position: relative;
  max-width: 1200px;
  margin: 0 auto;
}

.pipeline-connector-line {
  position: absolute;
  top: 36px;
  left: 5%;
  right: 5%;
  height: 3px;
  background: linear-gradient(90deg, #1d4ed8, #3b82f6, #10b981);
  z-index: 1;
}

@media (max-width: 900px) {
  .pipeline-connector-line {
    display: none;
  }
}

.pipeline-steps-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 1.25rem;
  position: relative;
  z-index: 2;
}

@media (max-width: 900px) {
  .pipeline-steps-grid {
    grid-template-columns: 1fr;
    gap: 1rem;
  }
}

.pipeline-step-card {
  background: #ffffff;
  border: 1.5px solid #e2e8f0;
  border-radius: 16px;
  padding: 1.5rem 1.25rem;
  text-align: center;
  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
  transition: all 0.25s ease;
}

body.dark-theme .pipeline-step-card {
  background: #1e293b;
  border-color: #334155;
}

.pipeline-step-card:hover,
.pipeline-step-card.active {
  transform: translateY(-4px);
  border-color: #1d4ed8;
  box-shadow: 0 12px 28px -6px rgba(29, 78, 216, 0.18);
}

.step-badge-num {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: #eff6ff;
  color: #1d4ed8;
  border: 2px solid #1d4ed8;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.95rem;
  font-weight: 800;
  margin: 0 auto 1rem auto;
  font-family: 'JetBrains Mono', monospace;
  transition: all 0.25s ease;
}

.pipeline-step-card.active .step-badge-num {
  background: #1d4ed8;
  color: #ffffff;
}

.step-icon {
  font-size: 1.5rem;
  margin-bottom: 0.5rem;
}

.step-heading {
  font-size: 1.05rem;
  font-weight: 700;
  color: #0f172a;
  margin: 0 0 0.5rem 0;
}

body.dark-theme .step-heading {
  color: #f8fafc;
}

.step-text {
  font-size: 0.84rem;
  color: #64748b;
  line-height: 1.45;
  margin: 0;
}

body.dark-theme .step-text {
  color: #94a3b8;
}

/* --- SECTION 6: "EVERYTHING YOU NEED TO APPLY SAFELY" (3x2 Grid) --- */
.section-features {
  padding: 80px 0;
}

.features-3x2-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1.75rem;
}

@media (max-width: 1024px) {
  .features-3x2-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 640px) {
  .features-3x2-grid {
    grid-template-columns: 1fr;
  }
}

.feature-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
  transition: all 0.22s ease;
  display: flex;
  flex-direction: column;
}

body.dark-theme .feature-card {
  background: #1e293b;
  border-color: #334155;
}

.feature-card:hover {
  transform: translateY(-3px);
  border-color: rgba(29, 78, 216, 0.3);
  box-shadow: 0 16px 36px -8px rgba(29, 78, 216, 0.12);
}

.feature-card-screenshot {
  background: #0f172a;
  border-bottom: 1px solid #e2e8f0;
  overflow: hidden;
}

body.dark-theme .feature-card-screenshot {
  border-bottom-color: #334155;
}

.feature-card-screenshot img {
  width: 100%;
  height: auto;
  display: block;
}

.feature-card-body {
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  flex: 1;
}

.feature-title {
  font-size: 1.15rem;
  font-weight: 700;
  color: #0f172a;
  margin: 0 0 0.5rem 0;
}

body.dark-theme .feature-title {
  color: #f8fafc;
}

.feature-desc {
  font-size: 0.88rem;
  color: #64748b;
  line-height: 1.5;
  margin: 0 0 1.25rem 0;
  flex: 1;
}

body.dark-theme .feature-desc {
  color: #94a3b8;
}

.feature-explore-link {
  font-size: 0.88rem;
  font-weight: 700;
  color: #1d4ed8;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  transition: gap 0.15s ease;
}

.feature-explore-link:hover {
  gap: 0.6rem;
}

/* --- SECTION 7: "OUR TOOLS" --- */
.section-tools {
  padding: 80px 0;
  background: #f8fafc;
  border-top: 1px solid #e2e8f0;
  border-bottom: 1px solid #e2e8f0;
}

body.dark-theme .section-tools {
  background: #0f172a;
  border-color: #1e293b;
}

.tools-grid-2col {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 2rem;
}

@media (max-width: 900px) {
  .tools-grid-2col {
    grid-template-columns: 1fr;
  }
}

.tool-large-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
  transition: all 0.22s ease;
  display: flex;
  flex-direction: column;
}

body.dark-theme .tool-large-card {
  background: #1e293b;
  border-color: #334155;
}

.tool-large-card:hover {
  transform: translateY(-4px);
  border-color: #1d4ed8;
  box-shadow: 0 20px 40px -10px rgba(29, 78, 216, 0.16);
}

.tool-card-media {
  background: #0f172a;
  border-bottom: 1px solid #e2e8f0;
}

body.dark-theme .tool-card-media {
  border-bottom-color: #334155;
}

.tool-card-media img {
  width: 100%;
  height: auto;
  display: block;
}

.tool-card-content {
  padding: 1.75rem;
}

.tool-badge {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 9999px;
  background: #eff6ff;
  color: #1d4ed8;
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  margin-bottom: 0.75rem;
}

body.dark-theme .tool-badge {
  background: rgba(29, 78, 216, 0.2);
  color: #60a5fa;
}

.tool-badge.alt {
  background: #ecfdf5;
  color: #047857;
}

body.dark-theme .tool-badge.alt {
  background: rgba(16, 185, 129, 0.2);
  color: #34d399;
}

.tool-title {
  font-size: 1.35rem;
  font-weight: 800;
  color: #0f172a;
  margin: 0 0 0.5rem 0;
}

body.dark-theme .tool-title {
  color: #f8fafc;
}

.tool-desc {
  font-size: 0.92rem;
  color: #64748b;
  line-height: 1.5;
  margin: 0 0 1.5rem 0;
}

body.dark-theme .tool-desc {
  color: #94a3b8;
}

.btn-tool-action {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.65rem 1.25rem;
  border-radius: 9999px;
  background: #1d4ed8;
  color: #ffffff;
  font-size: 0.88rem;
  font-weight: 700;
  border: none;
  cursor: pointer;
  transition: all 0.18s ease;
}

.btn-tool-action:hover {
  background: #1e40af;
  transform: translateY(-1px);
}

/* --- SECTION 8: "BUILT FOR BOTH SIDES" --- */
.section-both-sides {
  padding: 80px 0;
}

.both-sides-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 2rem;
}

@media (max-width: 900px) {
  .both-sides-grid {
    grid-template-columns: 1fr;
  }
}

.persona-panel {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 20px;
  padding: 2rem;
  box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
}

body.dark-theme .persona-panel {
  background: #1e293b;
  border-color: #334155;
}

.persona-header {
  margin-bottom: 1.5rem;
}

.persona-pill {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 9999px;
  background: #eff6ff;
  color: #1d4ed8;
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  margin-bottom: 0.5rem;
}

body.dark-theme .persona-pill {
  background: rgba(29, 78, 216, 0.2);
  color: #60a5fa;
}

.persona-pill.alt {
  background: #ecfdf5;
  color: #047857;
}

body.dark-theme .persona-pill.alt {
  background: rgba(16, 185, 129, 0.2);
  color: #34d399;
}

.persona-title {
  font-size: 1.45rem;
  font-weight: 800;
  color: #0f172a;
  margin: 0;
}

body.dark-theme .persona-title {
  color: #f8fafc;
}

.persona-checklist {
  list-style: none;
  padding: 0;
  margin: 0 0 2rem 0;
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
}

.persona-check-item {
  display: flex;
  align-items: flex-start;
  gap: 0.65rem;
  font-size: 0.9rem;
  color: #475569;
  line-height: 1.45;
}

body.dark-theme .persona-check-item {
  color: #cbd5e1;
}

.p-check-icon {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #10b981;
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.75rem;
  font-weight: 800;
  flex-shrink: 0;
  margin-top: 2px;
}

.persona-screenshot img {
  width: 100%;
  height: auto;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
}

body.dark-theme .persona-screenshot img {
  border-color: #334155;
}

/* --- SECTION 9: REVIEWS --- */
.section-reviews {
  padding: 80px 0;
  background: #f8fafc;
  border-top: 1px solid #e2e8f0;
  border-bottom: 1px solid #e2e8f0;
}

body.dark-theme .section-reviews {
  background: #0f172a;
  border-color: #1e293b;
}

.reviews-row-scroll {
  display: flex;
  gap: 1.5rem;
  overflow-x: auto;
  padding: 10px 4px 20px 4px;
  scroll-snap-type: x mandatory;
  -webkit-overflow-scrolling: touch;
}

.review-card {
  flex: 0 0 340px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 18px;
  padding: 1.5rem;
  box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
  scroll-snap-align: start;
  display: flex;
  flex-direction: column;
}

body.dark-theme .review-card {
  background: #1e293b;
  border-color: #334155;
}

.review-card-top {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 0.85rem;
}

.review-author-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #dbeafe;
  color: #1d4ed8;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  font-size: 0.95rem;
  flex-shrink: 0;
}

.review-author-name {
  font-size: 0.95rem;
  font-weight: 700;
  color: #0f172a;
}

body.dark-theme .review-author-name {
  color: #f8fafc;
}

.review-author-meta {
  font-size: 0.78rem;
  color: #64748b;
}

.review-verified-badge {
  margin-left: auto;
  font-size: 0.72rem;
  font-weight: 700;
  color: #047857;
  background: #d1fae5;
  padding: 2px 8px;
  border-radius: 9999px;
}

.review-stars-row {
  color: #f59e0b;
  font-size: 1rem;
  letter-spacing: 2px;
  margin-bottom: 0.5rem;
}

.review-outcome-pill {
  font-size: 0.78rem;
  font-weight: 700;
  color: #1e3a8a;
  background: #eff6ff;
  padding: 3px 8px;
  border-radius: 6px;
  display: inline-block;
  margin-bottom: 0.85rem;
}

body.dark-theme .review-outcome-pill {
  background: rgba(29, 78, 216, 0.2);
  color: #93c5fd;
}

.review-quote-text {
  font-size: 0.88rem;
  color: #475569;
  line-height: 1.5;
  margin: 0;
  flex: 1;
}

body.dark-theme .review-quote-text {
  color: #cbd5e1;
}

/* --- SECTION 10: FAQ ACCORDION --- */
.section-faq {
  padding: 80px 0;
}

.faq-accordion-container {
  max-width: 840px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.faq-item {
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  background: #ffffff;
  overflow: hidden;
  transition: border-color 0.18s ease;
}

body.dark-theme .faq-item {
  background: #1e293b;
  border-color: #334155;
}

.faq-item.active {
  border-color: #1d4ed8;
}

.faq-trigger {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1.25rem 1.5rem;
  font-size: 1.05rem;
  font-weight: 700;
  color: #0f172a;
  background: transparent;
  border: none;
  text-align: left;
  cursor: pointer;
}

body.dark-theme .faq-trigger {
  color: #f8fafc;
}

.faq-toggle-icon {
  font-size: 1.25rem;
  font-weight: 800;
  color: #1d4ed8;
  margin-left: 1rem;
}

.faq-content {
  display: none;
  padding: 0 1.5rem 1.25rem 1.5rem;
  font-size: 0.92rem;
  color: #475569;
  line-height: 1.6;
}

body.dark-theme .faq-content {
  color: #cbd5e1;
}

.faq-item.active .faq-content {
  display: block;
}

/* --- SECTION 11: CTA BAND --- */
.section-cta-band {
  padding: 60px 0;
}

.cta-band-card {
  background: linear-gradient(135deg, #1d4ed8 0%, #1e40af 100%);
  border-radius: 24px;
  padding: 4rem 2rem;
  text-align: center;
  color: #ffffff;
  box-shadow: 0 20px 40px -10px rgba(29, 78, 216, 0.4);
}

.cta-band-headline {
  font-size: clamp(2rem, 3.5vw, 2.8rem);
  font-weight: 800;
  letter-spacing: -0.025em;
  margin: 0 0 0.75rem 0;
}

.cta-band-subhead {
  font-size: clamp(1rem, 1.2vw, 1.2rem);
  opacity: 0.9;
  margin: 0 0 2rem 0;
}

.cta-band-actions {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.btn-cta-band-primary {
  padding: 0.85rem 1.75rem;
  border-radius: 9999px;
  background: #ffffff;
  color: #1d4ed8;
  font-size: 1rem;
  font-weight: 700;
  text-decoration: none;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.15);
  transition: all 0.18s ease;
}

.btn-cta-band-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
  color: #1e40af;
}

.btn-cta-band-secondary {
  padding: 0.85rem 1.75rem;
  border-radius: 9999px;
  background: rgba(255, 255, 255, 0.15);
  color: #ffffff;
  border: 1.5px solid rgba(255, 255, 255, 0.5);
  font-size: 1rem;
  font-weight: 700;
  text-decoration: none;
  transition: all 0.18s ease;
}

.btn-cta-band-secondary:hover {
  background: rgba(255, 255, 255, 0.25);
  transform: translateY(-2px);
  color: #ffffff;
}

/* --- SECTION 12: FORM SECTION --- */
.section-verify-form {
  padding: 80px 0;
  background: #f8fafc;
  border-top: 1px solid #e2e8f0;
  border-bottom: 1px solid #e2e8f0;
}

body.dark-theme .section-verify-form {
  background: #0f172a;
  border-color: #1e293b;
}

.verify-form-grid {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  align-items: center;
  gap: 3.5rem;
}

@media (max-width: 1024px) {
  .verify-form-grid {
    grid-template-columns: 1fr;
    gap: 2.5rem;
  }
}

.verify-form-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 20px;
  padding: 2.5rem;
  box-shadow: 0 8px 30px rgba(15, 23, 42, 0.06);
}

body.dark-theme .verify-form-card {
  background: #1e293b;
  border-color: #334155;
}

.form-grid-2 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
  margin-bottom: 1rem;
}

@media (max-width: 640px) {
  .form-grid-2 {
    grid-template-columns: 1fr;
  }
}

.input-group {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}

.input-label {
  font-size: 0.85rem;
  font-weight: 700;
  color: #334155;
}

body.dark-theme .input-label {
  color: #cbd5e1;
}

.styled-input {
  width: 100%;
  padding: 0.75rem 1rem;
  border: 1.5px solid #cbd5e1;
  border-radius: 10px;
  font-size: 0.95rem;
  background: #ffffff;
  color: #0f172a;
  transition: all 0.18s ease;
  font-family: inherit;
}

body.dark-theme .styled-input {
  background: #0f172a;
  border-color: #475569;
  color: #f8fafc;
}

.styled-input:focus {
  outline: none;
  border-color: #1d4ed8;
  box-shadow: 0 0 0 3px rgba(29, 78, 216, 0.15);
}

.btn-submit-verify {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.85rem 1.5rem;
  border-radius: 10px;
  background: #1d4ed8;
  color: #ffffff;
  font-size: 1rem;
  font-weight: 700;
  border: none;
  cursor: pointer;
  margin-top: 0.5rem;
  transition: all 0.18s ease;
}

.btn-submit-verify:hover {
  background: #1e40af;
}

.form-status-banner {
  padding: 1rem;
  border-radius: 8px;
  margin-top: 1rem;
  font-size: 0.88rem;
  font-weight: 600;
}

.form-status-banner.success {
  background: #ecfdf5;
  color: #047857;
  border: 1px solid #a7f3d0;
}

.form-status-banner.error {
  background: #fef2f2;
  color: #dc2626;
  border: 1px solid #fecaca;
}

.verify-support-col img {
  width: 100%;
  height: auto;
  border-radius: 16px;
  box-shadow: 0 10px 30px -5px rgba(15, 23, 42, 0.08);
}

/* --- SECTION 13: HONEST TRUST STRIP --- */
.section-trust {
  padding: 80px 0;
}

.trust-pillars-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1.5rem;
}

@media (max-width: 1024px) {
  .trust-pillars-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 640px) {
  .trust-pillars-grid {
    grid-template-columns: 1fr;
  }
}

.trust-pillar-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  padding: 1.75rem;
  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
}

body.dark-theme .trust-pillar-card {
  background: #1e293b;
  border-color: #334155;
}

.pillar-icon {
  font-size: 1.75rem;
  margin-bottom: 0.75rem;
}

.pillar-title {
  font-size: 1.1rem;
  font-weight: 700;
  color: #0f172a;
  margin: 0 0 0.5rem 0;
}

body.dark-theme .pillar-title {
  color: #f8fafc;
}

.pillar-desc {
  font-size: 0.88rem;
  color: #64748b;
  line-height: 1.5;
  margin: 0;
}

body.dark-theme .pillar-desc {
  color: #94a3b8;
}

/* --- SECTION 14: GLOBAL FOOTER --- */
.site-footer {
  background: #0f172a;
  color: #cbd5e1;
  padding: 80px 0 30px 0;
  border-top: 1px solid #1e293b;
}

.footer-container {
  max-width: 1320px;
  margin: 0 auto;
  padding: 0 32px;
}

@media (max-width: 768px) {
  .footer-container {
    padding: 0 16px;
  }
}

.footer-main-grid {
  display: grid;
  grid-template-columns: 1.5fr repeat(5, 1fr);
  gap: 2.5rem;
  margin-bottom: 3.5rem;
}

@media (max-width: 1100px) {
  .footer-main-grid {
    grid-template-columns: repeat(3, 1fr);
    gap: 2rem;
  }
  .footer-brand-col {
    grid-column: 1 / -1;
  }
}

@media (max-width: 640px) {
  .footer-main-grid {
    grid-template-columns: 1fr;
  }
}

.footer-brand-col .brand-wordmark {
  color: #ffffff;
}

.footer-tagline-text {
  font-size: 0.85rem;
  font-weight: 700;
  color: #ffffff;
  margin-top: 0.5rem;
}

.footer-descriptor-text {
  font-size: 0.75rem;
  color: #94a3b8;
  margin-bottom: 0.75rem;
}

.footer-brand-bio {
  font-size: 0.85rem;
  color: #94a3b8;
  line-height: 1.55;
  margin-bottom: 1rem;
}

.footer-honest-facts {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
  font-size: 0.8rem;
  color: #38bdf8;
  font-weight: 600;
}

.footer-col-title {
  font-size: 0.95rem;
  font-weight: 700;
  color: #ffffff;
  margin-bottom: 1.25rem;
}

.footer-links {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
}

.footer-links a {
  color: #94a3b8;
  font-size: 0.85rem;
  text-decoration: none;
  transition: color 0.15s ease;
}

.footer-links a:hover {
  color: #ffffff;
}

.footer-sub-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 2rem;
  border-top: 1px solid #1e293b;
  font-size: 0.82rem;
  color: #64748b;
  flex-wrap: wrap;
  gap: 1rem;
}

.footer-legal-row {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.footer-demo-note {
  background: rgba(245, 158, 11, 0.15);
  color: #f59e0b;
  padding: 2px 8px;
  border-radius: 4px;
  font-weight: 600;
  font-size: 0.75rem;
}

.made-in-india-badge {
  color: #94a3b8;
}

.footer-legal-links {
  display: flex;
  align-items: center;
  gap: 1.25rem;
}

.footer-legal-links a {
  color: #94a3b8;
  text-decoration: none;
}

.footer-legal-links a:hover {
  color: #ffffff;
}

/* --- SECTION 15: COOKIE CONSENT BAR --- */
.cookie-consent-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: #0f172a;
  border-top: 1px solid #334155;
  color: #ffffff;
  padding: 1rem 0;
  z-index: 2000;
  box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.3);
}

.cookie-bar-inner {
  max-width: 1320px;
  margin: 0 auto;
  padding: 0 32px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1.5rem;
  flex-wrap: wrap;
}

@media (max-width: 768px) {
  .cookie-bar-inner {
    padding: 0 16px;
  }
}

.cookie-bar-text {
  font-size: 0.88rem;
  color: #cbd5e1;
  flex: 1;
  min-width: 280px;
  line-height: 1.45;
}

.cookie-bar-actions {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  flex-wrap: wrap;
}

.btn-cookie-action {
  padding: 0.5rem 1rem;
  border-radius: 9999px;
  font-size: 0.84rem;
  font-weight: 700;
  cursor: pointer;
  border: none;
  transition: all 0.15s ease;
}

.btn-cookie-customise {
  background: #334155;
  color: #ffffff;
}

.btn-cookie-customise:hover {
  background: #475569;
}

.btn-cookie-reject {
  background: transparent;
  color: #94a3b8;
  border: 1px solid #475569;
}

.btn-cookie-reject:hover {
  color: #ffffff;
  border-color: #cbd5e1;
}

.btn-cookie-accept {
  background: #1d4ed8;
  color: #ffffff;
}

.btn-cookie-accept:hover {
  background: #1e40af;
}

.cookie-pref-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.75rem 0;
  border-bottom: 1px solid #e2e8f0;
}

body.dark-theme .cookie-pref-item {
  border-bottom-color: #334155;
}

/* Modal Large */
.modal-large-card {
  max-width: 640px !important;
}

"""

with open("templates/styles.css", "a", encoding="utf-8") as f:
    f.write(new_css)

print(f"Appended redesign CSS tokens successfully ({len(new_css)} bytes).")
