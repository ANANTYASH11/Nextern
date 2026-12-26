# Nextern: Make Your Next Move Count
### Verified internships, jobs and hackathons.
*“Know it's real before you apply.”*
*(Institutional Fraud Defense Engine & Student Opportunity Platform · Built with HTML5 History API Routing, FastAPI & SQLite)*

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat&logo=python&logoColor=white)](https://python.org)
[![Three.js](https://img.shields.io/badge/Three.js-r128-black?style=flat&logo=three.js&logoColor=white)](https://threejs.org)
[![E2E Tests](https://img.shields.io/badge/Playwright%20E2E-44%20Passed%20(100%25)-brightgreen?style=flat)](test_e2e_playwright.py)
[![Unit Tests](https://img.shields.io/badge/Risk%20Engine%20Tests-40%20Passed-brightgreen?style=flat)](test_risk_engine.py)
[![API Tests](https://img.shields.io/badge/API%20Tests-25%20Passed-brightgreen?style=flat)](test_api.py)
[![Scam Recall](https://img.shields.io/badge/Scam%20Recall-100%25%20(Zero%20False%20Negatives)-brightgreen?style=flat)](evaluate.py)

---

## 🚀 Quickstart & Installation

Clone or open the workspace and execute:
```bash
pip install -r requirements.txt
python seed.py
python app.py
```
Visit `http://localhost:8000` (or `http://127.0.0.1:8000`) in any browser.

---

## 🎯 Architecture & Platform Overview

Nextern transforms student opportunity discovery by pairing Unstop/Internshala caliber browsing with an institutional fraud defense verification system. Every single opportunity—whether an internship, fresher job, hackathon, competition, scholarship, workshop, mentorship, or certification course—is evaluated for upfront fee extortion, fake recruiter domains, WhatsApp/Telegram recruitment traps, and predatory deposits.

```mermaid
flowchart TD
    subgraph Client ["Client Layer · HTML5 History API Single-Page Web App"]
        direction TB
        NAV["Compact Primary Navbar & Explore Mega-Menu & Live Search Autocomplete"]
        HOME["Home Page (/) · 3D Shield Hero · Category Tiles · Live Countdowns · Scam Alerts"]
        LIST["Category Pages (/internships, /jobs, /hackathons, /competitions, /scholarships, /workshops, /mentorships, /courses)"]
        DETAIL["Opportunity Detail View (/opportunity/:type/:slug) · Sticky Apply · Tabs · Countdown"]
        SAFETY["Apply Interstitial Safety Modal · 4-Point Checklist · Auto-Kanban Tracking"]
        HACK["Hackathon Extras · Instant Team Creation · 6-Char Invite Codes · Teammates Board"]
        TOOLS["Safety Tools (/check, /scam-guide, /compare, /prep, /tracker, /companies, /moderation, /post)"]
        MOBILE["Responsive 360px Mobile Shell · Fixed Bottom Tab Bar · Slide-Out Drawer"]
    end

    subgraph API ["Modular FastAPI REST Backend (Starlette)"]
        direction TB
        R_OPP["/api/opportunities (CRUD, Multi-Filter, Search, Sort, Type-Specific Specs)"]
        R_HACK["/api/hackathons/{id}/teams & /teammates (Team Registration & Matchmaking)"]
        R_COMP["/api/companies & /company/{slug} (Trust Profiles & Fraud History)"]
        R_CHECK["/api/check, /api/check-text, /api/domain-intel (Real-Time Span Scanning)"]
        R_PREP["/api/prep/questions, /api/mock-interview/evaluate, /api/prep/plan"]
        R_TRACK["/api/applications (5-Stage Kanban Application Tracking)"]
        R_MOD["/api/moderation, /api/reports, /api/admin/appeals, /api/admin/analytics"]
    end

    subgraph Engine ["P24 Fraud Verification & Risk Engine"]
        direction TB
        RULE["12 Multi-Category Fraud Patterns (+15 to +40 Weights) with Preceding Negation Auditing"]
        TYPE_RULES["Category Specific Rules (Training Deposits, Laptop Courier Fees, Fake Portals, OTP Extortion)"]
        TICK_INVARIANT["Strict Verification Invariant: Verified Tick ONLY when Risk < 30 & Corporate Domain Validated"]
        NLP_SPAN["Live Text Span Highlighter (Flags Offset & Reason Identification)"]
    end

    subgraph Database ["SQLite Persistent Relational Database (internships.db)"]
        direction TB
        DB_OPP[("opportunities (200 Seeded Listings · 8 Categories)")]
        DB_COMP[("companies (30 Corporate Organizers with Trust Scores)")]
        DB_TEAMS[("hackathon_teams & team_members (Live Invite Codes)")]
        DB_MATES[("teammate_posts (40 Student Teammate Listings)")]
        DB_REV[("experiences & qa_threads (165 Verified Reviews · 20 Q&As)")]
        DB_APP[("applications (Kanban Tracker Pipeline)")]
        DB_MOD[("reports & moderation_appeals & audit_log")]
    end

    Client --> API
    API --> Engine
    API --> Database
    Engine --> Database
```

---

## 🗺️ Complete Route Map

### 1. Frontend SPA Routes (HTML5 History API)
All routes support direct page refresh, deep linking, browser forward/back buttons, and dynamic metadata:

| URL Path | View Description | Key Functionality |
| :--- | :--- | :--- |
| `/` | Landing Home Page | Hero search, category tiles with live counts, "Closing soon" live countdowns, Scam Alerts, Trending, Top Hackathons, Trust Scores |
| `/internships` | Internships Directory | Paid college & off-campus roles, stipend filters, early applicant tags, domain trust verification |
| `/jobs` | Fresher & Early Career Jobs | CTC salary filter, 0-2 yrs experience filter, work mode (Remote/Hybrid/Onsite), notice period |
| `/hackathons` | Hackathons Portal | Prize pool, team size, mode, registration deadline countdown, registered count, themes and tracks |
| `/competitions` | Case Studies & Coding Contests | Case studies, coding sprints, design contests, quizzes, stages breakdown |
| `/scholarships` | Scholarships & Grants | Government and institutional grants, income/category eligibility, official `.gov.in`/`.ac.in` portal links |
| `/workshops` | Masterclasses & Webinars | Interactive bootcamps, speaker information, certificate validity check |
| `/mentorships` | 1:1 Senior Mentorship | Verified senior engineers & researchers, slot booking, domain filters |
| `/courses` | Accredited Certifications | Verified skill credentials, curriculum duration, genuine accreditation verification |
| `/opportunity/:type/:slug` | Unified Detail Page | Quick facts header, sticky Apply card with live countdown, 7 tabbed panes, similar items |
| `/companies` | Organizers & Corporate Directory | 30 verified corporate organizers, institutional trust scores (0-100), red-flag history |
| `/company/:slug` | Company Trust Profile | Red-flag audit trail, company trust score, all active opportunities, senior reviews |
| `/check` | Fraud Verification Hub | Multi-pattern recruiter text scanner, domain intelligence, WHOIS age inspection |
| `/prep` | Technical Interview Prep Hub | 152 questions across 7 tracks, AI mock interview scoring, 7-day study schedule generator |
| `/tracker` | Application Kanban Pipeline | 5-stage drag & drop / select Kanban board (Saved, Applied, Interview, Offer, Rejected) |
| `/saved` | Bookmarked Opportunities | Saved listings with quick apply and comparison tools |
| `/compare` | Side-by-Side Comparison | Compare up to 3 opportunities across stipend, risk, eligibility, and perks |
| `/scam-guide` | Student Fraud Defense Guide | In-depth breakdown of typing traps, offer letter fees, and Telegram/WhatsApp imposters |
| `/post` | Organizer Opportunity Posting | Post internships, jobs, hackathons, or workshops with automatic real-time fraud assessment |
| `/moderation` | Moderation & Fraud Desk | Pending scam reports, organizer appeals, domain banning, audit logs, and analytics |

---

### 2. Backend REST Endpoints (FastAPI)

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/opportunities` | Multi-category listings filter (`type`, `q`, `category`, `work_mode`, `city`, `risk_label`, `min_stipend`, `sort_by`, `page`, `limit`) |
| `GET` | `/api/opportunities/{slug}` | Single opportunity by slug (includes type-specific details, organizer profile, reviews, and Q&A) |
| `POST` | `/api/opportunities` | Organizers submit opportunity; triggers automatic risk scoring and creates listing |
| `GET` | `/api/opportunities/home-feed` | Aggregated home feed data: closing soon, top hackathons, scam alerts, trending items |
| `GET` | `/api/opportunities/counts` | Real-time counts per opportunity type |
| `GET` | `/api/opportunities/compare?ids=...` | Side-by-side comparison payload for multiple opportunities |
| `POST` | `/api/hackathons/{id}/teams` | Create new hackathon team and generate unique 6-character invite code |
| `POST` | `/api/hackathons/{id}/teams/join` | Join existing hackathon team using invite code |
| `GET` | `/api/hackathons/{id}/teams` | List registered teams for a hackathon |
| `POST` | `/api/hackathons/{id}/teammates` | Post teammate recruitment request with skills needed |
| `GET` | `/api/hackathons/{id}/teammates` | List open teammate requests |
| `GET` | `/api/companies` | List all verified companies with trust scores and opportunity counts |
| `GET` | `/api/companies/{slug}` | Company trust profile, all company opportunities, reviews, and red flags |
| `POST` | `/api/check-text` | Deep scan raw offer letters or messages for fraud spans and calculate risk score |
| `POST` | `/api/domain-intel` | Inspect domain age, WHOIS registrar, typosquatting similarity, and MX records |
| `GET` | `/api/prep/questions` | 152 vetted interview questions filtered by track (`Software`, `Frontend`, `Backend`, `AI/ML`, `Cybersecurity`, etc.) |
| `POST` | `/api/mock-interview/evaluate` | Evaluate candidate response for technical keywords, filler words, structure, and accuracy |
| `POST` | `/api/prep/plan` | Generate personalized 7-day technical interview study roadmap |
| `GET` | `/api/applications` | Retrieve user Kanban applications |
| `POST` | `/api/applications` | Add or update application stage |
| `PATCH` | `/api/applications/{id}` | Update application stage (`Saved` → `Applied` → `Interview` → `Offer` → `Rejected`) |
| `DELETE` | `/api/applications/{id}` | Remove tracked application |
| `POST` | `/api/opportunities/{id}/report` | Submit community scam report with violation categories |
| `GET` | `/api/reports` | List pending community scam reports for moderator review |
| `POST` | `/api/reports/{id}/approve` | Approve report, penalize listing risk score, log action |
| `POST` | `/api/reports/{id}/reject` | Reject report, log audit action |
| `POST` | `/api/opportunities/{id}/appeal` | Organizers submit verification appeal against misflagged listings |
| `GET` | `/api/admin/appeals` | List organizer appeals in moderation queue |
| `POST` | `/api/admin/appeals/{id}/resolve` | Resolve appeal, restore listing trust score if approved |
| `GET` | `/api/moderation/audit-log` | Full audit trail of moderator actions |
| `GET` | `/api/admin/analytics` | Admin analytics: scams caught over time, top flagged domains, response times |

---

## 🧪 Comprehensive Quality Assurance & Test Matrix

All 4 test suites passed with **100% success rate**, **zero console errors**, and **zero network failures**.

### 1. Automated Playwright E2E Test Matrix (`test_e2e_playwright.py`)

| # | User Journey Tested | Target Elements & Interactivity | Result |
| :---: | :--- | :--- | :---: |
| 1 | **Home Page (/)** | Hero title, search input, 3D shield hero, category live count tiles | **PASS** |
| 2 | **Navbar & Layout** | Compact navbar, Explore mega-menu, search autocomplete, no hero overlap | **PASS** |
| 3 | **Theme Toggle** | Seamless toggle between Light Theme and Dark Theme with `data-theme` attribute | **PASS** |
| 4 | **Language Toggle** | Seamless toggle between English and Hindi with `data-lang` attribute | **PASS** |
| 5 | **Browse /internships** | Real History API URL, active cards, stipend and duration pills | **PASS** |
| 6 | **Browse /jobs** | CTC salary, experience range (0-2 yrs), work mode, notice period | **PASS** |
| 7 | **Browse /hackathons** | Prize pool, team size, live registration deadline countdown, registered count | **PASS** |
| 8 | **Browse /competitions** | Case studies, coding contests, quiz stages, eligibility | **PASS** |
| 9 | **Browse /scholarships** | Verified fee waivers, income criteria, official government portal links | **PASS** |
| 10 | **Browse /workshops** | Hands-on masterclasses, speakers, certificate verification | **PASS** |
| 11 | **Browse /mentorships** | 1:1 verified senior guidance, domain filters, free/paid slots | **PASS** |
| 12 | **Browse /courses** | Accredited certifications, curriculum duration, provider trust | **PASS** |
| 13 | **History API Navigation** | Browser back and forward buttons update view seamlessly without full reload | **PASS** |
| 14 | **Filter Interactions** | Radio mode filters (Remote/Hybrid/Onsite) dynamically update listings | **PASS** |
| 15 | **Sorting Interactions** | Sort by Stipend / CTC descending triggers dynamic re-order | **PASS** |
| 16 | **Detail Page View** | `/opportunity/:type/:slug` loads with quick facts header and sticky apply card | **PASS** |
| 17 | **Detail Page Tabs** | 7 tabbed panes: Overview, Eligibility, Timeline, Reviews, Q&A, Risk Report | **PASS** |
| 18 | **Senior Reviews Tab** | Verified participant badges, ratings, and authentic senior experiences | **PASS** |
| 19 | **Risk Report Tab** | 0-100 score, explainable fraud reasons, risk factor tags | **PASS** |
| 20 | **Live Countdown** | Registration deadline widget decrements live days, hours, minutes, seconds | **PASS** |
| 21 | **Safety Modal Interstitial** | "Before You Apply" modal with 4-point checklist and auto-Kanban option | **PASS** |
| 22 | **Scam Report Modal** | Opens scam report modal from detail page, submits audit reason and evidence | **PASS** |
| 23 | **Save / Bookmark** | Bookmark opportunity, updates counter, listing persists in `/saved` | **PASS** |
| 24 | **Compare Listings** | `/compare` displays side-by-side comparison matrix for up to 3 listings | **PASS** |
| 25 | **Hackathon Extra Tab** | Reveals team formation panel on hackathon opportunity detail page | **PASS** |
| 26 | **Hackathon Team Creation** | Creates team, registers leader, generates unique 6-character invite code | **PASS** |
| 27 | **Teammates Board** | Opens teammate search request modal, posts skills needed | **PASS** |
| 28 | **Post Opportunity Flow** | `/post` form triggers real-time fraud evaluation and publishes listing | **PASS** |
| 29 | **Fraud Scanner (/check)** | Pastes fee scam text, highlights scam spans, flags high-risk score | **PASS** |
| 30 | **Prep Hub (/prep)** | Question bank renders 152 questions across 7 tracks | **PASS** |
| 31 | **Interactive Mock Interview** | Simulates mock interview, evaluates candidate response, outputs score | **PASS** |
| 32 | **7-Day Prep Roadmap** | Generates tailored technical preparation plan | **PASS** |
| 33 | **Application Kanban** | `/tracker` renders 5 workflow columns: Saved, Applied, Interview, Offer, Rejected | **PASS** |
| 34 | **Companies Directory** | `/companies` lists 30 corporate organizers with institutional trust scores | **PASS** |
| 35 | **Company Trust Profile** | `/company/:slug` renders company red-flag history and active listings | **PASS** |
| 36 | **Moderation Queue** | `/moderation` displays scam reports, organizer appeals, and audit logs | **PASS** |
| 37 | **Moderation Enforcement** | Approves scam reports, updates listing status, logs action to audit trail | **PASS** |
| 38 | **Mobile Bottom Bar** | Fixed bottom navigation bar at 360px viewport with 44px touch targets | **PASS** |
| 39 | **Mobile Hamburger Toggle** | Header hamburger toggle opens full slide-out navigation drawer | **PASS** |
| 40 | **Mobile Navigation Drawer** | Slide-out drawer lists all 8 opportunity categories and safety tools | **PASS** |
| 41 | **Mobile Sticky Filter Button** | Floating sticky bottom filter trigger rendered on mobile listing view | **PASS** |
| 42 | **Mobile Detail View** | Responsive layout at 360px viewport with sticky bottom Apply card | **PASS** |
| 43 | **Mobile Dark Mode** | Seamless dark mode rendering on 360px viewport | **PASS** |
| 44 | **Zero Console & Network Errors** | Zero JavaScript console exceptions, zero HTTP 500/404 failures | **PASS** |

---

### 2. Risk Engine Unit Test Suite (`test_risk_engine.py`)
- **40 Unit Tests Executed**: `Ran 40 tests in 0.015s — OK`
- Covers:
  - Upfront registration fee detection (`+40` weight)
  - Security deposit and laptop kit fee extortion (`+40` weight)
  - Negative phrasing protection ("zero registration fee", "no processing fees")
  - Telegram & WhatsApp recruitment traps (`+25` weight)
  - Typosquatting and look-alike domain detection (`+30` weight)
  - Free email recruiter handles (`+20` weight)
  - Government `.gov.in`/`.ac.in` verified portal bonuses (`-20` weight)
  - High-risk verified tick invariant (score ≥ 60 MUST NEVER display a verified badge)

---

### 3. Ground-Truth Benchmark Evaluation (`evaluate.py`)
Tested against **150 ground-truth labelled opportunities** across all 8 categories:
- **Overall Accuracy**: **90.67%** (136/150)
- **High Risk Scam Recall**: **100.00%** (39/39 — **Zero False Negatives**, not a single scam bypassed the engine)
- **Likely Genuine Recall**: **100.00%** (71/71 — **Zero False Positives**, legitimate listings are never flagged as scam)
- **Macro Precision**: **93.55%**

Confusion Matrix:
```
-----------------------------------------------------------------------
True \ Pred        | Likely Genuine   | Needs Caution    | High Risk       
-----------------------------------------------------------------------
Likely Genuine     | 71               | 0                | 0                
Needs Caution      | 12               | 26               | 2                
High Risk          | 0                | 0                | 39               
-----------------------------------------------------------------------
```

---

## 📸 Screenshot Gallery (Captured by Playwright)

All screenshots are stored in the [screenshots/](screenshots/) directory:

### Desktop Views (Light & Dark Mode)
- **Home Page (Light)**: [screenshots/desktop_home_light.png](screenshots/desktop_home_light.png)
- **Home Page (Dark)**: [screenshots/desktop_home_dark.png](screenshots/desktop_home_dark.png)
- **Internships Directory**: [screenshots/desktop_internships_light.png](screenshots/desktop_internships_light.png)
- **Jobs Directory**: [screenshots/desktop_jobs_light.png](screenshots/desktop_jobs_light.png)
- **Hackathons Portal**: [screenshots/desktop_hackathons_light.png](screenshots/desktop_hackathons_light.png)
- **Competitions Page**: [screenshots/desktop_competitions_light.png](screenshots/desktop_competitions_light.png)
- **Scholarships Directory**: [screenshots/desktop_scholarships_light.png](screenshots/desktop_scholarships_light.png)
- **Workshops Directory**: [screenshots/desktop_workshops_light.png](screenshots/desktop_workshops_light.png)
- **Mentorships Directory**: [screenshots/desktop_mentorships_light.png](screenshots/desktop_mentorships_light.png)
- **Courses & Certifications**: [screenshots/desktop_courses_light.png](screenshots/desktop_courses_light.png)
- **Opportunity Detail Page (Light)**: [screenshots/desktop_detail_light.png](screenshots/desktop_detail_light.png)
- **Opportunity Detail Page (Dark)**: [screenshots/desktop_detail_dark.png](screenshots/desktop_detail_dark.png)
- **Post an Opportunity Form**: [screenshots/desktop_post_light.png](screenshots/desktop_post_light.png)
- **Verification Hub Scanner (/check)**: [screenshots/desktop_check_light.png](screenshots/desktop_check_light.png)
- **Interview Prep Hub (/prep)**: [screenshots/desktop_prep_light.png](screenshots/desktop_prep_light.png)
- **Application Kanban Tracker (/tracker)**: [screenshots/desktop_tracker_light.png](screenshots/desktop_tracker_light.png)
- **Companies Directory (/companies)**: [screenshots/desktop_companies_light.png](screenshots/desktop_companies_light.png)
- **Moderation Queue & Appeals (/moderation)**: [screenshots/desktop_moderation_light.png](screenshots/desktop_moderation_light.png)
- **Saved Listings (/saved)**: [screenshots/desktop_saved_light.png](screenshots/desktop_saved_light.png)
- **Listing Comparison (/compare)**: [screenshots/desktop_compare_light.png](screenshots/desktop_compare_light.png)

### Mobile Views (360px Viewport)
- **Mobile Home Page (Light)**: [screenshots/mobile_home_light.png](screenshots/mobile_home_light.png)
- **Mobile Home Page (Dark)**: [screenshots/mobile_home_dark.png](screenshots/mobile_home_dark.png)
- **Mobile Slide-Out Drawer**: [screenshots/mobile_drawer_light.png](screenshots/mobile_drawer_light.png)
- **Mobile Listing View with Floating Filter**: [screenshots/mobile_internships_light.png](screenshots/mobile_internships_light.png)
- **Mobile Detail Page**: [screenshots/mobile_detail_light.png](screenshots/mobile_detail_light.png)

---

## 🎬 3-Minute Demo Walkthrough Script

### Minute 1: The Landing Experience & Multi-Category Discovery
1. **Open `http://localhost:8000/`**: Notice the clean layout without navbar overlap. The 3D Three.js shield animates lightly on the right.
2. **Explore Navigation**: Click the **Explore** mega-menu in the compact navbar to reveal all 8 opportunity categories (Internships, Jobs, Hackathons, Competitions, Scholarships, Workshops, Mentorships, Courses).
3. **Toggle Theme & Language**:
   - Click the Moon icon to toggle seamlessly into sleek **Dark Mode**.
   - Click the **HI** toggle to switch platform typography to **Hindi**, then switch back.
4. **Browse by Category**:
   - Click **Jobs** (`/jobs`): Observe CTC salary pills (₹12 - 18 LPA), experience requirements (0-2 Yrs), and notice periods.
   - Filter by **Remote** mode on the left panel; observe the instantaneous list update.
   - Click **Hackathons** (`/hackathons`): Note prize pools (₹2,00,000+), team sizes, and the live registration countdown clock.

### Minute 2: Fraud Defense Verification & Hackathon Teams
5. **Inspect an Opportunity**:
   - Click any listing to open `/opportunity/:type/:slug`.
   - Point out the **Sticky Right Apply Card** with a live countdown timer ticking down to deadline.
   - Switch tabs across **Overview**, **Eligibility**, **Timeline**, **Senior Reviews**, and **Risk Analysis**.
   - Highlight the **Verified Tick Invariant**: Genuine listings show a verified shield. High-risk scam listings display a red warning banner with a muted CTA and NEVER display a verified tick.
6. **External Apply Safety Interstitial**:
   - Click the **Apply / Register Safely** CTA.
   - The **"Before You Apply: Safety Verification"** modal opens with a 4-point student defense checklist (never pay money, check domains, don't share OTP, review senior feedback).
   - Check *"Automatically add this listing to my Application Kanban Tracker"* and confirm.
7. **Hackathon Teammate Matchmaker**:
   - Open a Hackathon detail page and click the **Teams & Teammates** tab.
   - Click **Create New Team**: Enter team name and leader email. Instantly generate a unique 6-character team invite code.
   - Click **+ Post Request** on the Find Teammates board to post skills sought.

### Minute 3: Deep Scan, Prep Hub & Moderation Queue
8. **Live Scam Scanner (`/check`)**:
   - Navigate to `/check`.
   - Paste a sample scam message: *"Selected for WFH Data Entry. Pay Rs 2,500 security deposit on WhatsApp for laptop."*
   - Click **Deep Scan Text**: The engine flags upfront deposit fees and WhatsApp recruitment in red, scoring it 95/100 (High Risk).
9. **Interview Prep Hub (`/prep`)**:
   - Browse 152 questions categorized by track.
   - Switch to **Interactive Mock Interview**, type an explanation of processes vs threads, and submit for real-time scoring.
10. **Application Kanban (`/tracker`) & Moderation (`/moderation`)**:
    - View the opportunity added during application in the **Applied** column.
    - Check the **Moderation Queue** (`/moderation`): Inspect community reports, review organizer appeals, and audit logged enforcement actions.

---

## ⚠️ Known Limitations
1. **Mock WHOIS Rate Limiting**: In environments with strict outbound firewall rules, live WHOIS socket queries fall back to internal TLD heuristics.
2. **Email Delivery Stub**: Password reset emails and organizer appeal notifications are currently printed to server logs rather than dispatched via SMTP.
3. **WebGL Software Fallback**: On low-end virtual machines without hardware GPU acceleration, the Three.js shield hero falls back gracefully to a static CSS shield emblem without crashing.
