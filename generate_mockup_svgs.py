"""
Generates high-resolution, pixel-crisp SVG mockups for Nextern home page features.
All artwork is 100% original, using Nextern's design tokens and brand colors.
No third-party or reference assets copied.
"""

import os

os.makedirs("static/mockups", exist_ok=True)

# 1. Pain Points Illustration (Trap vs Verified Flow)
pain_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 380" fill="none">
  <rect width="560" height="380" rx="20" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.5"/>
  <rect x="24" y="24" width="240" height="332" rx="14" fill="#ffffff" stroke="#fecdd3" stroke-width="1.5"/>
  <rect x="40" y="40" width="120" height="24" rx="12" fill="#ffe4e6"/>
  <text x="52" y="56" fill="#e11d48" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="700">UNVERIFIED TRAP</text>
  
  <!-- Red Trap Elements -->
  <rect x="40" y="80" width="208" height="64" rx="8" fill="#fff1f2" stroke="#fecdd3"/>
  <circle cx="58" cy="102" r="10" fill="#f43f5e"/>
  <text x="54" y="106" fill="#fff" font-family="sans-serif" font-size="12" font-weight="800">!</text>
  <text x="76" y="98" fill="#881337" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="700">Telegram Recruiter</text>
  <text x="76" y="116" fill="#9f1239" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5">"Pay ₹2,500 training fee first"</text>
  
  <rect x="40" y="156" width="208" height="64" rx="8" fill="#fff1f2" stroke="#fecdd3"/>
  <circle cx="58" cy="178" r="10" fill="#f43f5e"/>
  <text x="54" y="182" fill="#fff" font-family="sans-serif" font-size="12" font-weight="800">✕</text>
  <text x="76" y="174" fill="#881337" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="700">Ghost Domain (3 days old)</text>
  <text x="76" y="192" fill="#9f1239" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5">Zero MX records, disposable IP</text>
  
  <rect x="40" y="232" width="208" height="64" rx="8" fill="#fff1f2" stroke="#fecdd3"/>
  <circle cx="58" cy="254" r="10" fill="#f43f5e"/>
  <text x="54" y="258" fill="#fff" font-family="sans-serif" font-size="12" font-weight="800">✕</text>
  <text x="76" y="250" fill="#881337" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="700">Unpaid Trial Exploitation</text>
  <text x="76" y="268" fill="#9f1239" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5">No certificate, ghosted at 90 days</text>
  
  <!-- Right: Verified Nextern Flow -->
  <rect x="296" y="24" width="240" height="332" rx="14" fill="#ffffff" stroke="#bfdbfe" stroke-width="1.5"/>
  <rect x="312" y="40" width="128" height="24" rx="12" fill="#dbeafe"/>
  <text x="324" y="56" fill="#1d4ed8" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="700">NEXTERN VERIFIED</text>
  
  <rect x="312" y="80" width="208" height="64" rx="8" fill="#eff6ff" stroke="#bfdbfe"/>
  <circle cx="330" cy="102" r="10" fill="#1d4ed8"/>
  <path d="M326 102 L329 105 L335 99" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <text x="348" y="98" fill="#1e3a8a" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="700">Corporate Domain Verified</text>
  <text x="348" y="116" fill="#2563eb" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5">4.8 years old &bull; Legitimate DNS</text>
  
  <rect x="312" y="156" width="208" height="64" rx="8" fill="#eff6ff" stroke="#bfdbfe"/>
  <circle cx="330" cy="178" r="10" fill="#10b981"/>
  <path d="M326 178 L329 181 L335 175" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <text x="348" y="174" fill="#065f46" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="700">Zero Fee Guarantee</text>
  <text x="348" y="192" fill="#047857" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5">Strictly ₹0 upfront deposits</text>
  
  <rect x="312" y="232" width="208" height="64" rx="8" fill="#eff6ff" stroke="#bfdbfe"/>
  <circle cx="330" cy="254" r="10" fill="#10b981"/>
  <path d="M326 254 L329 257 L335 251" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <text x="348" y="250" fill="#065f46" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="700">Senior Batch Proof</text>
  <text x="348" y="268" fill="#047857" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5">Verified PPO & Stipend on time</text>
  
  <!-- Arrow Indicator -->
  <circle cx="280" cy="190" r="16" fill="#1d4ed8"/>
  <path d="M276 190 L284 190 M281 186 L285 190 L281 194" stroke="#ffffff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""

