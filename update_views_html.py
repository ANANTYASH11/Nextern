"""
Updates templates/views.html with the complete rebuilt Header, view-home, Footer,
Cookie banner, and Modals, maintaining all other SPA views.
"""

import re

# Read current views.html
with open("templates/views.html", "r", encoding="utf-8") as f:
    content = f.read()

# 1. New Header (Replaces top announcement strip and main navbar up to <div class="drawer-overlay")
new_header = """  <!-- TOP ANNOUNCEMENT & SAFETY TICKER STRIP -->
  <aside class="announcement-strip" id="global-announcement-strip">
    <div class="announcement-inner">
      <span class="pulse-dot"></span>
      <span class="announcement-tag" id="t-ticker-tag">Live Scam Alert</span>
      <span class="announcement-text" id="announcement-dynamic-text">
        Scam alert: Tele-callers demanding ₹2,500 security deposit for "WFH Typing" internships flagged on WhatsApp.
      </span>
      <a href="/scam-guide" onclick="routeLink(event, '/scam-guide')" class="announcement-link" id="t-ticker-guide">Read Defense Guide &rarr;</a>
      <button class="announcement-dismiss-btn" id="btn-dismiss-scam-alert" onclick="dismissScamAlert()" title="Dismiss Alert" aria-label="Dismiss Alert">✕</button>
    </div>
  </aside>

  <!-- SOLID WHITE GLOBAL HEADER (Hides on scroll down, returns on scroll up) -->
  <header class="site-header" id="main-site-header">
    <div class="header-container">
      <div class="header-inner">
        <!-- Logo (Mark + Wordmark ONLY. No tagline in header lockup) -->
        <a class="brand-wrap" href="/" onclick="routeLink(event, '/')" aria-label="Nextern Home">
          <div class="brand-badge-logo" aria-hidden="true">
            <svg width="22" height="22" viewBox="0 0 28 28" fill="none">
              <path d="M6 22V6" stroke="currentColor" stroke-width="3.2" stroke-linecap="round"/>
              <path d="M6 6L15 19.5L23.5 7" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <span class="brand-wordmark">nextern</span>
        </a>

        <!-- 5 Mega-Menu Navigation Links (Desktop >= 1100px) -->
        <nav class="primary-nav desktop-only" aria-label="Main Navigation">
          <!-- 1. Product Mega-Menu -->
          <div class="nav-item has-mega-menu">
            <button class="nav-item-btn" type="button" aria-expanded="false" aria-haspopup="true">
              <span>Product</span>
              <svg class="chevron-icon" width="10" height="10" viewBox="0 0 256 256" fill="currentColor"><path d="M216.49,104.49l-80,80a12,12,0,0,1-17,0l-80-80a12,12,0,0,1,17-17L128,159l71.51-71.52a12,12,0,0,1,17,17Z"></path></svg>
            </button>
            <div class="mega-panel mega-panel-product">
              <div class="mega-panel-grid product-grid">
                <!-- Left: Feature Rows -->
                <div class="product-features-col">
                  <div class="mega-col-label">Nextern Verification Features</div>
                  <div class="feature-menu-list">
                    <a href="/check" class="feature-row-item" onclick="routeLink(event, '/check')">
                      <span class="menu-icon-box color-blue">🔍</span>
                      <span class="feature-row-text">
                        <strong class="menu-row-title">Risk Scanner</strong>
                        <span class="menu-row-desc">Instant 20+ scam heuristic checks on job links & descriptions</span>
                      </span>
                    </a>
                    <a href="/check" class="feature-row-item" onclick="routeLink(event, '/check')">
                      <span class="menu-icon-box color-cyan">🌐</span>
                      <span class="feature-row-text">
                        <strong class="menu-row-title">Domain Intelligence</strong>
                        <span class="menu-row-desc">WHOIS age, spoofing detection & corporate MX record verification</span>
                      </span>
                    </a>
                    <a href="/check" class="feature-row-item" onclick="routeLink(event, '/check')">
                      <span class="menu-icon-box color-emerald">📄</span>
                      <span class="feature-row-text">
                        <strong class="menu-row-title">Offer Letter Checker</strong>
                        <span class="menu-row-desc">Deep-scan appointment letters for deposit and training fee traps</span>
                      </span>
                    </a>
                    <a href="/internships" class="feature-row-item" onclick="routeLink(event, '/internships')">
                      <span class="menu-icon-box color-purple">🎓</span>
                      <span class="feature-row-text">
                        <strong class="menu-row-title">Senior Reviews</strong>
                        <span class="menu-row-desc">Authentic placement feedback with verified stipends and PPOs</span>
                      </span>
                    </a>
                    <a href="/tracker" class="feature-row-item" onclick="routeLink(event, '/tracker')">
                      <span class="menu-icon-box color-amber">📋</span>
                      <span class="feature-row-text">
                        <strong class="menu-row-title">Application Tracker</strong>
                        <span class="menu-row-desc">Manage your applications from draft to verified offer letter</span>
                      </span>
                    </a>
                    <a href="/prep" class="feature-row-item" onclick="routeLink(event, '/prep')">
                      <span class="menu-icon-box color-rose">💡</span>
                      <span class="feature-row-text">
                        <strong class="menu-row-title">Interview Prep (152 Qs)</strong>
                        <span class="menu-row-desc">Curated technical questions asked at genuine hiring companies</span>
                      </span>
                    </a>
                  </div>
                  <a href="/#features" class="mega-view-all-btn" onclick="scrollToSection('section-features')">
                    <span>View All Verification Features</span> &rarr;
                  </a>
                </div>

                <!-- Right: Two Image Cards for Extension & Bot -->
                <div class="product-cards-col">
                  <div class="mega-col-label">Tools & Extensions</div>
                  <div class="product-image-card" onclick="openExtensionModal()">
                    <img src="/static/mockups/tool_extension.svg" alt="Nextern Browser Extension" width="220" height="110" loading="lazy">
                    <div class="image-card-body">
                      <div class="image-card-title">Browser Extension</div>
                      <div class="image-card-desc">Real-time scam detection inside Nexus Careers, Internshala & CampusLink Jobs</div>
                      <span class="image-card-link">Try Live Demo &rarr;</span>
                    </div>
                  </div>

                  <div class="product-image-card" onclick="openBotModal()">
                    <img src="/static/mockups/tool_bot.svg" alt="Nextern Bot" width="220" height="110" loading="lazy">
                    <div class="image-card-body">
                      <div class="image-card-title">Nextern Bot</div>
                      <div class="image-card-desc">Forward WhatsApp & Telegram offers for 10-second analysis</div>
                      <span class="image-card-link">Launch Bot Simulator &rarr;</span>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Bottom Trust Strip -->
              <div class="mega-footer-strip">
                <div class="mega-trust-item">
                  <span class="trust-check-icon">✓</span> 100% Free For Students
                </div>
                <div class="mega-trust-item">
                  <span class="trust-check-icon">✓</span> Zero Resume Selling
                </div>
                <div class="mega-trust-item">
                  <span class="trust-check-icon">✓</span> Verified Alumni Reviews
                </div>
                <div class="mega-trust-item">
                  <span class="trust-check-icon">✓</span> 24h Organiser Appeals
                </div>
              </div>
            </div>
          </div>

          <!-- 2. Opportunities Mega-Menu -->
          <div class="nav-item has-mega-menu">
            <button class="nav-item-btn" type="button" aria-expanded="false" aria-haspopup="true">
              <span>Opportunities</span>
              <svg class="chevron-icon" width="10" height="10" viewBox="0 0 256 256" fill="currentColor"><path d="M216.49,104.49l-80,80a12,12,0,0,1-17,0l-80-80a12,12,0,0,1,17-17L128,159l71.51-71.52a12,12,0,0,1,17,17Z"></path></svg>
            </button>
            <div class="mega-panel mega-panel-opps">
              <div class="mega-col-label">Browse By Opportunity Type</div>
              <div class="opps-menu-grid">
                <a href="/internships" class="opp-menu-row" onclick="routeLink(event, '/internships')">
                  <span class="opp-icon">💼</span>
                  <div>
                    <div class="opp-title">Internships <span class="opp-badge" id="nav-count-internships">60</span></div>
                    <div class="opp-desc">Paid college & off-campus roles with verified stipends</div>
                  </div>
                </a>
                <a href="/jobs" class="opp-menu-row" onclick="routeLink(event, '/jobs')">
                  <span class="opp-icon">🚀</span>
                  <div>
                    <div class="opp-title">Jobs <span class="opp-badge" id="nav-count-jobs">40</span></div>
                    <div class="opp-desc">Fresher & early-career CTC opportunities with direct HRs</div>
                  </div>
                </a>
                <a href="/hackathons" class="opp-menu-row" onclick="routeLink(event, '/hackathons')">
                  <span class="opp-icon">💻</span>
                  <div>
                    <div class="opp-title">Hackathons <span class="opp-badge" id="nav-count-hackathons">30</span></div>
                    <div class="opp-desc">Verified prize pools, team matchmaking & live rounds</div>
                  </div>
                </a>
                <a href="/competitions" class="opp-menu-row" onclick="routeLink(event, '/competitions')">
                  <span class="opp-icon">🏆</span>
                  <div>
                    <div class="opp-title">Competitions <span class="opp-badge">20</span></div>
                    <div class="opp-desc">Case studies, coding contests, quizzes & design sprints</div>
                  </div>
                </a>
                <a href="/scholarships" class="opp-menu-row" onclick="routeLink(event, '/scholarships')">
                  <span class="opp-icon">🎓</span>
                  <div>
                    <div class="opp-title">Scholarships <span class="opp-badge">15</span></div>
                    <div class="opp-desc">Government & institutional fee waivers and grants</div>
                  </div>
                </a>
                <a href="/workshops" class="opp-menu-row" onclick="routeLink(event, '/workshops')">
                  <span class="opp-icon">💡</span>
                  <div>
                    <div class="opp-title">Workshops <span class="opp-badge">15</span></div>
                    <div class="opp-desc">Hands-on masterclasses and technical bootcamps</div>
                  </div>
                </a>
                <a href="/mentorships" class="opp-menu-row" onclick="routeLink(event, '/mentorships')">
                  <span class="opp-icon">🤝</span>
                  <div>
                    <div class="opp-title">Mentorships <span class="opp-badge">10</span></div>
                    <div class="opp-desc">1:1 guidance from verified industry engineers</div>
                  </div>
                </a>
                <a href="/courses" class="opp-menu-row" onclick="routeLink(event, '/courses')">
                  <span class="opp-icon">📚</span>
                  <div>
                    <div class="opp-title">Certifications <span class="opp-badge">10</span></div>
                    <div class="opp-desc">Validated skills and verified certificate legitimacy</div>
                  </div>
                </a>
              </div>
              <a href="/internships" class="mega-view-all-btn" onclick="routeLink(event, '/internships')">
                <span>Explore All 200+ Opportunities</span> &rarr;
              </a>
            </div>
          </div>

          <!-- 3. Resources Mega-Menu -->
          <div class="nav-item has-mega-menu">
            <button class="nav-item-btn" type="button" aria-expanded="false" aria-haspopup="true">
              <span>Resources</span>
              <svg class="chevron-icon" width="10" height="10" viewBox="0 0 256 256" fill="currentColor"><path d="M216.49,104.49l-80,80a12,12,0,0,1-17,0l-80-80a12,12,0,0,1,17-17L128,159l71.51-71.52a12,12,0,0,1,17,17Z"></path></svg>
            </button>
            <div class="mega-panel mega-panel-resources">
              <div class="resources-grid">
                <!-- Col 1: Templates -->
                <div class="resource-col">
                  <div class="mega-col-label">Templates & Checklists</div>
                  <div class="res-list">
                    <a href="/scam-guide#template-offer" class="res-link" onclick="routeLink(event, '/scam-guide')">
                      <span class="res-icon">📄</span> Offer Letter Verification Checklist
                    </a>
                    <a href="/scam-guide#template-nda" class="res-link" onclick="routeLink(event, '/scam-guide')">
                      <span class="res-icon">📑</span> Intern Non-Disclosure Guide (NDA)
                    </a>
                    <a href="/scam-guide#template-stipend" class="res-link" onclick="routeLink(event, '/scam-guide')">
                      <span class="res-icon">💰</span> Stipend Payment & Escrow Proof
                    </a>
                    <a href="/scam-guide#template-noc" class="res-link" onclick="routeLink(event, '/scam-guide')">
                      <span class="res-icon">🏫</span> College NOC & Approval Format
                    </a>
                    <a href="/scam-guide#template-wfh" class="res-link" onclick="routeLink(event, '/scam-guide')">
                      <span class="res-icon">🏠</span> Remote Work Security Policy
                    </a>
                  </div>
                  <a href="/scam-guide" class="res-more-link" onclick="routeLink(event, '/scam-guide')">View all templates &rarr;</a>
                </div>

                <!-- Col 2: Free Tools (3 Trending Tags) -->
                <div class="resource-col">
                  <div class="mega-col-label">Free Tools</div>
                  <div class="res-list">
                    <a href="/check" class="res-link" onclick="routeLink(event, '/check')">
                      <span class="res-icon">⚡</span> 10s Scam Risk Calculator <span class="tag-trending">Trending</span>
                    </a>
                    <a href="/check" class="res-link" onclick="routeLink(event, '/check')">
                      <span class="res-icon">🌐</span> Domain Age & MX Inspector <span class="tag-trending">Trending</span>
                    </a>
                    <a href="/compare" class="res-link" onclick="routeLink(event, '/compare')">
                      <span class="res-icon">📊</span> Fair Stipend Benchmark <span class="tag-trending">Trending</span>
                    </a>
                    <a href="/check" class="res-link" onclick="routeLink(event, '/check')">
                      <span class="res-icon">🔍</span> Offer Predatory Clause Scanner
                    </a>
                    <a href="/prep" class="res-link" onclick="routeLink(event, '/prep')">
                      <span class="res-icon">🎯</span> Technical Mock Interview Evaluator
                    </a>
                  </div>
                  <a href="/check" class="res-more-link" onclick="routeLink(event, '/check')">View all free tools &rarr;</a>
                </div>

                <!-- Col 3: Glossary -->
                <div class="resource-col">
                  <div class="mega-col-label">Student Scam Glossary</div>
                  <div class="res-list">
                    <a href="/scam-guide#glossary-deposit" class="res-link" onclick="routeLink(event, '/scam-guide')">
                      <strong>Security Deposit Trap:</strong> Demanding upfront fees to start work.
                    </a>
                    <a href="/scam-guide#glossary-spoof" class="res-link" onclick="routeLink(event, '/scam-guide')">
                      <strong>Domain Spoofing:</strong> Fake HRs mimicking known tech brands.
                    </a>
                    <a href="/scam-guide#glossary-ghost" class="res-link" onclick="routeLink(event, '/scam-guide')">
                      <strong>Ghost Listing:</strong> Fictional jobs for resume harvesting.
                    </a>
                    <a href="/scam-guide#glossary-ppo" class="res-link" onclick="routeLink(event, '/scam-guide')">
                      <strong>PPO Conversion:</strong> Full-time offer validation criteria.
                    </a>
                  </div>
                  <a href="/scam-guide" class="res-more-link" onclick="routeLink(event, '/scam-guide')">Browse full glossary &rarr;</a>
                </div>
              </div>

              <!-- Strip: Need help choosing? -->
              <div class="resources-help-strip">
                <div class="help-strip-text">
                  <strong>Need help verifying an internship?</strong> Paste any offer letter or job link for instant automated evaluation.
                </div>
                <a href="/check" class="btn-help-strip" onclick="routeLink(event, '/check')">Verify an Offer Free &rarr;</a>
              </div>
            </div>
          </div>

          <!-- 4. Domains Mega-Menu -->
          <div class="nav-item has-mega-menu">
            <button class="nav-item-btn" type="button" aria-expanded="false" aria-haspopup="true">
              <span>Domains</span>
              <svg class="chevron-icon" width="10" height="10" viewBox="0 0 256 256" fill="currentColor"><path d="M216.49,104.49l-80,80a12,12,0,0,1-17,0l-80-80a12,12,0,0,1,17-17L128,159l71.51-71.52a12,12,0,0,1,17,17Z"></path></svg>
            </button>
            <div class="mega-panel mega-panel-domains">
              <div class="mega-col-label">Explore by Professional Track</div>
              <div class="domains-menu-grid">
                <a href="/internships" class="domain-menu-item" onclick="routeLink(event, '/internships')">
                  <span class="domain-icon">💻</span>
                  <div>
                    <div class="domain-title">Software & Engineering</div>
                    <div class="domain-meta">Frontend, Backend, Full Stack & DevOps</div>
                  </div>
                </a>
                <a href="/internships" class="domain-menu-item" onclick="routeLink(event, '/internships')">
                  <span class="domain-icon">🤖</span>
                  <div>
                    <div class="domain-title">AI & Data Science</div>
                    <div class="domain-meta">Machine Learning, NLP & Analytics</div>
                  </div>
                </a>
                <a href="/internships" class="domain-menu-item" onclick="routeLink(event, '/internships')">
                  <span class="domain-icon">🚀</span>
                  <div>
                    <div class="domain-title">Product Management</div>
                    <div class="domain-meta">Strategy, Roadmaps & Metrics</div>
                  </div>
                </a>
                <a href="/internships" class="domain-menu-item" onclick="routeLink(event, '/internships')">
                  <span class="domain-icon">🎨</span>
                  <div>
                    <div class="domain-title">UI/UX & Product Design</div>
                    <div class="domain-meta">Design Systems, Figma & Prototyping</div>
                  </div>
                </a>
                <a href="/internships" class="domain-menu-item" onclick="routeLink(event, '/internships')">
                  <span class="domain-icon">🛡️</span>
                  <div>
                    <div class="domain-title">Cybersecurity & Cloud</div>
                    <div class="domain-meta">Pen-testing, AppSec & Threat Intel</div>
                  </div>
                </a>
                <a href="/internships" class="domain-menu-item" onclick="routeLink(event, '/internships')">
                  <span class="domain-icon">📈</span>
                  <div>
                    <div class="domain-title">Finance & Quant</div>
                    <div class="domain-meta">Algorithmic Trading & Risk Analytics</div>
                  </div>
                </a>
              </div>
            </div>
          </div>

          <!-- 5. Company Mega-Menu -->
          <div class="nav-item has-mega-menu">
            <button class="nav-item-btn" type="button" aria-expanded="false" aria-haspopup="true">
              <span>Company</span>
              <svg class="chevron-icon" width="10" height="10" viewBox="0 0 256 256" fill="currentColor"><path d="M216.49,104.49l-80,80a12,12,0,0,1-17,0l-80-80a12,12,0,0,1,17-17L128,159l71.51-71.52a12,12,0,0,1,17,17Z"></path></svg>
            </button>
            <div class="mega-panel mega-panel-company">
              <div class="mega-col-label">About Nextern</div>
              <div class="company-menu-grid">
                <a href="/#trust" class="company-menu-item" onclick="scrollToSection('section-trust')">
                  <div class="comp-item-title">Our Trust Philosophy</div>
                  <div class="comp-item-desc">Why we built an open verification engine for Indian students</div>
                </a>
                <a href="/companies" class="company-menu-item" onclick="routeLink(event, '/companies')">
                  <div class="comp-item-title">Verified Hiring Partners</div>
                  <div class="comp-item-desc">Browse companies with verified recruiters and clean stipend records</div>
                </a>
                <a href="/#verification-form" class="company-menu-item" onclick="scrollToSection('section-verify-form')">
                  <div class="comp-item-title">For Organisers</div>
                  <div class="comp-item-desc">Get your organisation verified and reach genuine student talent</div>
                </a>
                <a href="/scam-guide" class="company-menu-item" onclick="routeLink(event, '/scam-guide')">
                  <div class="comp-item-title">Moderation & Appeals Policy</div>
                  <div class="comp-item-desc">How our human review desk handles disputes and reviews within 24h</div>
                </a>
              </div>
            </div>
          </div>
        </nav>

        <!-- Right Side Actions: "/" Search Trigger + Primary "Check a listing" Button -->
        <div class="header-actions">
          <!-- "/" Command Palette Trigger -->
          <button class="nav-search-trigger" id="btn-search-trigger" onclick="openCommandPalette()" title="Search Opportunities (Press /)" aria-label="Search Opportunities">
            <svg width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.607 10.607z" /></svg>
            <span class="desktop-only">Search</span>
            <kbd class="desktop-only">/</kbd>
          </button>

          <!-- Single Primary Action Button: "Check a listing" -->
          <a href="/check" class="btn-check-listing-nav" id="btn-header-check-listing" onclick="routeLink(event, '/check')">
            Check a listing
          </a>

          <!-- Mobile Hamburger Toggle (< 1100px) -->
          <button class="mobile-hamburger-btn mobile-only" id="mobile-hamburger-btn" onclick="toggleMobileDrawer()" title="Open Navigation Menu" aria-label="Open Navigation Menu">
            <svg width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M3.75 6.75h16.5M3.75 12h16.5m-16.5 5.25h16.5" /></svg>
          </button>
        </div>
      </div>
    </div>
  </header>
"""