# 2. Feat 1: Risk Scanner
feat_scanner_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 240" fill="none">
  <rect width="400" height="240" rx="12" fill="#0f172a"/>
  <!-- Window Header -->
  <circle cx="20" cy="20" r="4" fill="#f43f5e"/>
  <circle cx="32" cy="20" r="4" fill="#f59e0b"/>
  <circle cx="44" cy="20" r="4" fill="#10b981"/>
  <text x="64" y="24" fill="#64748b" font-family="'JetBrains Mono', monospace" font-size="11">nextern-scanner v2.4</text>
  
  <!-- Scanner Input Body -->
  <rect x="16" y="38" width="368" height="186" rx="8" fill="#1e293b"/>
  <text x="28" y="62" fill="#94a3b8" font-family="'JetBrains Mono', monospace" font-size="11">Listing text input analysis:</text>
  
  <rect x="28" y="74" width="344" height="48" rx="6" fill="#0f172a" stroke="#334155"/>
  <text x="38" y="94" fill="#cbd5e1" font-family="'Plus Jakarta Sans', sans-serif" font-size="11.5">"Selected candidate must pay </text>
  <rect x="210" y="82" width="88" height="18" rx="4" fill="#f43f5e" fill-opacity="0.25"/>
  <text x="214" y="95" fill="#fb7185" font-family="'Plus Jakarta Sans', sans-serif" font-size="11.5" font-weight="700">₹1,999 deposit</text>
  <text x="302" y="94" fill="#cbd5e1" font-family="'Plus Jakarta Sans', sans-serif" font-size="11.5"> for..."</text>
  <text x="38" y="112" fill="#ef4444" font-family="'JetBrains Mono', monospace" font-size="10">^ RULE MATCH: UPFRONT_FEE_DEMAND (Risk +65)</text>

  <!-- Risk Score Card -->
  <rect x="28" y="134" width="344" height="76" rx="6" fill="#1e293b" stroke="#f43f5e" stroke-width="1.5"/>
  <circle cx="56" cy="172" r="22" fill="#f43f5e" fill-opacity="0.2"/>
  <text x="47" y="177" fill="#f43f5e" font-family="'JetBrains Mono', monospace" font-size="15" font-weight="800">82</text>
  <text x="90" y="162" fill="#f43f5e" font-family="'Plus Jakarta Sans', sans-serif" font-size="13" font-weight="700">HIGH RISK SCAM DETECTED</text>
  <text x="90" y="180" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">Deposit extortion trap. Never send money to recruiters.</text>
</svg>"""

# 3. Feat 2: Domain Check
feat_domain_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 240" fill="none">
  <rect width="400" height="240" rx="12" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.5"/>
  <rect x="16" y="16" width="368" height="42" rx="8" fill="#ffffff" stroke="#cbd5e1"/>
  <circle cx="36" cy="37" r="10" fill="#eff6ff"/>
  <path d="M36 32 C38 32, 41 34, 41 37 C41 40, 38 42, 36 42 C34 42, 31 40, 31 37 C31 34, 34 32, 36 32 Z" stroke="#1d4ed8" stroke-width="1.5"/>
  <text x="56" y="42" fill="#0f172a" font-family="'JetBrains Mono', monospace" font-size="12" font-weight="600">careers-apexglobal.org</text>
  <rect x="274" y="27" width="100" height="20" rx="10" fill="#fee2e2"/>
  <text x="282" y="41" fill="#dc2626" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="700">SPOOFED DOMAIN</text>
  
  <!-- Breakdown Metrics -->
  <rect x="16" y="70" width="176" height="72" rx="8" fill="#ffffff" stroke="#e2e8f0"/>
  <text x="28" y="92" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">Domain Age</text>
  <text x="28" y="118" fill="#dc2626" font-family="'JetBrains Mono', monospace" font-size="18" font-weight="800">4 Days</text>
  <text x="28" y="132" fill="#ef4444" font-family="'Plus Jakarta Sans', sans-serif" font-size="10">Registered Oct 26, 2026</text>
  
  <rect x="208" y="70" width="176" height="72" rx="8" fill="#ffffff" stroke="#e2e8f0"/>
  <text x="220" y="92" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">MX Records (Mail)</text>
  <text x="220" y="118" fill="#dc2626" font-family="'JetBrains Mono', monospace" font-size="18" font-weight="800">Missing</text>
  <text x="220" y="132" fill="#ef4444" font-family="'Plus Jakarta Sans', sans-serif" font-size="10">Cannot receive official mail</text>
  
  <rect x="16" y="154" width="368" height="70" rx="8" fill="#eff6ff" stroke="#bfdbfe"/>
  <text x="28" y="176" fill="#1e3a8a" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="700">Official Domain Match</text>
  <text x="28" y="194" fill="#1d4ed8" font-family="'JetBrains Mono', monospace" font-size="12">apexglobal.tech (4,642 days old &bull; Verified)</text>
  <text x="28" y="210" fill="#475569" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5">Impersonation alert triggered automatically.</text>
</svg>"""