# Replace from start up to <div class="drawer-overlay"
idx_overlay = content.find('<!-- BACKDROP OVERLAY FOR SLIDE-OUT DRAWERS -->')
if idx_overlay != -1:
    content = new_header + "\n\n  " + content[idx_overlay:]
else:
    print("WARNING: overlay not found, replacing top manually")

# 2. Update Command Palette to have Trending Searches and Keyboard Arrow navigation
cmd_start = content.find('<!-- COMMAND PALETTE OVERLAY')
cmd_end = content.find('<!-- BACKDROP OVERLAY FOR SLIDE-OUT DRAWERS -->')
new_cmd = """<!-- COMMAND PALETTE OVERLAY (Triggered on search button click or '/') -->
  <div class="cmd-palette-backdrop" id="command-palette-backdrop" onclick="closeCommandPalette(event)" role="dialog" aria-modal="true" aria-label="Search Opportunities">
    <div class="cmd-palette-card" onclick="event.stopPropagation()">
      <div class="cmd-palette-search-row">
        <svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.607 10.607z" /></svg>
        <input type="text" id="cmd-palette-input" class="cmd-palette-input" placeholder="Search roles, hackathons, organizers..." autocomplete="off" oninput="handleCommandPaletteSearch(this.value)" onkeydown="handleCommandPaletteKey(event)" />
        <button class="cmd-close-btn" onclick="closeCommandPalette()" aria-label="Close search">✕</button>
      </div>
      <div class="cmd-palette-body">
        <!-- Trending Searches moved from Hero -->
        <div class="cmd-section" id="cmd-trending-section">
          <div class="cmd-section-heading">Trending Searches</div>
          <div class="cmd-chips-row">
            <button class="cmd-chip" onclick="executeCommandPaletteQuery('Remote React')">Remote React</button>
            <button class="cmd-chip" onclick="executeCommandPaletteQuery('AI & Machine Learning')">AI & Machine Learning</button>
            <button class="cmd-chip" onclick="executeCommandPaletteQuery('GSoC 2026')">GSoC 2026</button>
            <button class="cmd-chip" onclick="executeCommandPaletteQuery('Cybersecurity Hackathon')">Cybersecurity Hackathon</button>
            <button class="cmd-chip" onclick="executeCommandPaletteQuery('Stipend ₹30,000+')">Stipend ₹30k+</button>
          </div>
        </div>

        <div class="cmd-section">
          <div class="cmd-section-heading" id="cmd-results-heading">Suggested by Role & Skill</div>
          <div class="cmd-results-list" id="cmd-results-list">
            <div class="cmd-result-item" tabindex="0" onclick="executeCommandPaletteQuery('Full Stack Developer')">
              <span>💻 Full Stack Developer <small style="color:var(--text-muted);">(Engineering)</small></span>
              <span class="badge-genuine-sm">Verified</span>
            </div>
            <div class="cmd-result-item" tabindex="0" onclick="executeCommandPaletteQuery('Data Science Intern')">
              <span>📊 Data Science Intern <small style="color:var(--text-muted);">(AI / ML)</small></span>
              <span class="badge-genuine-sm">Verified</span>
            </div>
            <div class="cmd-result-item" tabindex="0" onclick="executeCommandPaletteQuery('Cybersecurity Hackathon')">
              <span>🏆 AI Defense Hackathon <small style="color:var(--text-muted);">(Prizes ₹2.5L)</small></span>
              <span class="badge-genuine-sm">Verified</span>
            </div>
            <div class="cmd-result-item" tabindex="0" onclick="navigateTo('/check')">
              <span>🔍 Scan a Job URL or Offer Letter</span>
              <span class="badge-genuine-sm">Free Tool</span>
            </div>
            <div class="cmd-result-item" tabindex="0" onclick="navigateTo('/prep')">
              <span>💡 152 Technical Interview Questions</span>
              <span class="badge-genuine-sm">Prep Bank</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
"""