# 4. Feat 3: Offer Letter Checker
feat_offer_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 240" fill="none">
  <rect width="400" height="240" rx="12" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.5"/>
  <rect x="24" y="20" width="160" height="200" rx="6" fill="#ffffff" stroke="#cbd5e1"/>
  <!-- Fake Document Lines -->
  <rect x="36" y="36" width="60" height="8" rx="2" fill="#1d4ed8"/>
  <rect x="36" y="52" width="120" height="4" rx="2" fill="#94a3b8"/>
  <rect x="36" y="62" width="100" height="4" rx="2" fill="#cbd5e1"/>
  <rect x="36" y="72" width="130" height="4" rx="2" fill="#cbd5e1"/>
  
  <!-- Highlighted Clause -->
  <rect x="32" y="86" width="144" height="26" rx="4" fill="#fee2e2" stroke="#fca5a5"/>
  <text x="36" y="98" fill="#991b1b" font-family="'Plus Jakarta Sans', sans-serif" font-size="8" font-weight="700">Clause 8.1: Laptop Security Fee</text>
  <text x="36" y="107" fill="#b91c1c" font-family="'Plus Jakarta Sans', sans-serif" font-size="7.5">Deposit ₹4,500 refundable post 30 days</text>
  
  <rect x="36" y="122" width="120" height="4" rx="2" fill="#cbd5e1"/>
  <rect x="36" y="132" width="80" height="4" rx="2" fill="#cbd5e1"/>
  <rect x="36" y="170" width="50" height="16" rx="3" fill="#f1f5f9"/>
  <text x="42" y="181" fill="#475569" font-family="'JetBrains Mono', monospace" font-size="7">HR Sign</text>

  <!-- Right Analysis Panel -->
  <rect x="200" y="20" width="176" height="200" rx="8" fill="#ffffff" stroke="#e2e8f0"/>
  <rect x="212" y="32" width="88" height="20" rx="10" fill="#fee2e2"/>
  <text x="218" y="46" fill="#dc2626" font-family="'Plus Jakarta Sans', sans-serif" font-size="10" font-weight="700">PREDATORY CLAUSE</text>
  <text x="212" y="72" fill="#0f172a" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="700">Refundable Fee Scam</text>
  <text x="212" y="90" fill="#475569" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" leading="1.4">
    Legitimate tech companies never require candidates to deposit funds for hardware or training kits.
  </text>
  
  <rect x="212" y="148" width="152" height="60" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>
  <text x="220" y="166" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="10">CIN / Registration:</text>
  <text x="220" y="180" fill="#0f172a" font-family="'JetBrains Mono', monospace" font-size="10.5" font-weight="600">UNREGISTERED</text>
  <text x="220" y="198" fill="#ef4444" font-family="'Plus Jakarta Sans', sans-serif" font-size="9.5" font-weight="600">Do not sign or pay</text>
</svg>"""

# 5. Feat 4: Senior Reviews
feat_reviews_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 240" fill="none">
  <rect width="400" height="240" rx="12" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.5"/>
  <rect x="20" y="20" width="360" height="96" rx="10" fill="#ffffff" stroke="#e2e8f0"/>
  <circle cx="44" cy="46" r="14" fill="#dbeafe"/>
  <text x="36" y="51" fill="#1d4ed8" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="800">AS</text>
  <text x="68" y="42" fill="#0f172a" font-family="'Plus Jakarta Sans', sans-serif" font-size="13" font-weight="700">Arunachalam S.</text>
  <text x="68" y="58" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">Capital Technical University (CSE '25) &bull; Software Intern</text>
  <rect x="286" y="32" width="82" height="20" rx="10" fill="#d1fae5"/>
  <text x="294" y="46" fill="#065f46" font-family="'Plus Jakarta Sans', sans-serif" font-size="10" font-weight="700">✓ VERIFIED</text>
  <text x="44" y="86" fill="#334155" font-family="'Plus Jakarta Sans', sans-serif" font-size="11.5">
    "Stipend ₹45k credited on the 1st of every month. Mentorship was real and led to a full-time return offer."
  </text>
  
  <rect x="20" y="126" width="360" height="96" rx="10" fill="#ffffff" stroke="#e2e8f0"/>
  <circle cx="44" cy="152" r="14" fill="#ede9fe"/>
  <text x="36" y="157" fill="#6d28d9" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="800">KD</text>
  <text x="68" y="148" fill="#0f172a" font-family="'Plus Jakarta Sans', sans-serif" font-size="13" font-weight="700">Kavya Deshmukh</text>
  <text x="68" y="164" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">Sahyadri College of Engineering (IT '25) &bull; Frontend Intern</text>
  <rect x="286" y="138" width="82" height="20" rx="10" fill="#d1fae5"/>
  <text x="294" y="152" fill="#065f46" font-family="'Plus Jakarta Sans', sans-serif" font-size="10" font-weight="700">✓ VERIFIED</text>
  <text x="44" y="192" fill="#334155" font-family="'Plus Jakarta Sans', sans-serif" font-size="11.5">
    "No ghosting. Actual PR reviews with senior staff engineers. Stipend verified by batch."
  </text>
</svg>"""

# 6. Feat 5: Application Tracker
feat_tracker_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 240" fill="none">
  <rect width="400" height="240" rx="12" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.5"/>
  <!-- Column 1: Saved -->
  <rect x="16" y="16" width="112" height="208" rx="8" fill="#f1f5f9"/>
  <text x="26" y="34" fill="#475569" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="700">SAVED (4)</text>
  <rect x="22" y="44" width="100" height="68" rx="6" fill="#ffffff" stroke="#e2e8f0"/>
  <text x="30" y="62" fill="#0f172a" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="700">PaySphere</text>
  <text x="30" y="76" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="9.5">Backend Intern</text>
  <rect x="30" y="86" width="56" height="16" rx="4" fill="#dcfce7"/>
  <text x="34" y="98" fill="#15803d" font-family="'Plus Jakarta Sans', sans-serif" font-size="8.5" font-weight="700">Score: 98</text>

  <!-- Column 2: Applied -->
  <rect x="144" y="16" width="112" height="208" rx="8" fill="#eff6ff"/>
  <text x="154" y="34" fill="#1d4ed8" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="700">APPLIED (7)</text>
  <rect x="150" y="44" width="100" height="68" rx="6" fill="#ffffff" stroke="#bfdbfe"/>
  <text x="158" y="62" fill="#0f172a" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="700">APIForge</text>
  <text x="158" y="76" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="9.5">API Platform</text>
  <rect x="158" y="86" width="56" height="16" rx="4" fill="#dcfce7"/>
  <text x="162" y="98" fill="#15803d" font-family="'Plus Jakarta Sans', sans-serif" font-size="8.5" font-weight="700">Score: 95</text>

  <!-- Column 3: Offers -->
  <rect x="272" y="16" width="112" height="208" rx="8" fill="#ecfdf5"/>
  <text x="282" y="34" fill="#047857" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="700">OFFER (2)</text>
  <rect x="278" y="44" width="100" height="74" rx="6" fill="#ffffff" stroke="#86efac"/>
  <text x="286" y="62" fill="#0f172a" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="700">QuickBite</text>
  <text x="286" y="76" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="9.5">SDE Intern</text>
  <text x="286" y="92" fill="#047857" font-family="'JetBrains Mono', monospace" font-size="10" font-weight="700">₹40,000/mo</text>
  <rect x="286" y="98" width="82" height="14" rx="3" fill="#d1fae5"/>
  <text x="290" y="108" fill="#065f46" font-family="'Plus Jakarta Sans', sans-serif" font-size="7.5" font-weight="700">OFFER VERIFIED</text>
</svg>"""

# 7. Feat 6: Interview Prep
feat_prep_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 240" fill="none">
  <rect width="400" height="240" rx="12" fill="#0f172a"/>
  <!-- Header -->
  <rect x="16" y="16" width="368" height="34" rx="6" fill="#1e293b"/>
  <text x="28" y="37" fill="#38bdf8" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="700">152 Technical Interview Questions</text>
  <rect x="304" y="23" width="68" height="20" rx="10" fill="#38bdf8" fill-opacity="0.15"/>
  <text x="312" y="37" fill="#38bdf8" font-family="'JetBrains Mono', monospace" font-size="10" font-weight="700">HARD</text>

  <!-- Question Box -->
  <rect x="16" y="60" width="368" height="52" rx="6" fill="#1e293b"/>
  <text x="28" y="80" fill="#f8fafc" font-family="'Plus Jakarta Sans', sans-serif" font-size="11.5" font-weight="600">
    Q: How do you design an idempotent payment webhook consumer?
  </text>
  <text x="28" y="98" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5">
    Asked at: PaySphere, NexusFin, ApexTech &bull; Distributed Systems
  </text>

  <!-- Code / Model Answer -->
  <rect x="16" y="122" width="368" height="102" rx="6" fill="#0f172a" stroke="#334155"/>
  <text x="28" y="142" fill="#e2e8f0" font-family="'JetBrains Mono', monospace" font-size="10.5">
    <tspan fill="#f43f5e">async def</tspan> <tspan fill="#38bdf8">process_event</tspan>(event_id: str):
  </text>
  <text x="44" y="160" fill="#e2e8f0" font-family="'JetBrains Mono', monospace" font-size="10.5">
    <tspan fill="#f43f5e">if await</tspan> redis.set(f"evt:{event_id}", 1, nx=True, ex=86400):
  </text>
  <text x="60" y="178" fill="#10b981" font-family="'JetBrains Mono', monospace" font-size="10.5">
    # Process transactional ledger update safely
  </text>
  <text x="44" y="196" fill="#e2e8f0" font-family="'JetBrains Mono', monospace" font-size="10.5">
    <tspan fill="#f43f5e">return</tspan> {"status": "duplicate_ignored"}
  </text>
</svg>"""