# 3. New Complete 14-Section Home Page (Replaces <section id="view-home" class="app-view">...</section>)
new_home = """    <!-- =======================================================================
         1. DEDICATED NEXTERN HOME LANDING PAGE VIEW ( / )
         Exact section order & spacing rhythm matching reference AttendHRM
         ======================================================================= -->
    <section id="view-home" class="app-view">
      
      <!-- SECTION 2: HERO -->
      <section class="section-hero" id="section-hero">
        <div class="section-container hero-container">
          <div class="hero-grid">
            <!-- Left Hero Content -->
            <div class="hero-content-col">
              <h1 class="hero-display-headline">
                Know it's real<br>
                <span class="hero-highlight-text">before you apply.</span>
              </h1>
              <p class="hero-lead-text">
                Verified internships, jobs and hackathons. Instant scam detection, corporate domain checks, and senior placement proof before you invest your time.
              </p>
              
              <!-- Two Hero Buttons -->
              <div class="hero-actions-row">
                <a href="/check" class="btn-hero-primary" onclick="routeLink(event, '/check')">
                  Check a listing free
                </a>
                <button type="button" class="btn-hero-secondary" onclick="scrollToSection('section-pipeline')">
                  <span>See how it works</span>
                  <svg width="14" height="14" viewBox="0 0 256 256" fill="currentColor"><path d="M224.49,136.49l-72,72a12,12,0,0,1-17-17L187,140H40a12,12,0,0,1,0-24H187L135.51,64.48a12,12,0,0,1,17-17l72,72A12,12,0,0,1,224.49,136.49Z"></path></svg>
                </button>
              </div>

              <!-- Real Rating Line from Review Table -->
              <div class="hero-rating-strip">
                <div class="hero-stars-row">
                  <span class="star-gold">★</span>
                  <span class="star-gold">★</span>
                  <span class="star-gold">★</span>
                  <span class="star-gold">★</span>
                  <span class="star-gold">★</span>
                </div>
                <div class="hero-rating-text">
                  <strong>4.8/5</strong> from <strong>170</strong> senior reviews &bull; <span>100% verified placement proof</span>
                </div>
              </div>
            </div>

            <!-- Right Hero Product Composite: Laptop + Overlapping Phone + 3D Scanner Scene -->
            <div class="hero-visual-col">
              <div class="product-composite-stage" id="product-composite-stage">
                <!-- 3D Listing-Card Scanner Scene Canvas Layered in Background -->
                <div class="hero-3d-scene-wrap" id="home-3d-wrap">
                  <canvas id="three-hero-canvas"></canvas>
                </div>

                <!-- Laptop Mockup (Dashboard) -->
                <div class="composite-laptop-frame" id="composite-laptop">
                  <div class="laptop-screen">
                    <img src="/static/mockups/hero_laptop_screen.svg" alt="Nextern Verified Dashboard on Laptop" width="720" height="460" loading="eager">
                  </div>
                  <div class="laptop-base"></div>
                </div>

                <!-- Phone Mockup (Scam Checker) Overlapping Bottom Right -->
                <div class="composite-phone-frame" id="composite-phone">
                  <div class="phone-screen">
                    <img src="/static/mockups/hero_phone_screen.svg" alt="Nextern Scam Checker on Phone" width="280" height="480" loading="eager">
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- SECTION 3: MARQUEE BAND (Listings checked from + Students from) -->
      <section class="section-marquee-band" id="section-marquee" aria-label="Sources and Universities">
        <div class="marquee-track-wrap">
          <div class="marquee-header-strip">
            <span class="marquee-pill-label">Listings checked from</span>
          </div>
          <div class="marquee-scroller" data-direction="left">
            <div class="marquee-inner">
              <span class="marquee-item">Internshala</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">CampusLink Jobs</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Nexus Careers Jobs</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">FoundersGuild</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Orbit Careers India</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Pioneer Ventures Jobs</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Naukri</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Glassdoor</span>
              <span class="marquee-dot">&bull;</span>
              <!-- Duplicate for seamless infinite loop -->
              <span class="marquee-item">Internshala</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">CampusLink Jobs</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Nexus Careers Jobs</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">FoundersGuild</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Orbit Careers India</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Pioneer Ventures Jobs</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Naukri</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Glassdoor</span>
            </div>
          </div>
        </div>

        <div class="marquee-track-wrap second-track">
          <div class="marquee-header-strip">
            <span class="marquee-pill-label alt">Students from</span>
          </div>
          <div class="marquee-scroller" data-direction="right">
            <div class="marquee-inner reverse">
              <span class="marquee-item">Northfield Institute of Technology</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">National Academy of Technology</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Deccan Information Institute</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Delhi University</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Anna University</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Metropolitan Engineering Institute</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">DTU Delhi</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">RVCE Bengaluru</span>
              <span class="marquee-dot">&bull;</span>
              <!-- Duplicate for seamless infinite loop -->
              <span class="marquee-item">Northfield Institute of Technology</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">National Academy of Technology</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Deccan Information Institute</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Delhi University</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Anna University</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">Metropolitan Engineering Institute</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">DTU Delhi</span>
              <span class="marquee-dot">&bull;</span>
              <span class="marquee-item">RVCE Bengaluru</span>
            </div>
          </div>
        </div>
      </section>

      <!-- SECTION 4: PAIN POINTS (Question headline, Subhead, Illustration left, 5 bullets right) -->
      <section class="section-pain-points" id="section-pain-points">
        <div class="section-container">
          <div class="section-heading-block">
            <h2 class="section-title">Is this how your internship search feels today?</h2>
            <p class="section-subhead">
              Ghost listings, fee extortion traps, disposable domains, and unpaid work drain weeks of student effort.
            </p>
          </div>

          <div class="pain-points-grid">
            <!-- Left Illustration -->
            <div class="pain-illustration-col">
              <img src="/static/mockups/pain_illustration.svg" alt="Unverified Trap vs Nextern Verified Flow" width="560" height="380" loading="lazy">
            </div>

            <!-- Right 5 Bullets -->
            <div class="pain-bullets-col">
              <div class="pain-bullet-item">
                <div class="bullet-icon-box danger">✕</div>
                <div class="bullet-text">
                  <h3 class="bullet-title">Unpaid 3-month "trials" disguised as internships</h3>
                  <p class="bullet-desc">Students write production features for free without mentorship, formal contracts, or promised return offers.</p>
                </div>
              </div>

              <div class="pain-bullet-item">
                <div class="bullet-icon-box danger">✕</div>
                <div class="bullet-text">
                  <h3 class="bullet-title">Upfront "security deposit" or training fee traps</h3>
                  <p class="bullet-desc">Recruiters demand ₹1,500 - ₹5,000 for training modules, laptop dispatch, or ID verification before joining.</p>
                </div>
              </div>

              <div class="pain-bullet-item">
                <div class="bullet-icon-box danger">✕</div>
                <div class="bullet-text">
                  <h3 class="bullet-title">Disposable domains and fake HR impersonators</h3>
                  <p class="bullet-desc">Domains registered 3 days ago impersonating Infosys, TCS, or startups with zero legitimate DNS records.</p>
                </div>
              </div>

              <div class="pain-bullet-item">
                <div class="bullet-icon-box danger">✕</div>
                <div class="bullet-text">
                  <h3 class="bullet-title">Ghost listings for data harvesting or college placement quotas</h3>
                  <p class="bullet-desc">Hundreds of resumes collected and sold to third-party telemarketers while no candidate ever gets hired.</p>
                </div>
              </div>

              <div class="pain-bullet-item">
                <div class="bullet-icon-box danger">✕</div>
                <div class="bullet-text">
                  <h3 class="bullet-title">Zero authentic senior feedback on stipend punctuality</h3>
                  <p class="bullet-desc">No way to know whether an employer actually pays on the 1st of the month until you have already invested 60 days.</p>
                </div>
              </div>

              <!-- One-line link to comparison hub -->
              <div class="pain-comparison-link-wrap">
                <a href="/compare" class="comparison-hub-link" onclick="routeLink(event, '/compare')">
                  <span>See how Nextern compares to traditional job boards</span> &rarr;
                </a>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- SECTION 5: THE PIPELINE (From listing to offer letter, fully verified. 5 steps joined by line) -->
      <section class="section-pipeline" id="section-pipeline">
        <div class="section-container">
          <div class="section-heading-block">
            <h2 class="section-title">From listing to offer letter, fully verified</h2>
            <p class="section-subhead">Five steps. Nothing to do by hand.</p>
          </div>

          <div class="pipeline-track-container">
            <!-- Connecting Line on Desktop -->
            <div class="pipeline-connector-line" aria-hidden="true"></div>

            <div class="pipeline-steps-grid">
              <!-- Step 01 -->
              <div class="pipeline-step-card" id="pipe-step-1" data-step="1">
                <div class="step-badge-num">01</div>
                <div class="step-card-content">
                  <div class="step-icon">📋</div>
                  <h3 class="step-heading">Listing</h3>
                  <p class="step-text">Paste any job link, Telegram post, or offer letter description into Nextern.</p>
                </div>
              </div>

              <!-- Step 02 -->
              <div class="pipeline-step-card" id="pipe-step-2" data-step="2">
                <div class="step-badge-num">02</div>
                <div class="step-card-content">
                  <div class="step-icon">🌐</div>
                  <h3 class="step-heading">Verify</h3>
                  <p class="step-text">Automated domain age checks, WHOIS registration, DNS MX records, and entity lookups.</p>
                </div>
              </div>

              <!-- Step 03 -->
              <div class="pipeline-step-card" id="pipe-step-3" data-step="3">
                <div class="step-badge-num">03</div>
                <div class="step-card-content">
                  <div class="step-icon">🛡️</div>
                  <h3 class="step-heading">Score</h3>
                  <p class="step-text">0 to 100 risk score generated across 20+ scam patterns with explainable red-flag disclosures.</p>
                </div>
              </div>

              <!-- Step 04 -->
              <div class="pipeline-step-card" id="pipe-step-4" data-step="4">
                <div class="step-badge-num">04</div>
                <div class="step-card-content">
                  <div class="step-icon">🎓</div>
                  <h3 class="step-heading">Seniors</h3>
                  <p class="step-text">Cross-referenced with verified batch reviews from IITs, NITs, and top state engineering colleges.</p>
                </div>
              </div>

              <!-- Step 05 -->
              <div class="pipeline-step-card" id="pipe-step-5" data-step="5">
                <div class="step-badge-num">05</div>
                <div class="step-card-content">
                  <div class="step-icon">✓</div>
                  <h3 class="step-heading">Decide</h3>
                  <p class="step-text">Download your official verification PDF report or apply with confidence.</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- SECTION 6: "EVERYTHING YOU NEED TO APPLY SAFELY" (3x2 Grid with Screenshots) -->
      <section class="section-features" id="section-features">
        <div class="section-container">
          <div class="section-heading-block">
            <h2 class="section-title">Everything you need to apply safely</h2>
            <p class="section-subhead">
              Six verification tools built specifically for college students and early-career engineers.
            </p>
          </div>

          <div class="features-3x2-grid">
            <!-- Card 1: Risk Scanner -->
            <div class="feature-card">
              <div class="feature-card-screenshot">
                <img src="/static/mockups/feat_scanner.svg" alt="Risk Scanner Tool Mockup" width="400" height="240" loading="lazy">
              </div>
              <div class="feature-card-body">
                <h3 class="feature-title">Risk Scanner</h3>
                <p class="feature-desc">
                  Inspects pasted job descriptions against 20+ fraud patterns including upfront fees, typing scams, and anonymous recruiters.
                </p>
                <a href="/check" class="feature-explore-link" onclick="routeLink(event, '/check')">
                  <span>Explore Risk Scanner</span> &rarr;
                </a>
              </div>
            </div>

            <!-- Card 2: Domain Check -->
            <div class="feature-card">
              <div class="feature-card-screenshot">
                <img src="/static/mockups/feat_domain.svg" alt="Domain Intelligence Mockup" width="400" height="240" loading="lazy">
              </div>
              <div class="feature-card-body">
                <h3 class="feature-title">Domain Check</h3>
                <p class="feature-desc">
                  Flags spoofed recruiter domains, newly registered web hosts, and missing corporate email MX records in seconds.
                </p>
                <a href="/check" class="feature-explore-link" onclick="routeLink(event, '/check')">
                  <span>Explore Domain Intel</span> &rarr;
                </a>
              </div>
            </div>

            <!-- Card 3: Offer Letter Checker -->
            <div class="feature-card">
              <div class="feature-card-screenshot">
                <img src="/static/mockups/feat_offer.svg" alt="Offer Letter Checker Mockup" width="400" height="240" loading="lazy">
              </div>
              <div class="feature-card-body">
                <h3 class="feature-title">Offer Letter Checker</h3>
                <p class="feature-desc">
                  Scans appointment letters for predatory clauses, laptop deposit demands, and unpaid probation extensions before you sign.
                </p>
                <a href="/check" class="feature-explore-link" onclick="routeLink(event, '/check')">
                  <span>Explore Offer Verification</span> &rarr;
                </a>
              </div>
            </div>

            <!-- Card 4: Senior Reviews -->
            <div class="feature-card">
              <div class="feature-card-screenshot">
                <img src="/static/mockups/feat_reviews.svg" alt="Senior Reviews Mockup" width="400" height="240" loading="lazy">
              </div>
              <div class="feature-card-body">
                <h3 class="feature-title">Senior Reviews</h3>
                <p class="feature-desc">
                  Read unfiltered placement experiences from verified seniors confirming actual stipends, PPO rates, and mentorship quality.
                </p>
                <a href="/internships" class="feature-explore-link" onclick="routeLink(event, '/internships')">
                  <span>Explore Senior Reviews</span> &rarr;
                </a>
              </div>
            </div>

            <!-- Card 5: Application Tracker -->
            <div class="feature-card">
              <div class="feature-card-screenshot">
                <img src="/static/mockups/feat_tracker.svg" alt="Application Tracker Kanban Mockup" width="400" height="240" loading="lazy">
              </div>
              <div class="feature-card-body">
                <h3 class="feature-title">Application Tracker</h3>
                <p class="feature-desc">
                  Track your job applications across Saved, Applied, Interviewing, and Offer stages with risk scores visible on every card.
                </p>
                <a href="/tracker" class="feature-explore-link" onclick="routeLink(event, '/tracker')">
                  <span>Explore Application Tracker</span> &rarr;
                </a>
              </div>
            </div>

            <!-- Card 6: Interview Prep -->
            <div class="feature-card">
              <div class="feature-card-screenshot">
                <img src="/static/mockups/feat_prep.svg" alt="Interview Prep Bank Mockup" width="400" height="240" loading="lazy">
              </div>
              <div class="feature-card-body">
                <h3 class="feature-title">Interview Prep</h3>
                <p class="feature-desc">
                  Practice 152 verified technical questions across DSA, System Design, and Frontend asked by genuine hiring companies.
                </p>
                <a href="/prep" class="feature-explore-link" onclick="routeLink(event, '/prep')">
                  <span>Explore Interview Prep</span> &rarr;
                </a>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- SECTION 7: "OUR TOOLS" (Browser Extension + Nextern Bot) -->
      <section class="section-tools" id="section-tools">
        <div class="section-container">
          <div class="section-heading-block">
            <h2 class="section-title">Our tools</h2>
            <p class="section-subhead">Two working assistants that bring Nextern verification wherever you browse.</p>
          </div>

          <div class="tools-grid-2col">
            <!-- Tool 1: Browser Extension -->
            <div class="tool-large-card">
              <div class="tool-card-media">
                <img src="/static/mockups/tool_extension.svg" alt="Nextern Browser Extension Live Preview" width="540" height="320" loading="lazy">
              </div>
              <div class="tool-card-content">
                <div class="tool-badge">Browser Extension</div>
                <h3 class="tool-title">Nextern Extension</h3>
                <p class="tool-desc">
                  Scam detection right inside Nexus Careers, Internshala & CampusLink Jobs with instant trust ratings on every listing card.
                </p>
                <button type="button" class="btn-tool-action" onclick="openExtensionModal()">
                  <span>Know more</span> &rarr;
                </button>
              </div>
            </div>

            <!-- Tool 2: Nextern Bot -->
            <div class="tool-large-card">
              <div class="tool-card-media">
                <img src="/static/mockups/tool_bot.svg" alt="Nextern Bot Chat Simulation" width="540" height="320" loading="lazy">
              </div>
              <div class="tool-card-content">
                <div class="tool-badge alt">Telegram & WhatsApp Bot</div>
                <h3 class="tool-title">Nextern Bot</h3>
                <p class="tool-desc">
                  Forward any Telegram or WhatsApp internship listing to @nextern_verify_bot for instant 10-second heuristic analysis.
                </p>
                <button type="button" class="btn-tool-action" onclick="openBotModal()">
                  <span>Know more</span> &rarr;
                </button>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- SECTION 8: "BUILT FOR BOTH SIDES" (For students & For organisers) -->
      <section class="section-both-sides" id="section-both-sides">
        <div class="section-container">
          <div class="section-heading-block">
            <h2 class="section-title">Built for both sides</h2>
            <p class="section-subhead">Designed for students seeking safe careers and genuine organisers building high-trust teams.</p>
          </div>

          <div class="both-sides-grid">
            <!-- Panel 1: For students -->
            <div class="persona-panel">
              <div class="persona-header">
                <span class="persona-pill">For Students</span>
                <h3 class="persona-title">Apply with complete clarity</h3>
              </div>
              <ul class="persona-checklist">
                <li class="persona-check-item">
                  <span class="p-check-icon">✓</span>
                  <span><strong>100% verified opportunities:</strong> Zero unpaid trial traps or hidden training fees.</span>
                </li>
                <li class="persona-check-item">
                  <span class="p-check-icon">✓</span>
                  <span><strong>Scam protection guarantee:</strong> Automated heuristic and domain checks on every listing.</span>
                </li>
                <li class="persona-check-item">
                  <span class="p-check-icon">✓</span>
                  <span><strong>Authentic senior reviews:</strong> Real ratings and stipend payment punctuality from college seniors.</span>
                </li>
                <li class="persona-check-item">
                  <span class="p-check-icon">✓</span>
                  <span><strong>Zero placement fees:</strong> Completely free for college students and early-career applicants.</span>
                </li>
              </ul>
              <div class="persona-screenshot">
                <img src="/static/mockups/for_students.svg" alt="Nextern Student Dashboard" width="540" height="320" loading="lazy">
              </div>
            </div>

            <!-- Panel 2: For organisers -->
            <div class="persona-panel">
              <div class="persona-header">
                <span class="persona-pill alt">For Organisers</span>
                <h3 class="persona-title">Hire vetted talent with trust</h3>
              </div>
              <ul class="persona-checklist">
                <li class="persona-check-item">
                  <span class="p-check-icon">✓</span>
                  <span><strong>Verified organiser badge:</strong> Stand out with verified company credibility and high applicant trust.</span>
                </li>
                <li class="persona-check-item">
                  <span class="p-check-icon">✓</span>
                  <span><strong>Direct campus reach:</strong> Access pre-vetted student talent from IITs, NITs, and top state colleges.</span>
                </li>
                <li class="persona-check-item">
                  <span class="p-check-icon">✓</span>
                  <span><strong>3x higher response rates:</strong> Students apply faster when listings carry verified trust scores.</span>
                </li>
                <li class="persona-check-item">
                  <span class="p-check-icon">✓</span>
                  <span><strong>Fast 24-hour appeals:</strong> Direct human review desk to resolve any mistaken algorithmic flags.</span>
                </li>
              </ul>
              <div class="persona-screenshot">
                <img src="/static/mockups/for_organisers.svg" alt="Nextern Organiser Portal" width="540" height="320" loading="lazy">
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- SECTION 9: REVIEWS (Row of 5 review cards built from real seeded senior reviews) -->
      <section class="section-reviews" id="section-reviews">
        <div class="section-container">
          <div class="section-heading-block">
            <h2 class="section-title">Verified experiences from real seniors</h2>
            <p class="section-subhead">Genuine feedback from students across top engineering colleges who verified and joined.</p>
          </div>

          <div class="reviews-row-scroll">
            <!-- Review 1: Arjun Sharma -->
            <div class="review-card">
              <div class="review-card-top">
                <div class="review-author-avatar">AS</div>
                <div class="review-author-info">
                  <div class="review-author-name">Arjun Sharma</div>
                  <div class="review-author-meta">Northfield Institute of Technology (CSE '25)</div>
                </div>
                <span class="review-verified-badge">✓ Verified</span>
              </div>
              <div class="review-stars-row">★★★★★</div>
              <div class="review-outcome-pill">Outcome: PPO Converted &bull; ₹28,000/mo</div>
              <p class="review-quote-text">
                "Top tier engineering culture! Mentors took weekly 1-on-1s. Stipend was credited on the 1st of every month without a single delay. Received a full-time return offer."
              </p>
            </div>

            <!-- Review 2: Kavya Deshmukh -->
            <div class="review-card">
              <div class="review-card-top">
                <div class="review-author-avatar" style="background:#f3e8ff; color:#7c3aed;">KD</div>
                <div class="review-author-info">
                  <div class="review-author-name">Kavya Deshmukh</div>
                  <div class="review-author-meta">COEP Pune (IT '25)</div>
                </div>
                <span class="review-verified-badge">✓ Verified</span>
              </div>
              <div class="review-stars-row">★★★★★</div>
              <div class="review-outcome-pill">Outcome: Verified Genuine &bull; ₹28,000/mo</div>
              <p class="review-quote-text">
                "Very transparent hiring process. 1 round DSA and 1 round system design. Work was challenging and directly impacted production."
              </p>
            </div>

            <!-- Review 3: Rohan Verma -->
            <div class="review-card">
              <div class="review-card-top">
                <div class="review-author-avatar" style="background:#ecfdf5; color:#047857;">RV</div>
                <div class="review-author-info">
                  <div class="review-author-name">Rohan Verma</div>
                  <div class="review-author-meta">IIIT Hyderabad (CSE '25)</div>
                </div>
                <span class="review-verified-badge">✓ Verified</span>
              </div>
              <div class="review-stars-row">★★★★★</div>
              <div class="review-outcome-pill">Outcome: PPO Converted &bull; ₹32,000/mo</div>
              <p class="review-quote-text">
                "Learned an insane amount of Kubernetes production operations. Stipend paid sharp on time. Got pre-placement offer."
              </p>
            </div>

            <!-- Review 4: Devansh Nair -->
            <div class="review-card">
              <div class="review-card-top">
                <div class="review-author-avatar" style="background:#fef3c7; color:#b45309;">DN</div>
                <div class="review-author-info">
                  <div class="review-author-name">Devansh Nair</div>
                  <div class="review-author-meta">Imperial Science Institute (M&C '24)</div>
                </div>
                <span class="review-verified-badge">✓ Verified</span>
              </div>
              <div class="review-stars-row">★★★★★</div>
              <div class="review-outcome-pill">Outcome: PPO Converted &bull; ₹35,000/mo</div>
              <p class="review-quote-text">
                "Mathematical rigor at its best. Mentors reviewed my options backtesting models with great detail. Stipend credited on exact date."
              </p>
            </div>

            <!-- Review 5: Sneha Kulkarni -->
            <div class="review-card">
              <div class="review-card-top">
                <div class="review-author-avatar" style="background:#ffe4e6; color:#be123c;">SK</div>
                <div class="review-author-info">
                  <div class="review-author-name">Sneha Kulkarni</div>
                  <div class="review-author-meta">VJTI Mumbai (IT '25)</div>
                </div>
                <span class="review-verified-badge">✓ Verified</span>
              </div>
              <div class="review-stars-row">★★★★☆</div>
              <div class="review-outcome-pill">Outcome: Certificate Received &bull; ₹24,000/mo</div>
              <p class="review-quote-text">
                "Good React codebase. Code reviews were strict but helped me improve. Stipend was delayed by 3 days in the second month but fully cleared."
              </p>
            </div>
          </div>
        </div>
      </section>

      <!-- SECTION 10: FAQ ACCORDION (One open at a time + FAQPage Structured Data) -->
      <section class="section-faq" id="section-faq">
        <div class="section-container">
          <div class="section-heading-block">
            <h2 class="section-title">Questions Most Students & Organisers Ask First</h2>
            <p class="section-subhead">Clear answers on how verification works, how reviews are screened, and how to appeal.</p>
          </div>

          <div class="faq-accordion-container" id="faq-accordion-container">
            <!-- FAQ 1 -->
            <div class="faq-item active">
              <button class="faq-trigger" onclick="toggleFaqAccordion(this)">
                <span>What does "Likely Genuine", "Needs Caution", and "High Risk" mean?</span>
                <span class="faq-toggle-icon">−</span>
              </button>
              <div class="faq-content">
                <p>
                  Every opportunity is scored 0 to 100 by Nextern's automated heuristic engine. A score under 30 is <strong>Likely Genuine</strong> (registered corporate domain, official MX mail records, transparent stipend). Scores between 30 and 59 indicate <strong>Needs Caution</strong> (newly registered domain or unverified recruiter contact). Scores 60 and above are flagged as <strong>High Risk</strong> due to upfront fee demands, Telegram deposits, or fake offer letters.
                </p>
              </div>
            </div>

            <!-- FAQ 2 -->
            <div class="faq-item">
              <button class="faq-trigger" onclick="toggleFaqAccordion(this)">
                <span>Why does a High Risk listing never show a verified tick?</span>
                <span class="faq-toggle-icon">+</span>
              </button>
              <div class="faq-content">
                <p>
                  On Nextern, verified means verified. A verified badge only appears when an opportunity passes corporate domain authentication and has zero fee-extortion flags. High-risk listings are prominently badged in red with full red-flag explanations so students never fall into predatory traps.
                </p>
              </div>
            </div>

            <!-- FAQ 3 -->
            <div class="faq-item">
              <button class="faq-trigger" onclick="toggleFaqAccordion(this)">
                <span>What are the most common red flags detected in student listings?</span>
                <span class="faq-toggle-icon">+</span>
              </button>
              <div class="faq-content">
                <p>
                  The most common traps include upfront "training fees" or "laptop security deposits", demands to move the conversation from official email to anonymous WhatsApp or Telegram recruiters, domains registered under 30 days ago, and unrealistic data typing salaries (e.g. ₹40,000/month for basic captcha typing).
                </p>
              </div>
            </div>

            <!-- FAQ 4 -->
            <div class="faq-item">
              <button class="faq-trigger" onclick="toggleFaqAccordion(this)">
                <span>How does Nextern verify that senior reviews are authentic?</span>
                <span class="faq-toggle-icon">+</span>
              </button>
              <div class="faq-content">
                <p>
                  Reviews are submitted by verified students using their institutional college email (e.g. @iitb.ac.in, @nat-pilani.ac.in) or verified Nexus Careers credentials. Human moderators cross-reference offer letter dates and completion certificates before approving reviews.
                </p>
              </div>
            </div>

            <!-- FAQ 5 -->
            <div class="faq-item">
              <button class="faq-trigger" onclick="toggleFaqAccordion(this)">
                <span>How does the Browser Extension protect me on Nexus Careers & Internshala?</span>
                <span class="faq-toggle-icon">+</span>
              </button>
              <div class="faq-content">
                <p>
                  The Nextern Browser Extension reads the active listing page in your browser, evaluates the employer's domain age, checks for upfront fee language, and displays a color-coded verification pill directly alongside the apply button.
                </p>
              </div>
            </div>

            <!-- FAQ 6 -->
            <div class="faq-item">
              <button class="faq-trigger" onclick="toggleFaqAccordion(this)">
                <span>How does the Nextern Bot check Telegram and WhatsApp forwarded jobs?</span>
                <span class="faq-toggle-icon">+</span>
              </button>
              <div class="faq-content">
                <p>
                  Simply forward the raw recruiter text message or payment link to @nextern_verify_bot. The bot parses text spans, evaluates suspicious keywords, and replies within 10 seconds with a 0-100 risk score and clear safety instructions.
                </p>
              </div>
            </div>

            <!-- FAQ 7 -->
            <div class="faq-item">
              <button class="faq-trigger" onclick="toggleFaqAccordion(this)">
                <span>How do I get my company or hackathon verified as an organiser?</span>
                <span class="faq-toggle-icon">+</span>
              </button>
              <div class="faq-content">
                <p>
                  Submit your organisation details in the verification form below using your official corporate email. Our trust and safety team validates your domain and company registration within 24 hours and issues the verified organiser badge.
                </p>
              </div>
            </div>

            <!-- FAQ 8 -->
            <div class="faq-item">
              <button class="faq-trigger" onclick="toggleFaqAccordion(this)">
                <span>Can recruiters appeal if their opportunity was mistakenly flagged?</span>
                <span class="faq-toggle-icon">+</span>
              </button>
              <div class="faq-content">
                <p>
                  Yes! We maintain an active moderation appeal desk. Recruiters can submit corporate proof, explain their hiring process, and our human review team reviews appeals within 24 hours to update risk scores if appropriate.
                </p>
              </div>
            </div>

            <!-- FAQ 9 -->
            <div class="faq-item">
              <button class="faq-trigger" onclick="toggleFaqAccordion(this)">
                <span>Is Nextern completely free for college students?</span>
                <span class="faq-toggle-icon">+</span>
              </button>
              <div class="faq-content">
                <p>
                  Yes, 100% free forever. Students never pay to check listings, browse verified opportunities, read senior reviews, track applications, or practice interview questions.
                </p>
              </div>
            </div>
          </div>
        </div>

        <!-- FAQ Structured Data Schema for SEO -->
        <script type="application/ld+json">
        {
          "@context": "https://schema.org",
          "@type": "FAQPage",
          "mainEntity": [
            {
              "@type": "Question",
              "name": "What does Likely Genuine, Needs Caution, and High Risk mean on Nextern?",
              "acceptedAnswer": {
                "@type": "Answer",
                "text": "Every opportunity is scored 0 to 100 by Nextern's automated heuristic engine. A score under 30 is Likely Genuine, 30 to 59 is Needs Caution, and 60+ is flagged as High Risk due to upfront fee demands or disposable domains."
              }
            },
            {
              "@type": "Question",
              "name": "Why does a High Risk listing never show a verified tick?",
              "acceptedAnswer": {
                "@type": "Answer",
                "text": "A verified badge only appears when an opportunity passes corporate domain authentication and has zero fee-extortion flags."
              }
            },
            {
              "@type": "Question",
              "name": "Is Nextern completely free for college students?",
              "acceptedAnswer": {
                "@type": "Answer",
                "text": "Yes, Nextern is 100% free forever for students to search, verify listings, read senior reviews, and track applications."
              }
            }
          ]
        }
        </script>
      </section>

      <!-- SECTION 11: CTA BAND (Make your next move count. Check any internship in seconds. Free.) -->
      <section class="section-cta-band" id="section-cta-band">
        <div class="section-container">
          <div class="cta-band-card">
            <div class="cta-band-content">
              <h2 class="cta-band-headline">Make your next move count.</h2>
              <p class="cta-band-subhead">Check any internship in seconds. Free.</p>
              <div class="cta-band-actions">
                <a href="/check" class="btn-cta-band-primary" onclick="routeLink(event, '/check')">
                  Check a listing free
                </a>
                <a href="/internships" class="btn-cta-band-secondary" onclick="routeLink(event, '/internships')">
                  Explore 200+ Opportunities
                </a>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- SECTION 12: FORM SECTION ("Get your organisation verified" + Support Image) -->
      <section class="section-verify-form" id="section-verify-form">
        <div class="section-container">
          <div class="section-heading-block">
            <h2 class="section-title">Get your organisation verified</h2>
            <p class="section-subhead">
              Join 120+ verified hiring partners and campus organisers. Fast human turnaround within 24 hours.
            </p>
          </div>

          <div class="verify-form-grid">
            <!-- Left Form Column -->
            <div class="verify-form-card">
              <form id="org-verification-form" onsubmit="handleOrganisationVerifySubmit(event)">
                <div class="form-grid-2">
                  <div class="input-group">
                    <label class="input-label" for="org-input-name">Full Name *</label>
                    <input type="text" id="org-input-name" class="styled-input" placeholder="e.g. Priya Sharma" required>
                  </div>
                  <div class="input-group">
                    <label class="input-label" for="org-input-email">Work Email *</label>
                    <input type="email" id="org-input-email" class="styled-input" placeholder="recruiter@company.com" required>
                  </div>
                </div>

                <div class="form-grid-2">
                  <div class="input-group">
                    <label class="input-label" for="org-input-phone">Phone Number (with Country Code) *</label>
                    <input type="tel" id="org-input-phone" class="styled-input" placeholder="+91 98765 43210" required>
                  </div>
                  <div class="input-group">
                    <label class="input-label" for="org-input-company">Organisation / Company Name *</label>
                    <input type="text" id="org-input-company" class="styled-input" placeholder="e.g. PaySphere, Postman" required>
                  </div>
                </div>

                <div class="form-grid-2">
                  <div class="input-group">
                    <label class="input-label" for="org-input-city">City *</label>
                    <input type="text" id="org-input-city" class="styled-input" placeholder="e.g. Bengaluru, Pune, Delhi" required>
                  </div>
                  <div class="input-group">
                    <label class="input-label" for="org-input-role">Your Role *</label>
                    <select id="org-input-role" class="styled-input styled-select" required>
                      <option value="HR / Talent Acquisition">HR / Talent Acquisition</option>
                      <option value="Founder / Co-Founder">Founder / Co-Founder</option>
                      <option value="Campus Recruiter">Campus Recruiter</option>
                      <option value="Hackathon / Event Organiser">Hackathon / Event Organiser</option>
                      <option value="Engineering Manager">Engineering Manager</option>
                      <option value="Other">Other</option>
                    </select>
                  </div>
                </div>

                <div class="form-submit-row">
                  <button type="submit" class="btn-submit-verify" id="btn-org-verify-submit">
                    <span>Submit for Verification</span> &rarr;
                  </button>
                </div>

                <!-- Live Status Banner -->
                <div class="form-status-banner" id="org-verify-status" style="display: none;"></div>
              </form>
            </div>

            <!-- Right Support Contact Image & Details -->
            <div class="verify-support-col">
              <img src="/static/mockups/support_trust.svg" alt="Nextern Trust and Safety Desk" width="460" height="380" loading="lazy">
            </div>
          </div>
        </div>
      </section>

      <!-- SECTION 13: HONEST TRUST STRIP (No certification badges, honest policies) -->
      <section class="section-trust" id="section-trust">
        <div class="section-container">
          <div class="section-heading-block">
            <h2 class="section-title">How Nextern Works Honestly</h2>
            <p class="section-subhead">
              No invented customer counts, no fake SOC 2 or ISO badges, and no sponsored placement boosts.
            </p>
          </div>

          <div class="trust-pillars-grid">
            <div class="trust-pillar-card">
              <div class="pillar-icon">⚖️</div>
              <h3 class="pillar-title">How scoring works</h3>
              <p class="pillar-desc">
                Our automated engine evaluates 20+ signals including domain age via WHOIS, DNS MX validity, upfront fee keywords, and realistic stipend ranges.
              </p>
            </div>

            <div class="trust-pillar-card">
              <div class="pillar-icon">👥</div>
              <h3 class="pillar-title">How reviews are moderated</h3>
              <p class="pillar-desc">
                Every senior review is screened by human moderators verifying institutional college email domains (@iit, @nit) and genuine internship completion records.
              </p>
            </div>

            <div class="trust-pillar-card">
              <div class="pillar-icon">🔒</div>
              <h3 class="pillar-title">How your data is handled</h3>
              <p class="pillar-desc">
                Zero resume selling, zero telephone tracking, and zero advertising pixels. All your saved searches and tracker progress stay securely encrypted.
              </p>
            </div>

            <div class="trust-pillar-card">
              <div class="pillar-icon">🔄</div>
              <h3 class="pillar-title">How to appeal a wrong flag</h3>
              <p class="pillar-desc">
                Mistakes happen. Legitimate employers can submit official corporate proof through our appeal desk, reviewed by human moderators within 24 hours.
              </p>
            </div>
          </div>
        </div>
      </section>

    </section>
"""