# 8. Tool 1: Browser Extension
tool_extension_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 320" fill="none">
  <rect width="540" height="320" rx="16" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.5"/>
  <!-- Fake Browser Chrome -->
  <rect x="16" y="16" width="508" height="38" rx="8" fill="#ffffff" stroke="#cbd5e1"/>
  <circle cx="36" cy="35" r="4" fill="#f43f5e"/>
  <circle cx="48" cy="35" r="4" fill="#f59e0b"/>
  <circle cx="60" cy="35" r="4" fill="#10b981"/>
  <rect x="80" y="24" width="360" height="22" rx="11" fill="#f1f5f9"/>
  <text x="96" y="39" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">https://campuslink-jobs.org/internship/detail/fullstack-...</text>
  
  <!-- Page Background Content -->
  <rect x="16" y="66" width="310" height="238" rx="8" fill="#ffffff" stroke="#e2e8f0"/>
  <rect x="32" y="86" width="180" height="14" rx="4" fill="#0f172a"/>
  <rect x="32" y="108" width="100" height="10" rx="3" fill="#64748b"/>
  <rect x="32" y="126" width="270" height="60" rx="4" fill="#f8fafc"/>
  
  <!-- Floating Nextern Extension Overlay -->
  <g filter="drop-shadow(0 16px 28px rgba(29, 78, 216, 0.16))">
    <rect x="290" y="66" width="234" height="238" rx="12" fill="#ffffff" stroke="#1d4ed8" stroke-width="2"/>
    <rect x="290" y="66" width="234" height="42" rx="12" fill="#1d4ed8"/>
    <text x="306" y="92" fill="#ffffff" font-family="'Plus Jakarta Sans', sans-serif" font-size="13" font-weight="800">NEXTERN SAFETY</text>
    
    <rect x="304" y="120" width="206" height="52" rx="8" fill="#ecfdf5" stroke="#a7f3d0"/>
    <circle cx="324" cy="146" r="12" fill="#10b981"/>
    <path d="M319 146 L323 150 L330 142" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
    <text x="344" y="142" fill="#065f46" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="700">VERIFIED GENUINE</text>
    <text x="344" y="156" fill="#047857" font-family="'JetBrains Mono', monospace" font-size="10">Trust Score: 94/100</text>
    
    <text x="304" y="192" fill="#475569" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">&bull; Domain registered 6 yrs ago</text>
    <text x="304" y="210" fill="#475569" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">&bull; Zero upfront deposit clauses</text>
    <text x="304" y="228" fill="#475569" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">&bull; 14 alumni seniors verified</text>

    <rect x="304" y="246" width="206" height="36" rx="6" fill="#1d4ed8"/>
    <text x="340" y="268" fill="#ffffff" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="700">Apply Safely &rarr;</text>
  </g>
</svg>"""

# 9. Tool 2: Nextern Bot
tool_bot_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 320" fill="none">
  <rect width="540" height="320" rx="16" fill="#0f172a"/>
  <!-- Bot Header -->
  <rect x="16" y="16" width="508" height="48" rx="10" fill="#1e293b"/>
  <circle cx="44" cy="40" r="14" fill="#1d4ed8"/>
  <path d="M38 40 L42 44 L50 36" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <text x="68" y="37" fill="#ffffff" font-family="'Plus Jakarta Sans', sans-serif" font-size="13" font-weight="700">Nextern Bot (@nextern_verify_bot)</text>
  <text x="68" y="51" fill="#10b981" font-family="'JetBrains Mono', monospace" font-size="10.5">&bull; Online &bull; Instant Scam Analyzer</text>

  <!-- Telegram Message 1 (Forwarded) -->
  <rect x="32" y="78" width="340" height="66" rx="10" fill="#1e293b"/>
  <text x="44" y="96" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5">Forwarded from: Student Jobs India</text>
  <text x="44" y="114" fill="#f8fafc" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="600">
    "Part time data typing: ₹35,000/month. Pay ₹1,500 registration kit to start immediately."
  </text>
  <text x="320" y="136" fill="#64748b" font-family="'JetBrains Mono', monospace" font-size="9.5">14:22</text>

  <!-- Bot Response -->
  <rect x="120" y="156" width="390" height="136" rx="12" fill="#1e293b" stroke="#f43f5e" stroke-width="1.5"/>
  <rect x="136" y="170" width="104" height="22" rx="11" fill="#fee2e2"/>
  <text x="146" y="185" fill="#dc2626" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="800">SCAM WARNING</text>
  <text x="250" y="185" fill="#f8fafc" font-family="'JetBrains Mono', monospace" font-size="12" font-weight="700">Risk Score: 96/100</text>

  <text x="136" y="210" fill="#fca5a5" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="600">
    ✕ Upfront fee demand disguised as "kit fee"
  </text>
  <text x="136" y="228" fill="#fca5a5" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="600">
    ✕ Unrealistic data-entry salary (₹35k/mo vs market ₹6k)
  </text>
  <text x="136" y="246" fill="#fca5a5" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="600">
    ✕ No registered entity or valid domain provided
  </text>
  <text x="136" y="272" fill="#38bdf8" font-family="'Plus Jakarta Sans', sans-serif" font-size="11.5" font-weight="700">
    Nextern Advice: Block sender and do not transfer funds.
  </text>
</svg>"""

# 10. Persona: For Students
for_students_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 320" fill="none">
  <rect width="540" height="320" rx="16" fill="#eff6ff" stroke="#bfdbfe" stroke-width="1.5"/>
  <!-- Student Dashboard Mockup -->
  <rect x="20" y="20" width="500" height="280" rx="12" fill="#ffffff" stroke="#dbeafe"/>
  <!-- Header Bar -->
  <rect x="20" y="20" width="500" height="44" rx="12" fill="#f8fafc" stroke="#e2e8f0"/>
  <text x="40" y="47" fill="#0f172a" font-family="'Plus Jakarta Sans', sans-serif" font-size="13" font-weight="800">Student Protection Hub</text>
  <rect x="380" y="32" width="124" height="20" rx="10" fill="#dbeafe"/>
  <text x="390" y="46" fill="#1d4ed8" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="700">100% Free For Students</text>

  <!-- Content 3 cards -->
  <rect x="40" y="80" width="216" height="90" rx="8" fill="#f8fafc" stroke="#e2e8f0"/>
  <text x="52" y="104" fill="#0f172a" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="700">Verified Stipends Only</text>
  <text x="52" y="122" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">Zero unpaid exploitation disguised as "free trials".</text>
  <text x="52" y="152" fill="#10b981" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700">✓ ₹20,000 - ₹85,000/mo</text>

  <rect x="272" y="80" width="216" height="90" rx="8" fill="#f8fafc" stroke="#e2e8f0"/>
  <text x="284" y="104" fill="#0f172a" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="700">Senior Transparency</text>
  <text x="284" y="122" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">Actual batch reviews before you submit your resume.</text>
  <text x="284" y="152" fill="#1d4ed8" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700">★ 4.9/5 from 53 seniors</text>

  <!-- Bottom Strip -->
  <rect x="40" y="184" width="448" height="96" rx="8" fill="#eff6ff" stroke="#bfdbfe"/>
  <text x="56" y="212" fill="#1e3a8a" font-family="'Plus Jakarta Sans', sans-serif" font-size="13" font-weight="800">Your Student Privacy Guarantee</text>
  <text x="56" y="234" fill="#1d4ed8" font-family="'Plus Jakarta Sans', sans-serif" font-size="11.5">
    We do not sell student resumes, scrap phone numbers, or allow third-party marketing spammers.
  </text>
  <text x="56" y="258" fill="#047857" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="700">
    🔒 Encrypted client storage &bull; Zero recruiter tracking spam
  </text>
</svg>"""

# 11. Persona: For Organisers
for_organisers_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 320" fill="none">
  <rect width="540" height="320" rx="16" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.5"/>
  <rect x="20" y="20" width="500" height="280" rx="12" fill="#ffffff" stroke="#cbd5e1"/>
  
  <rect x="20" y="20" width="500" height="44" rx="12" fill="#0f172a"/>
  <text x="40" y="47" fill="#ffffff" font-family="'Plus Jakarta Sans', sans-serif" font-size="13" font-weight="800">Organiser & Employer Dashboard</text>
  <rect x="360" y="32" width="144" height="20" rx="10" fill="#10b981"/>
  <text x="370" y="46" fill="#ffffff" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="700">✓ VERIFIED ORGANISER</text>

  <!-- Content 2 Columns -->
  <rect x="40" y="80" width="216" height="100" rx="8" fill="#f8fafc" stroke="#e2e8f0"/>
  <text x="52" y="104" fill="#0f172a" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="700">Direct Campus Reach</text>
  <text x="52" y="122" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">Pre-vetted engineering & product candidates from top colleges across India.</text>
  <text x="52" y="162" fill="#1d4ed8" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700">Zero Ghost Applications</text>

  <rect x="272" y="80" width="216" height="100" rx="8" fill="#f8fafc" stroke="#e2e8f0"/>
  <text x="284" y="104" fill="#0f172a" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="700">Verified Recruiter Badge</text>
  <text x="284" y="122" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">Your listings stand out with the gold verified seal and high student trust score.</text>
  <text x="284" y="162" fill="#10b981" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700">3x Higher Reply Rates</text>

  <rect x="40" y="196" width="448" height="84" rx="8" fill="#f0fdf4" stroke="#bbf7d0"/>
  <text x="56" y="222" fill="#166534" font-family="'Plus Jakarta Sans', sans-serif" font-size="12.5" font-weight="700">Fair Review & Fast Appeal Rights</text>
  <text x="56" y="242" fill="#15803d" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">
    Transparent dispute resolution. 24-hour response on any mistaken algorithmic red flag.
  </text>
  <text x="56" y="264" fill="#166534" font-family="'JetBrains Mono', monospace" font-size="10.5">Human moderator queue review turnaround &lt; 24h</text>
</svg>"""