# Replace view-home section
home_start = content.find('<section id="view-home"')
home_end = content.find('</section>', content.find('id="section-closing-cta"')) + len('</section>')
if home_start != -1 and home_end != -1:
    content = content[:home_start] + new_home + content[home_end:]
    print("Replaced view-home section successfully.")
else:
    print("WARNING: Could not locate home bounds, looking for section id view-home")

# 4. New Global Footer (Brand block, 5 link columns, social icons, app blocks, legal, demo data note)
new_footer = """  <!-- GLOBAL FOOTER (Matching reference layout rhythm) -->
  <footer class="site-footer" id="site-footer">
    <div class="footer-container">
      <div class="footer-main-grid">
        <!-- Brand Block -->
        <div class="footer-brand-col">
          <a class="brand-wrap brand-footer" href="/" onclick="routeLink(event, '/')">
            <div class="brand-badge-logo" aria-hidden="true">
              <svg width="22" height="22" viewBox="0 0 28 28" fill="none">
                <path d="M6 22V6" stroke="currentColor" stroke-width="3.2" stroke-linecap="round"/>
                <path d="M6 6L15 19.5L23.5 7" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </div>
            <span class="brand-wordmark">nextern</span>
          </a>
          <div class="footer-tagline-text">Make your next move count.</div>
          <div class="footer-descriptor-text">Verified internships, jobs and hackathons.</div>
          <p class="footer-brand-bio">
            Nextern checks internships, jobs and hackathons for scams and shows you what seniors actually experienced, so you can apply with confidence.
          </p>
          <ul class="footer-honest-facts">
            <li>✓ Built with open verification heuristics</li>
            <li>✓ Zero sponsored listings or paid rank boosts</li>
            <li>✓ 100% free for students across India</li>
          </ul>
        </div>

        <!-- Column 1: Product -->
        <div class="footer-nav-col">
          <div class="footer-col-title">Product</div>
          <ul class="footer-links">
            <li><a href="/check" onclick="routeLink(event, '/check')">Risk Scanner</a></li>
            <li><a href="/check" onclick="routeLink(event, '/check')">Domain Intel</a></li>
            <li><a href="/check" onclick="routeLink(event, '/check')">Offer Letter Checker</a></li>
            <li><a href="javascript:void(0)" onclick="openExtensionModal()">Browser Extension</a></li>
            <li><a href="javascript:void(0)" onclick="openBotModal()">Nextern Bot</a></li>
          </ul>
        </div>

        <!-- Column 2: Opportunities -->
        <div class="footer-nav-col">
          <div class="footer-col-title">Opportunities</div>
          <ul class="footer-links">
            <li><a href="/internships" onclick="routeLink(event, '/internships')">Verified Internships</a></li>
            <li><a href="/jobs" onclick="routeLink(event, '/jobs')">Early Career Jobs</a></li>
            <li><a href="/hackathons" onclick="routeLink(event, '/hackathons')">Hackathons & Teammates</a></li>
            <li><a href="/competitions" onclick="routeLink(event, '/competitions')">Case Competitions</a></li>
            <li><a href="/scholarships" onclick="routeLink(event, '/scholarships')">Student Scholarships</a></li>
          </ul>
        </div>

        <!-- Column 3: Compare -->
        <div class="footer-nav-col">
          <div class="footer-col-title">Compare</div>
          <ul class="footer-links">
            <li><a href="/compare" onclick="routeLink(event, '/compare')">Nextern vs Job Boards</a></li>
            <li><a href="/scam-guide" onclick="routeLink(event, '/scam-guide')">Scam Checklist</a></li>
            <li><a href="/check" onclick="routeLink(event, '/check')">Free Tools</a></li>
            <li><a href="/compare" onclick="routeLink(event, '/compare')">Stipend Benchmarks</a></li>
          </ul>
        </div>

        <!-- Column 4: Resources -->
        <div class="footer-nav-col">
          <div class="footer-col-title">Resources</div>
          <ul class="footer-links">
            <li><a href="/prep" onclick="routeLink(event, '/prep')">152 Interview Qs</a></li>
            <li><a href="/tracker" onclick="routeLink(event, '/tracker')">Application Tracker</a></li>
            <li><a href="/scam-guide" onclick="routeLink(event, '/scam-guide')">Scam Red Flags Guide</a></li>
            <li><a href="/scam-guide#glossary-deposit" onclick="routeLink(event, '/scam-guide')">Student Glossary</a></li>
          </ul>
        </div>

        <!-- Column 5: Company -->
        <div class="footer-nav-col">
          <div class="footer-col-title">Company</div>
          <ul class="footer-links">
            <li><a href="/#trust" onclick="scrollToSection('section-trust')">About Nextern</a></li>
            <li><a href="/companies" onclick="routeLink(event, '/companies')">Verified Employers</a></li>
            <li><a href="/#verification-form" onclick="scrollToSection('section-verify-form')">For Organisers</a></li>
            <li><a href="/scam-guide" onclick="routeLink(event, '/scam-guide')">Moderation Policy</a></li>
            <li><a href="mailto:verification@nextern.in">Contact Safety Desk</a></li>
          </ul>
        </div>
      </div>

      <!-- Footer Sub-bar with App badges, Social icons, Legal, Made in India & Demo Data note -->
      <div class="footer-sub-bar">
        <div class="footer-legal-row">
          <span>&copy; 2026 Nextern. All rights reserved.</span>
          <span class="footer-demo-note">Numbers on this site are demo data.</span>
          <span class="made-in-india-badge">🇮🇳 Made with care in India</span>
        </div>
        <div class="footer-legal-links">
          <a href="/scam-guide" onclick="routeLink(event, '/scam-guide')">Privacy Policy</a>
          <a href="/scam-guide" onclick="routeLink(event, '/scam-guide')">Terms of Service</a>
          <a href="javascript:void(0)" onclick="openCookiePrefsModal()">Cookie Preferences</a>
          <a href="mailto:verification@nextern.in">Security Disclosure</a>
        </div>
      </div>
    </div>
  </footer>

  <!-- SECTION 15: COOKIE CONSENT BAR & PREFERENCES MODAL -->
  <aside class="cookie-consent-bar" id="cookie-consent-bar" style="display: none;" role="region" aria-label="Cookie Consent">
    <div class="cookie-bar-inner">
      <div class="cookie-bar-text">
        <strong>Privacy First:</strong> Nextern uses essential cookies to save your opportunity filters, theme preferences, and verified session tokens. We never sell your personal information or track you across the web.
      </div>
      <div class="cookie-bar-actions">
        <button type="button" class="btn-cookie-action btn-cookie-customise" onclick="openCookiePrefsModal()">Customise</button>
        <button type="button" class="btn-cookie-action btn-cookie-reject" onclick="rejectAllCookies()">Reject All</button>
        <button type="button" class="btn-cookie-action btn-cookie-accept" onclick="acceptAllCookies()">Accept All</button>
      </div>
    </div>
  </aside>

  <!-- COOKIE PREFERENCES MODAL -->
  <div class="modal-backdrop" id="modal-cookie-prefs" style="display: none;" role="dialog" aria-modal="true" aria-label="Cookie Preferences">
    <div class="modal-card">
      <div class="modal-header">
        <h3 class="modal-title">Cookie Preferences</h3>
        <button class="modal-close-btn" onclick="closeCookiePrefsModal()">✕</button>
      </div>
      <div class="modal-body">
        <p class="text-muted" style="font-size: 0.88rem; margin-bottom: 1.25rem;">
          Control which local storage and cookie categories you allow. We do not use third-party advertising cookies.
        </p>

        <div class="cookie-pref-item">
          <div>
            <strong>Strictly Necessary</strong>
            <p style="font-size: 0.8rem; color: var(--text-muted); margin: 2px 0 0;">Required for application navigation, authentication tokens, and saved opportunities.</p>
          </div>
          <input type="checkbox" checked disabled title="Always Active">
        </div>

        <div class="cookie-pref-item" style="margin-top: 1rem;">
          <div>
            <strong>Application Preferences</strong>
            <p style="font-size: 0.8rem; color: var(--text-muted); margin: 2px 0 0;">Remembers dark mode preference, language selection, and Kanban board layout.</p>
          </div>
          <input type="checkbox" id="cookie-pref-settings" checked>
        </div>

        <div class="cookie-pref-item" style="margin-top: 1rem;">
          <div>
            <strong>Anonymous Performance Metrics</strong>
            <p style="font-size: 0.8rem; color: var(--text-muted); margin: 2px 0 0;">Helps us monitor fraud scanner latency without tracking your identity.</p>
          </div>
          <input type="checkbox" id="cookie-pref-analytics" checked>
        </div>

        <button type="button" class="btn-primary" style="width: 100%; margin-top: 1.5rem;" onclick="saveCookiePreferences()">
          Save Preferences
        </button>
      </div>
    </div>
  </div>

  <!-- TOOL MODAL 1: BROWSER EXTENSION DEMO -->
  <div class="modal-backdrop" id="modal-extension" style="display: none;" role="dialog" aria-modal="true" aria-label="Nextern Browser Extension">
    <div class="modal-card modal-large-card">
      <div class="modal-header">
        <h3 class="modal-title">Nextern Browser Extension Demo</h3>
        <button class="modal-close-btn" onclick="closeExtensionModal()">✕</button>
      </div>
      <div class="modal-body">
        <p style="font-size: 0.9rem; color: var(--text-secondary); margin-bottom: 1rem;">
          The extension runs locally in your Chromium or Firefox browser. When viewing job portals, it scans domain age, WHOIS records, and upfront fee patterns in real-time.
        </p>
        <div style="background: #0f172a; border-radius: 12px; padding: 1.5rem; color: #fff; margin-bottom: 1rem;">
          <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #334155; padding-bottom: 0.75rem; margin-bottom: 1rem;">
            <span>Live Portal Inspector Simulator</span>
            <span style="background: #10b981; color: #fff; font-size: 0.75rem; padding: 2px 8px; border-radius: 4px; font-weight: 700;">Extension Active</span>
          </div>
          <div style="display: flex; gap: 0.75rem; margin-bottom: 1rem;">
            <input type="text" id="ext-sim-url" value="https://internshala.com/internship/detail/fullstack-engineer" style="flex: 1; padding: 8px 12px; border-radius: 6px; border: 1px solid #475569; background: #1e293b; color: #fff; font-family: monospace; font-size: 0.85rem;">
            <button type="button" class="btn-primary" style="padding: 8px 16px;" onclick="simulateExtensionScan()">Inspect URL</button>
          </div>
          <div id="ext-sim-output" style="background: #1e293b; padding: 1rem; border-radius: 8px; font-size: 0.85rem; border-left: 4px solid #10b981;">
            <div style="color: #a7f3d0; font-weight: 700; margin-bottom: 4px;">✓ Domain Verified: internshala.com</div>
            <div style="color: #94a3b8;">Registration Age: 13+ years &bull; Valid MX &bull; Zero Upfront Fee Demands Detected</div>
          </div>
        </div>
        <button type="button" class="btn-primary" style="width: 100%;" onclick="closeExtensionModal()">Close Demo</button>
      </div>
    </div>
  </div>

  <!-- TOOL MODAL 2: NEXTERN BOT DEMO -->
  <div class="modal-backdrop" id="modal-bot" style="display: none;" role="dialog" aria-modal="true" aria-label="Nextern Bot Simulator">
    <div class="modal-card modal-large-card">
      <div class="modal-header">
        <h3 class="modal-title">Nextern Verification Bot (@nextern_verify_bot)</h3>
        <button class="modal-close-btn" onclick="closeBotModal()">✕</button>
      </div>
      <div class="modal-body">
        <p style="font-size: 0.9rem; color: var(--text-secondary); margin-bottom: 1rem;">
          Forward any WhatsApp job message or Telegram offer to the bot. It runs instant heuristic checks across 20+ scam patterns and returns a breakdown in 10 seconds.
        </p>
        <div style="background: #0f172a; border-radius: 12px; padding: 1.5rem; color: #fff; margin-bottom: 1rem;">
          <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #334155; padding-bottom: 0.75rem; margin-bottom: 1rem;">
            <span>Telegram Bot Simulation</span>
            <span style="color: #38bdf8; font-size: 0.8rem; font-weight: 600;">@nextern_verify_bot (Online)</span>
          </div>
          <div style="margin-bottom: 1rem;">
            <div style="font-size: 0.8rem; color: #94a3b8; margin-bottom: 6px;">Test Sample Message:</div>
            <div style="display: flex; gap: 0.5rem; flex-wrap: wrap;">
              <button type="button" class="cmd-chip" onclick="simulateBotInput('wfh')">WFH Typing Scam (₹1,500 kit)</button>
              <button type="button" class="cmd-chip" onclick="simulateBotInput('clean')">Clean Software Intern (₹35k)</button>
            </div>
          </div>
          <div id="bot-chat-window" style="background: #1e293b; padding: 1rem; border-radius: 8px; font-size: 0.88rem; min-height: 120px; display: flex; flex-direction: column; gap: 0.75rem;">
            <div style="background: #334155; padding: 8px 12px; border-radius: 8px 8px 8px 2px; align-self: flex-start; max-width: 85%;">
              <span style="color: #94a3b8; font-size: 0.75rem; display: block;">Forwarded Message:</span>
              "Urgent hiring for online typing job. Pay ₹1,500 for training kit to start immediately."
            </div>
            <div style="background: #991b1b; color: #fecdd3; padding: 10px 14px; border-radius: 8px 8px 2px 8px; align-self: flex-end; max-width: 85%;">
              <strong>🚨 HIGH RISK SCAM (Score: 94/100)</strong><br>
              <span style="font-size: 0.8rem;">✕ Upfront fee demand for "kit" detected.<br>✕ Anonymous contact with no corporate entity.<br>Advice: Do not pay. Block sender.</span>
            </div>
          </div>
        </div>
        <button type="button" class="btn-primary" style="width: 100%;" onclick="closeBotModal()">Close Simulator</button>
      </div>
    </div>
  </div>
"""

# Replace footer from <footer class="app-footer"> to end of file
footer_idx = content.find('<footer class="app-footer">')
if footer_idx != -1:
    content = content[:footer_idx] + new_footer
    print("Replaced footer section successfully.")
else:
    print("WARNING: Could not locate app-footer, looking for footer")

# Save updated views.html
with open("templates/views.html", "w", encoding="utf-8") as f:
    f.write(content)

print(f"Updated templates/views.html successfully ({len(content)} bytes).")