# 12. Support Contact Card
support_trust_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 380" fill="none">
  <rect width="460" height="380" rx="16" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.5"/>
  <rect x="24" y="24" width="412" height="332" rx="12" fill="#ffffff" stroke="#dbeafe"/>
  
  <rect x="44" y="44" width="60" height="60" rx="30" fill="#eff6ff" stroke="#bfdbfe" stroke-width="2"/>
  <circle cx="74" cy="68" r="14" fill="#1d4ed8"/>
  <path d="M68 68 L72 72 L80 64" stroke="#fff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
  
  <text x="120" y="66" fill="#0f172a" font-family="'Plus Jakarta Sans', sans-serif" font-size="17" font-weight="800">Trust &amp; Verification Team</text>
  <text x="120" y="86" fill="#1d4ed8" font-family="'Plus Jakarta Sans', sans-serif" font-size="12.5" font-weight="600">Dedicated Human Moderation Desk</text>
  
  <rect x="44" y="124" width="372" height="1" fill="#e2e8f0"/>
  
  <text x="44" y="156" fill="#334155" font-family="'Plus Jakarta Sans', sans-serif" font-size="13" font-weight="600">What happens after you submit?</text>
  
  <circle cx="56" cy="186" r="10" fill="#eff6ff"/>
  <text x="53" y="190" fill="#1d4ed8" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700">1</text>
  <text x="76" y="190" fill="#475569" font-family="'Plus Jakarta Sans', sans-serif" font-size="12">Domain DNS and corporate registration checks</text>

  <circle cx="56" cy="222" r="10" fill="#eff6ff"/>
  <text x="53" y="226" fill="#1d4ed8" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700">2</text>
  <text x="76" y="226" fill="#475569" font-family="'Plus Jakarta Sans', sans-serif" font-size="12">Work email authentication via dedicated verification token</text>

  <circle cx="56" cy="258" r="10" fill="#eff6ff"/>
  <text x="53" y="262" fill="#1d4ed8" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700">3</text>
  <text x="76" y="262" fill="#475569" font-family="'Plus Jakarta Sans', sans-serif" font-size="12">Verified Organiser badge issued to your company profile</text>

  <rect x="44" y="286" width="372" height="50" rx="8" fill="#f0fdf4" stroke="#bbf7d0"/>
  <text x="60" y="306" fill="#166534" font-family="'Plus Jakarta Sans', sans-serif" font-size="11.5" font-weight="700">Verification Turnaround: Within 24 Hours</text>
  <text x="60" y="324" fill="#15803d" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">Direct support: verification@nextern.in</text>
</svg>"""

hero_laptop_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 460" fill="none">
  <rect width="720" height="460" fill="#0f172a"/>
  <!-- Top App Header -->
  <rect x="0" y="0" width="720" height="52" fill="#1e293b"/>
  <rect x="20" y="16" width="20" height="20" rx="4" fill="#1d4ed8"/>
  <path d="M25 31 V20 M25 20 L31 29 L37 21" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
  <text x="48" y="32" fill="#ffffff" font-family="'Plus Jakarta Sans', sans-serif" font-size="16" font-weight="800">nextern</text>
  
  <rect x="160" y="12" width="280" height="28" rx="14" fill="#0f172a" stroke="#334155"/>
  <text x="180" y="31" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="12">Search 200+ verified listings...</text>
  
  <rect x="600" y="12" width="100" height="28" rx="14" fill="#1d4ed8"/>
  <text x="618" y="30" fill="#ffffff" font-family="'Plus Jakarta Sans', sans-serif" font-size="11.5" font-weight="700">Check URL</text>

  <!-- Filter Pills -->
  <rect x="20" y="68" width="60" height="24" rx="12" fill="#1d4ed8"/>
  <text x="36" y="84" fill="#ffffff" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="700">All (200)</text>
  <rect x="88" y="68" width="104" height="24" rx="12" fill="#1e293b"/>
  <text x="100" y="84" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">Internships (60)</text>
  <rect x="200" y="68" width="84" height="24" rx="12" fill="#1e293b"/>
  <text x="212" y="84" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">Jobs (40)</text>
  <rect x="292" y="68" width="108" height="24" rx="12" fill="#1e293b"/>
  <text x="304" y="84" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="11">Hackathons (30)</text>

  <!-- Listing Card 1 -->
  <rect x="20" y="108" width="680" height="152" rx="10" fill="#1e293b" stroke="#334155"/>
  <rect x="40" y="126" width="44" height="44" rx="8" fill="#dbeafe"/>
  <text x="48" y="153" fill="#1d4ed8" font-family="'Plus Jakarta Sans', sans-serif" font-size="18" font-weight="800">QB</text>
  <text x="96" y="144" fill="#ffffff" font-family="'Plus Jakarta Sans', sans-serif" font-size="16" font-weight="700">QuickBite &bull; SDE Backend Intern</text>
  <text x="96" y="164" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="12">Bengaluru &bull; Remote Friendly &bull; 6 Months &bull; Python / Go / Redis</text>
  
  <rect x="96" y="180" width="112" height="22" rx="6" fill="#0f172a"/>
  <text x="106" y="195" fill="#38bdf8" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700">₹40,000 / month</text>
  <rect x="216" y="180" width="120" height="22" rx="6" fill="#064e3b"/>
  <text x="226" y="195" fill="#34d399" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="700">✓ PPO Available</text>
  
  <!-- Risk Score Badge -->
  <rect x="548" y="126" width="132" height="34" rx="17" fill="#064e3b" stroke="#059669"/>
  <circle cx="566" cy="143" r="8" fill="#10b981"/>
  <path d="M563 143 L565 145 L570 140" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>
  <text x="580" y="148" fill="#a7f3d0" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="700">Score: 98 (Clean)</text>

  <!-- Listing Card 2 -->
  <rect x="20" y="274" width="680" height="152" rx="10" fill="#1e293b" stroke="#334155"/>
  <rect x="40" y="292" width="44" height="44" rx="8" fill="#ede9fe"/>
  <text x="48" y="319" fill="#7c3aed" font-family="'Plus Jakarta Sans', sans-serif" font-size="18" font-weight="800">PS</text>
  <text x="96" y="310" fill="#ffffff" font-family="'Plus Jakarta Sans', sans-serif" font-size="16" font-weight="700">PaySphere &bull; Full Stack Platform Intern</text>
  <text x="96" y="330" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="12">Bengaluru &bull; React / Node.js &bull; Verified Alumni Reviews</text>
  <rect x="96" y="346" width="112" height="22" rx="6" fill="#0f172a"/>
  <text x="106" y="361" fill="#38bdf8" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700">₹35,000 / month</text>
  
  <rect x="548" y="292" width="132" height="34" rx="17" fill="#064e3b" stroke="#059669"/>
  <circle cx="566" cy="309" r="8" fill="#10b981"/>
  <path d="M563 309 L565 311 L570 306" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>
  <text x="580" y="314" fill="#a7f3d0" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="700">Score: 95 (Clean)</text>
</svg>"""

hero_phone_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 280 480" fill="none">
  <rect width="280" height="480" rx="36" fill="#ffffff" stroke="#0f172a" stroke-width="6"/>
  <!-- Notch -->
  <rect x="90" y="8" width="100" height="18" rx="9" fill="#0f172a"/>
  <circle cx="160" cy="17" r="4" fill="#1e293b"/>
  
  <!-- Status Bar -->
  <text x="24" y="22" fill="#0f172a" font-family="'Plus Jakarta Sans', sans-serif" font-size="10" font-weight="700">9:41</text>
  <text x="220" y="22" fill="#0f172a" font-family="'Plus Jakarta Sans', sans-serif" font-size="10" font-weight="700">5G  100%</text>

  <!-- App Header -->
  <rect x="16" y="38" width="248" height="36" rx="8" fill="#eff6ff"/>
  <text x="28" y="61" fill="#1d4ed8" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="800">NEXTERN SCAM CHECK</text>
  
  <!-- URL Scan Input -->
  <rect x="16" y="84" width="248" height="42" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="26" y="102" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="9.5">Pasted Telegram Link</text>
  <text x="26" y="118" fill="#0f172a" font-family="'JetBrains Mono', monospace" font-size="10" font-weight="600">t.me/typing_jobs_wfh_...</text>

  <!-- Risk Gauge Card -->
  <rect x="16" y="136" width="248" height="196" rx="12" fill="#fff1f2" stroke="#fecdd3" stroke-width="1.5"/>
  <circle cx="140" cy="192" r="38" fill="#fee2e2" stroke="#f43f5e" stroke-width="4" stroke-dasharray="210 30"/>
  <text x="126" y="196" fill="#be123c" font-family="'JetBrains Mono', monospace" font-size="22" font-weight="800">96</text>
  <text x="122" y="210" fill="#9f1239" font-family="'Plus Jakarta Sans', sans-serif" font-size="9">RISK SCORE</text>
  
  <text x="140" y="254" text-anchor="middle" fill="#881337" font-family="'Plus Jakarta Sans', sans-serif" font-size="13" font-weight="800">HIGH RISK SCAM</text>
  <text x="140" y="272" text-anchor="middle" fill="#9f1239" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5">₹2,500 Upfront Fee Demanded</text>

  <rect x="28" y="286" width="224" height="34" rx="6" fill="#be123c"/>
  <text x="140" y="307" text-anchor="middle" fill="#ffffff" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="700">DO NOT PROCEED &bull; BLOCKED</text>

  <!-- Trust Details -->
  <rect x="16" y="342" width="248" height="116" rx="10" fill="#f8fafc" stroke="#e2e8f0"/>
  <text x="26" y="362" fill="#0f172a" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="700">Analysis Breakdown</text>
  <text x="26" y="382" fill="#dc2626" font-family="'Plus Jakarta Sans', sans-serif" font-size="10">✕ Security deposit demand: +65 pts</text>
  <text x="26" y="400" fill="#dc2626" font-family="'Plus Jakarta Sans', sans-serif" font-size="10">✕ Anonymous Telegram contact: +20 pts</text>
  <text x="26" y="418" fill="#dc2626" font-family="'Plus Jakarta Sans', sans-serif" font-size="10">✕ Salary 5x above market typing: +15 pts</text>
  <text x="26" y="442" fill="#15803d" font-family="'Plus Jakarta Sans', sans-serif" font-size="10" font-weight="600">Saved by Nextern verification engine</text>
</svg>"""

files = {
    "pain_illustration.svg": pain_svg,
    "feat_scanner.svg": feat_scanner_svg,
    "feat_domain.svg": feat_domain_svg,
    "feat_offer.svg": feat_offer_svg,
    "feat_reviews.svg": feat_reviews_svg,
    "feat_tracker.svg": feat_tracker_svg,
    "feat_prep.svg": feat_prep_svg,
    "tool_extension.svg": tool_extension_svg,
    "tool_bot.svg": tool_bot_svg,
    "for_students.svg": for_students_svg,
    "for_organisers.svg": for_organisers_svg,
    "support_trust.svg": support_trust_svg,
    "hero_laptop_screen.svg": hero_laptop_svg,
    "hero_phone_screen.svg": hero_phone_svg
}

for name, content in files.items():
    path = os.path.join("static", "mockups", name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Generated {path} ({len(content)} bytes)")

print("All mockups generated successfully.")

