"""
Generates 11 completely original flat vector SVG illustrations for Nextern.
Visual Language:
- Lavender and soft purple palette (#9B97EA, #6E64C8, #12183A, #E4E1FA, #D9D5F7)
- Flat vector shapes, no black outlines
- Deep navy and purple clothing
- Clean white detail lines
- Warm skin tones, inclusive casting
- Soft organic lavender blobs and floating circle/ring decor
- All files well under 40KB
"""

import os

OUT_DIR = "static/illustrations"
os.makedirs(OUT_DIR, exist_ok=True)

# -----------------------------------------------------------------------------
# 1. Hero Illustration: Student and Senior inspecting offer letter with magnifier
# -----------------------------------------------------------------------------
hero_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 520" fill="none" role="img" aria-label="Student and senior inspecting an offer letter through a large magnifying glass with floating verification cards">
  <defs>
    <filter id="soft-card-shadow" x="-10%" y="-10%" width="125%" height="130%" filterUnits="userSpaceOnUse">
      <feDropShadow dx="0" dy="12" stdDeviation="16" flood-color="#12183A" flood-opacity="0.10" />
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#6E64C8" flood-opacity="0.08" />
    </filter>
    <filter id="lens-glow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="8" stdDeviation="12" flood-color="#6E64C8" flood-opacity="0.25" />
    </filter>
    <linearGradient id="blob-grad-1" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#E4E1FA" />
      <stop offset="100%" stop-color="#D9D5F7" />
    </linearGradient>
    <linearGradient id="blob-grad-2" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#D9D5F7" stop-color-opacity="0.8" />
      <stop offset="100%" stop-color="#ECEAFB" />
    </linearGradient>
    <linearGradient id="glass-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.75" />
      <stop offset="40%" stop-color="#E4E1FA" stop-opacity="0.35" />
      <stop offset="100%" stop-color="#6E64C8" stop-opacity="0.15" />
    </linearGradient>
  </defs>

  <!-- Background Organic Blobs -->
  <g class="blob-layer">
    <!-- Big Organic Blob 1 -->
    <path d="M 120,240 C 90,140 180,60 300,50 C 430,40 540,110 570,210 C 600,310 520,430 400,450 C 270,470 150,420 110,340 C 90,300 130,280 120,240 Z" fill="url(#blob-grad-1)" />
    <!-- Secondary Overlapping Blob 2 -->
    <path d="M 220,290 C 200,210 260,150 350,140 C 450,130 520,180 540,260 C 560,340 500,420 410,430 C 310,440 230,370 220,290 Z" fill="url(#blob-grad-2)" opacity="0.85" />
    <!-- Subtle Small Floating Circles & Ring Decor -->
    <circle cx="80" cy="180" r="10" fill="#D9D5F7" opacity="0.7" />
    <circle cx="110" cy="140" r="5" fill="#6E64C8" opacity="0.4" />
    <circle cx="590" cy="130" r="14" fill="#E4E1FA" />
    <circle cx="620" cy="170" r="6" fill="#9B97EA" opacity="0.6" />
    <circle cx="560" cy="420" r="9" fill="#D9D5F7" opacity="0.8" />
    <circle cx="160" cy="440" r="7" fill="#6E64C8" opacity="0.3" />

    <!-- Ring-Plus-Dot Decor Accents -->
    <g transform="translate(70, 310)">
      <circle cx="12" cy="12" r="10" stroke="#6E64C8" stroke-width="2" fill="none" opacity="0.35" />
      <circle cx="12" cy="12" r="3" fill="#6E64C8" opacity="0.5" />
    </g>
    <g transform="translate(580, 290)">
      <circle cx="12" cy="12" r="12" stroke="#6E64C8" stroke-width="2.5" fill="none" opacity="0.3" />
      <circle cx="12" cy="12" r="4" fill="#6E64C8" opacity="0.45" />
    </g>
  </g>

  <!-- Characters Layer -->
  <g class="characters-layer">
    <!-- STUDENT (Left: sitting, inspecting paper) -->
    <g id="student-character">
      <!-- Shadow under student -->
      <ellipse cx="230" cy="415" rx="75" ry="14" fill="#12183A" opacity="0.08" />

      <!-- Legs (Navy trousers) -->
      <!-- Left leg bent forward -->
      <path d="M 205,320 C 190,340 180,365 175,395 C 195,400 220,400 230,392 C 225,365 225,340 225,320 Z" fill="#12183A" />
      <!-- Right leg crossed -->
      <path d="M 225,320 C 245,340 270,360 295,375 C 285,390 265,395 240,385 C 225,365 215,340 225,320 Z" fill="#182046" />

      <!-- Shoes (Clean flat white sneakers with purple soles) -->
      <path d="M 160,395 C 170,390 190,390 195,402 C 190,408 165,412 155,408 C 152,402 155,397 160,395 Z" fill="#FFFFFF" />
      <path d="M 155,408 L 195,408 L 192,412 L 153,412 Z" fill="#6E64C8" />
      <path d="M 290,375 C 305,372 320,380 322,390 C 315,398 295,400 285,395 C 282,388 285,380 290,375 Z" fill="#FFFFFF" />
      <path d="M 285,395 L 322,390 L 324,394 L 285,398 Z" fill="#6E64C8" />

      <!-- Torso (Soft lavender-purple sweatshirt) -->
      <path d="M 195,245 C 195,225 215,220 235,220 C 255,220 265,225 265,245 L 255,325 C 250,335 200,335 195,325 Z" fill="#8A82D8" />
      <!-- White crew neck collar -->
      <path d="M 220,220 C 225,227 238,227 242,220 C 248,221 245,226 235,228 C 225,228 221,222 220,220 Z" fill="#FFFFFF" />

      <!-- Left Arm & Hand holding bottom of document -->
      <path d="M 198,245 C 180,265 170,285 185,305 C 195,300 205,285 210,265 Z" fill="#8A82D8" />
      <!-- Hand (Warm tan skin) -->
      <circle cx="190" cy="308" r="9" fill="#E0A97E" />

      <!-- Right Arm pointing towards text under magnifier -->
      <path d="M 260,250 C 280,265 300,280 315,285 C 315,275 295,260 275,245 Z" fill="#7870CE" />
      <circle cx="320" cy="285" r="8" fill="#E0A97E" />

      <!-- Head & Neck -->
      <path d="M 228,205 L 238,205 L 238,222 L 228,222 Z" fill="#E0A97E" />
      <!-- Head -->
      <ellipse cx="233" cy="185" rx="19" ry="22" fill="#E0A97E" />
      <!-- Hair (Deep navy, modern styled crop) -->
      <path d="M 213,185 C 213,165 225,160 240,162 C 255,164 256,175 254,185 C 248,178 238,175 228,178 C 220,180 215,183 213,185 Z" fill="#12183A" />
      <!-- Ear -->
      <circle cx="214" cy="186" r="4.5" fill="#D39768" />
      <!-- Friendly eye and smile (clean white/navy) -->
      <ellipse cx="240" cy="183" rx="2" ry="2.5" fill="#12183A" />
      <path d="M 238,193 C 242,197 248,196 250,192" stroke="#12183A" stroke-width="1.8" stroke-linecap="round" fill="none" />
    </g>

    <!-- SENIOR (Right: standing/leaning forward with large magnifying glass) -->
    <g id="senior-character">
      <!-- Shadow under senior -->
      <ellipse cx="440" cy="425" rx="65" ry="13" fill="#12183A" opacity="0.08" />

      <!-- Legs (Deep navy formal pants) -->
      <path d="M 425,320 L 415,405 L 435,407 L 442,320 Z" fill="#12183A" />
      <path d="M 445,320 L 452,403 L 472,405 L 460,320 Z" fill="#182046" />
      <!-- Shoes (Navy / Purple loafers) -->
      <path d="M 405,405 C 415,400 435,402 438,414 L 405,414 Z" fill="#12183A" />
      <path d="M 448,403 C 458,398 475,400 478,412 L 448,412 Z" fill="#12183A" />

      <!-- Torso (Classic solid purple sweater #6E64C8) -->
      <path d="M 410,230 C 400,220 460,205 475,230 L 465,325 C 445,330 425,330 415,325 Z" fill="#6E64C8" />
      <!-- White collared shirt peek -->
      <path d="M 432,215 L 442,228 L 452,215 L 442,220 Z" fill="#FFFFFF" />

      <!-- Right Arm (holding upper glass handle) -->
      <path d="M 420,240 C 390,260 370,270 345,268 C 345,280 375,285 410,265 Z" fill="#5E54BC" />
      <!-- Hand holding magnifier handle -->
      <ellipse cx="342" cy="272" rx="9" ry="9" fill="#F5B895" />

      <!-- Left Arm (resting gently on waist / leaning forward) -->
      <path d="M 465,240 C 485,260 490,290 475,305 C 468,300 465,285 455,265 Z" fill="#6E64C8" />
      <circle cx="475" cy="308" r="8" fill="#F5B895" />

      <!-- Neck & Head -->
      <path d="M 436,200 L 446,200 L 446,218 L 436,218 Z" fill="#F5B895" />
      <ellipse cx="440" cy="180" rx="19" ry="22" fill="#F5B895" />
      <!-- Hair (Short neat style, deep navy) -->
      <path d="M 423,178 C 423,158 440,154 455,158 C 463,165 464,175 462,185 C 455,178 445,175 435,176 C 428,177 425,180 423,178 Z" fill="#12183A" />
      <!-- Ear -->
      <circle cx="458" cy="182" r="4.5" fill="#E8A47D" />
      <!-- Eye looking down through lens, confident mentor smile -->
      <ellipse cx="433" cy="180" rx="2" ry="2.5" fill="#12183A" />
      <path d="M 430,190 C 434,194 440,193 443,189" stroke="#12183A" stroke-width="1.8" stroke-linecap="round" fill="none" />
    </g>

    <!-- THE OFFER LETTER DOCUMENT (Held between student & senior) -->
    <g id="offer-letter-doc" transform="translate(230, 260) rotate(-6)">
      <!-- Main Paper Sheet (White card, soft shadow) -->
      <rect x="0" y="0" width="165" height="135" rx="8" fill="#FFFFFF" stroke="#E4E0F6" stroke-width="2" filter="url(#soft-card-shadow)" />
      <!-- Letterhead header strip -->
      <rect x="14" y="14" width="38" height="6" rx="3" fill="#6E64C8" />
      <rect x="56" y="15" width="45" height="4" rx="2" fill="#D9D5F7" />
      <!-- Dummy text lines -->
      <rect x="14" y="30" width="135" height="4" rx="2" fill="#ECEAFB" />
      <rect x="14" y="40" width="120" height="4" rx="2" fill="#ECEAFB" />
      <rect x="14" y="50" width="130" height="4" rx="2" fill="#ECEAFB" />
      <rect x="14" y="60" width="95" height="4" rx="2" fill="#ECEAFB" />
      <!-- Stamp placeholder at bottom right -->
      <circle cx="138" cy="108" r="14" fill="#F8F7FD" stroke="#D9D5F7" stroke-dasharray="3 2" />
    </g>

    <!-- THE LARGE MAGNIFYING GLASS (Over the offer letter) -->
    <g id="magnifying-glass" filter="url(#lens-glow)">
      <!-- Magnifier Handle (Navy and Purple) -->
      <line x1="340" y1="275" x2="390" y2="235" stroke="#12183A" stroke-width="14" stroke-linecap="round" />
      <line x1="342" y1="273" x2="365" y2="254" stroke="#6E64C8" stroke-width="10" stroke-linecap="round" />
      <circle cx="390" cy="235" r="7" fill="#6E64C8" />

      <!-- Magnifier Lens Torus/Rim (Bold Purple #6E64C8) -->
      <circle cx="295" cy="315" r="58" stroke="#6E64C8" stroke-width="10" fill="url(#glass-grad)" />
      <!-- Inner Rim accent -->
      <circle cx="295" cy="315" r="53" stroke="#9B97EA" stroke-width="2" fill="none" opacity="0.6" />

      <!-- RED "ASKS FOR FEE" FLAG UNDER THE LENS -->
      <g transform="translate(250, 290)">
        <!-- Highlighted predatory line -->
        <rect x="0" y="0" width="90" height="26" rx="6" fill="#FEE2E2" stroke="#EF4444" stroke-width="1.5" />
        <!-- Red alert icon -->
        <circle cx="13" cy="13" r="7" fill="#EF4444" />
        <text x="10.5" y="17" fill="#FFFFFF" font-family="'Montserrat', sans-serif" font-size="11" font-weight="800">!</text>
        <!-- Red Flag text -->
        <text x="25" y="12" fill="#991B1B" font-family="'Montserrat', sans-serif" font-size="8" font-weight="700">RED FLAG</text>
        <text x="25" y="21" fill="#DC2626" font-family="'Montserrat', sans-serif" font-size="7.5" font-weight="600">Asks for ₹2,500 fee</text>
      </g>

      <!-- Glass specular reflection sweep -->
      <path d="M 260,275 C 275,268 315,268 335,285 C 325,280 290,278 270,285 Z" fill="#FFFFFF" opacity="0.65" />
    </g>
  </g>

  <!-- Floating Cards Around Hero Scene (with gentle parallax feel) -->
  <g class="floating-cards-layer">
    <!-- 1. Top Left: Green "Verified Listing" Card -->
    <g class="float-card-1" transform="translate(45, 60)" filter="url(#soft-card-shadow)">
      <rect width="185" height="72" rx="14" fill="#FFFFFF" stroke="#E5E2F7" stroke-width="1.5" />
      <!-- Emerald Status Dot & Tag -->
      <rect x="14" y="12" width="70" height="18" rx="9" fill="#ECFDF5" />
      <circle cx="23" cy="21" r="3.5" fill="#10B981" />
      <text x="31" y="24" fill="#065F46" font-family="'Montserrat', sans-serif" font-size="9" font-weight="700">VERIFIED</text>
      <text x="14" y="46" fill="#12183A" font-family="'Montserrat', sans-serif" font-size="11.5" font-weight="700">Nexus Labs • Dev</text>
      <text x="14" y="60" fill="#6E64C8" font-family="'Montserrat', sans-serif" font-size="9.5" font-weight="600">₹45,000/mo • ₹0 Fee</text>
      <!-- Mini Checkmark Seal -->
      <circle cx="158" cy="36" r="14" fill="#6E64C8" />
      <path d="M 152,36 L 156,40 L 164,32" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none" />
    </g>

    <!-- 2. Top Right: Risk Score Ring Card -->
    <g class="float-card-2" transform="translate(505, 50)" filter="url(#soft-card-shadow)">
      <rect width="145" height="68" rx="14" fill="#FFFFFF" stroke="#E5E2F7" stroke-width="1.5" />
      <!-- Risk Score Ring -->
      <circle cx="34" cy="34" r="19" stroke="#E4E1FA" stroke-width="4.5" fill="none" />
      <circle cx="34" cy="34" r="19" stroke="#10B981" stroke-width="4.5" stroke-dasharray="100 20" stroke-linecap="round" fill="none" />
      <text x="24" y="38" fill="#12183A" font-family="'Montserrat', sans-serif" font-size="12" font-weight="800">96</text>
      <!-- Text label -->
      <text x="62" y="29" fill="#12183A" font-family="'Montserrat', sans-serif" font-size="10.5" font-weight="700">Trust Score</text>
      <text x="62" y="44" fill="#059669" font-family="'Montserrat', sans-serif" font-size="9" font-weight="600">Institutional Safe</text>
    </g>

    <!-- 3. Bottom Right: Red Flagged Card (Telegram Scam Blocked) -->
    <g class="float-card-3" transform="translate(485, 335)" filter="url(#soft-card-shadow)">
      <rect width="175" height="74" rx="14" fill="#FFFFFF" stroke="#FECACA" stroke-width="1.5" />
      <!-- Red warning badge -->
      <rect x="14" y="12" width="76" height="18" rx="9" fill="#FEF2F2" />
      <circle cx="23" cy="21" r="3.5" fill="#EF4444" />
      <text x="31" y="24" fill="#991B1B" font-family="'Montserrat', sans-serif" font-size="9" font-weight="700">SCAM TRAP</text>
      <!-- Title & Details -->
      <text x="14" y="46" fill="#12183A" font-family="'Montserrat', sans-serif" font-size="11" font-weight="700">Fake HR on Telegram</text>
      <text x="14" y="60" fill="#DC2626" font-family="'Montserrat', sans-serif" font-size="9.5" font-weight="500">Security deposit scam</text>
      <!-- Red Cross Badge -->
      <circle cx="148" cy="37" r="13" fill="#EF4444" />
      <path d="M 143,32 L 153,42 M 153,32 L 143,42" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" />
    </g>

    <!-- 4. Bottom Left: Zero Fee Guarantee Pill -->
    <g class="float-card-4" transform="translate(30, 365)" filter="url(#soft-card-shadow)">
      <rect width="155" height="42" rx="21" fill="#FFFFFF" stroke="#6E64C8" stroke-width="1.5" />
      <circle cx="24" cy="21" r="10" fill="#6E64C8" />
      <text x="20" y="25" fill="#FFFFFF" font-family="'Montserrat', sans-serif" font-size="11" font-weight="800">✓</text>
      <text x="42" y="25" fill="#12183A" font-family="'Montserrat', sans-serif" font-size="10" font-weight="700">₹0 Upfront Fee Rule</text>
    </g>
  </g>
</svg>"""

with open(os.path.join(OUT_DIR, "hero_magnifier_scene.svg"), "w", encoding="utf-8") as f:
    f.write(hero_svg)

print("1. Generated hero_magnifier_scene.svg")


# -----------------------------------------------------------------------------
# 2. Pain Points: Worried student & Telegram scam message phone
# -----------------------------------------------------------------------------
pain_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 380" fill="none" role="img" aria-label="Worried student reading fake offer letter alongside a phone showing a Telegram recruiter scam message">
  <defs>
    <filter id="pain-shadow" x="-10%" y="-10%" width="125%" height="130%">
      <feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#12183A" flood-opacity="0.08" />
    </filter>
  </defs>

  <!-- Background Soft Lavender Blobs -->
  <path d="M 60,180 C 40,90 120,40 220,35 C 330,30 450,70 480,160 C 510,250 440,340 340,355 C 220,370 80,310 60,230 Z" fill="#E4E1FA" />
  <circle cx="480" cy="80" r="10" fill="#D9D5F7" />
  <circle cx="60" cy="300" r="8" fill="#6E64C8" opacity="0.3" />

  <!-- Worried Student (Left) -->
  <g transform="translate(40, 60)">
    <!-- Shadow under desk/student -->
    <ellipse cx="140" cy="285" rx="90" ry="12" fill="#12183A" opacity="0.07" />
    
    <!-- Desk surface -->
    <rect x="30" y="210" width="200" height="12" rx="6" fill="#FFFFFF" stroke="#D9D5F7" stroke-width="2" />
    <!-- Desk legs -->
    <rect x="45" y="222" width="8" height="60" rx="4" fill="#D9D5F7" />
    <rect x="205" y="222" width="8" height="60" rx="4" fill="#D9D5F7" />

    <!-- Open Laptop on Desk -->
    <polygon points="85,210 145,210 155,185 75,185" fill="#12183A" />
    <rect x="78" y="130" width="74" height="55" rx="4" fill="#12183A" />
    <rect x="82" y="134" width="66" height="47" rx="2" fill="#FFFFFF" />
    <!-- Red alert flag on laptop screen -->
    <rect x="88" y="142" width="54" height="12" rx="3" fill="#FEE2E2" />
    <text x="91" y="151" fill="#DC2626" font-family="'Montserrat', sans-serif" font-size="6.5" font-weight="700">⚠ DEPOSIT DUE</text>
    <rect x="88" y="158" width="50" height="3" rx="1.5" fill="#ECEAFB" />
    <rect x="88" y="164" width="38" height="3" rx="1.5" fill="#ECEAFB" />

    <!-- Worried Student Body -->
    <!-- Torso (Navy Blue Shirt) -->
    <path d="M 155,180 C 150,150 190,140 210,150 C 225,160 220,205 210,230 L 165,230 Z" fill="#12183A" />
    <!-- Right Arm leaning on desk, hand supporting chin -->
    <path d="M 160,185 C 145,200 135,210 148,220 L 165,220 Z" fill="#182046" />
    <circle cx="150" cy="205" r="7" fill="#F5B895" />

    <!-- Neck & Head tilted with worried expression -->
    <rect x="180" y="130" width="12" height="15" fill="#F5B895" />
    <ellipse cx="186" cy="115" rx="16" ry="19" fill="#F5B895" />
    <!-- Hair (Purple/Navy wavy hair) -->
    <path d="M 172,112 C 170,95 185,90 200,92 C 208,98 206,108 204,115 C 196,108 188,106 180,108 Z" fill="#6E64C8" />
    <!-- Furrowed brows and concerned eyes -->
    <path d="M 176,110 L 182,113 M 186,113 L 192,110" stroke="#12183A" stroke-width="1.6" stroke-linecap="round" />
    <ellipse cx="179" cy="116" rx="1.8" ry="2" fill="#12183A" />
    <ellipse cx="189" cy="116" rx="1.8" ry="2" fill="#12183A" />
    <!-- Worried wavy mouth -->
    <path d="M 180,125 Q 185,123 189,126" stroke="#12183A" stroke-width="1.8" stroke-linecap="round" fill="none" />

    <!-- Floating Sweat / Worry Marks -->
    <path d="M 205,100 Q 212,105 210,110 Q 207,112 205,110 Z" fill="#9B97EA" />
  </g>

  <!-- Large Phone displaying Telegram scam message (Right) -->
  <g transform="translate(290, 45)" filter="url(#pain-shadow)">
    <!-- Smartphone Frame -->
    <rect x="0" y="0" width="205" height="295" rx="28" fill="#12183A" />
    <rect x="6" y="6" width="193" height="283" rx="22" fill="#FFFFFF" />
    <!-- Speaker & Camera Notch -->
    <rect x="75" y="12" width="55" height="6" rx="3" fill="#E4E0F6" />

    <!-- Chat Header Bar (Telegram style, Lavender/Navy) -->
    <rect x="6" y="24" width="193" height="42" fill="#F8F7FD" />
    <circle cx="28" cy="45" r="14" fill="#6E64C8" />
    <text x="23" y="50" fill="#FFFFFF" font-family="'Montserrat', sans-serif" font-size="12" font-weight="700">T</text>
    <text x="50" y="42" fill="#12183A" font-family="'Montserrat', sans-serif" font-size="10.5" font-weight="700">HR Recruiter Team</text>
    <text x="50" y="53" fill="#DC2626" font-family="'Montserrat', sans-serif" font-size="8" font-weight="600">Unverified • Telegram</text>

    <!-- Chat Bubble 1 (Incoming recruiter trap message) -->
    <rect x="18" y="78" width="168" height="64" rx="12" fill="#FEE2E2" stroke="#FECACA" stroke-width="1.2" />
    <text x="28" y="94" fill="#991B1B" font-family="'Montserrat', sans-serif" font-size="9" font-weight="700">Congratulations!</text>
    <text x="28" y="108" fill="#B91C1C" font-family="'Montserrat', sans-serif" font-size="8.5">"You are selected for Data Entry.</text>
    <text x="28" y="120" fill="#B91C1C" font-family="'Montserrat', sans-serif" font-size="8.5">Pay ₹2,500 security deposit</text>
    <text x="28" y="132" fill="#B91C1C" font-family="'Montserrat', sans-serif" font-size="8.5">before offer letter release."</text>

    <!-- Red Danger Flag Overlay -->
    <g transform="translate(30, 155)">
      <rect x="0" y="0" width="145" height="34" rx="8" fill="#EF4444" />
      <circle cx="16" cy="17" r="8" fill="#FFFFFF" />
      <text x="13.5" y="21" fill="#EF4444" font-family="'Montserrat', sans-serif" font-size="11" font-weight="900">✕</text>
      <text x="32" y="16" fill="#FFFFFF" font-family="'Montserrat', sans-serif" font-size="9.5" font-weight="800">NEXTERN BLOCKED</text>
      <text x="32" y="26" fill="#FEE2E2" font-family="'Montserrat', sans-serif" font-size="8" font-weight="600">Reported by 48 students</text>
    </g>

    <!-- Fake Domain Pill -->
    <rect x="18" y="200" width="168" height="30" rx="8" fill="#F8F7FD" stroke="#E4E0F6" />
    <circle cx="32" cy="215" r="5" fill="#EF4444" />
    <text x="44" y="219" fill="#12183A" font-family="'Montserrat', sans-serif" font-size="8.5" font-weight="600">Domain Age: 3 days old</text>

    <!-- Bottom Shield Badge -->
    <rect x="35" y="244" width="135" height="24" rx="12" fill="#E4E1FA" />
    <text x="48" y="260" fill="#6E64C8" font-family="'Montserrat', sans-serif" font-size="8.5" font-weight="700">Zero Fee Guarantee</text>
  </g>
</svg>"""

with open(os.path.join(OUT_DIR, "pain_points_worried_student.svg"), "w", encoding="utf-8") as f:
    f.write(pain_svg)

print("2. Generated pain_points_worried_student.svg")


# -----------------------------------------------------------------------------
# 3. Seniors' Reviews: Two friendly seniors with speech bubbles
# -----------------------------------------------------------------------------
reviews_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 380" fill="none" role="img" aria-label="Two seniors discussing verified internship reviews and stipend reliability">
  <defs>
    <filter id="rev-shadow" x="-10%" y="-10%" width="125%" height="130%">
      <feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#12183A" flood-opacity="0.08" />
    </filter>
  </defs>

  <!-- Organic Background Blobs -->
  <path d="M 80,180 C 50,80 160,30 270,40 C 400,50 490,110 500,210 C 510,310 420,360 300,365 C 180,370 100,300 80,180 Z" fill="#E4E1FA" />
  <circle cx="60" cy="110" r="12" fill="#D9D5F7" />
  <circle cx="490" cy="90" r="8" fill="#6E64C8" opacity="0.4" />

  <!-- SENIOR 1 (Left: Navy sweater, holding tablet) -->
  <g transform="translate(60, 90)">
    <!-- Shadow -->
    <ellipse cx="90" cy="245" rx="55" ry="11" fill="#12183A" opacity="0.08" />
    <!-- Legs -->
    <rect x="70" y="195" width="18" height="50" rx="6" fill="#12183A" />
    <rect x="94" y="195" width="18" height="50" rx="6" fill="#182046" />
    <!-- Shoes -->
    <path d="M 62,243 C 72,238 88,240 90,250 L 62,250 Z" fill="#6E64C8" />
    <path d="M 94,243 C 104,238 120,240 122,250 L 94,250 Z" fill="#6E64C8" />
    <!-- Torso -->
    <path d="M 65,115 C 65,95 115,90 120,115 L 115,200 C 100,205 80,205 70,200 Z" fill="#12183A" />
    <path d="M 88,95 L 94,106 L 100,95 Z" fill="#FFFFFF" />
    <!-- Tablet in hands -->
    <rect x="95" y="125" width="55" height="42" rx="6" fill="#FFFFFF" stroke="#6E64C8" stroke-width="2" />
    <circle cx="108" cy="136" r="4" fill="#10B981" />
    <rect x="116" y="134" width="28" height="4" rx="2" fill="#D9D5F7" />
    <rect x="104" y="146" width="40" height="3" rx="1.5" fill="#ECEAFB" />
    <rect x="104" y="153" width="30" height="3" rx="1.5" fill="#ECEAFB" />
    <circle cx="95" cy="148" r="6" fill="#E0A97E" />
    <circle cx="148" cy="148" r="6" fill="#E0A97E" />
    <!-- Head & Neck -->
    <rect x="85" y="80" width="12" height="15" fill="#E0A97E" />
    <ellipse cx="91" cy="65" rx="16" ry="18" fill="#E0A97E" />
    <path d="M 77,65 C 77,48 90,44 105,48 C 109,56 108,66 106,72 C 98,66 90,64 82,66 Z" fill="#6E64C8" />
    <ellipse cx="98" cy="64" rx="1.8" ry="2.2" fill="#12183A" />
    <path d="M 94,73 C 98,77 104,76 106,72" stroke="#12183A" stroke-width="1.8" stroke-linecap="round" fill="none" />
  </g>

  <!-- SENIOR 2 (Right: Purple sweater, smiling & gesturing) -->
  <g transform="translate(290, 80)">
    <!-- Shadow -->
    <ellipse cx="110" cy="255" rx="55" ry="11" fill="#12183A" opacity="0.08" />
    <!-- Legs -->
    <rect x="90" y="205" width="18" height="50" rx="6" fill="#12183A" />
    <rect x="114" y="205" width="18" height="50" rx="6" fill="#182046" />
    <!-- Shoes -->
    <path d="M 82,253 C 92,248 108,250 110,260 L 82,260 Z" fill="#12183A" />
    <path d="M 114,253 C 124,248 140,250 142,260 L 114,260 Z" fill="#12183A" />
    <!-- Torso -->
    <path d="M 85,125 C 80,105 135,100 140,125 L 135,210 C 120,215 100,215 90,210 Z" fill="#6E64C8" />
    <!-- Arm raised giving thumbs up -->
    <path d="M 85,135 C 70,145 60,165 70,180 L 85,175 Z" fill="#5A50B5" />
    <circle cx="68" cy="182" r="7" fill="#F5B895" />
    <!-- Head & Neck -->
    <rect x="105" y="90" width="12" height="15" fill="#F5B895" />
    <ellipse cx="111" cy="75" rx="16" ry="18" fill="#F5B895" />
    <path d="M 97,72 C 97,55 112,50 126,54 C 130,62 128,72 126,78 C 118,72 110,70 102,72 Z" fill="#12183A" />
    <ellipse cx="106" cy="74" rx="1.8" ry="2.2" fill="#12183A" />
    <path d="M 104,83 C 108,87 114,86 116,82" stroke="#12183A" stroke-width="1.8" stroke-linecap="round" fill="none" />
  </g>

  <!-- Speech Bubble 1 (Left Senior) -->
  <g transform="translate(45, 20)" filter="url(#rev-shadow)">
    <rect width="180" height="54" rx="14" fill="#FFFFFF" stroke="#E4E0F6" stroke-width="1.5" />
    <!-- Triangle pointer down -->
    <polygon points="120,54 130,64 136,54" fill="#FFFFFF" />
    <!-- Stars -->
    <text x="14" y="22" fill="#F59E0B" font-family="'Montserrat', sans-serif" font-size="11">★★★★★</text>
    <text x="80" y="22" fill="#10B981" font-family="'Montserrat', sans-serif" font-size="9" font-weight="700">VERIFIED PPO</text>
    <text x="14" y="38" fill="#12183A" font-family="'Montserrat', sans-serif" font-size="9.5" font-weight="600">"Stipend arrived on 1st."</text>
    <text x="14" y="48" fill="#6E64C8" font-family="'Montserrat', sans-serif" font-size="8.5">DevOps Intern • Batch of 25</text>
  </g>

  <!-- Speech Bubble 2 (Right Senior) -->
  <g transform="translate(310, 15)" filter="url(#rev-shadow)">
    <rect width="185" height="54" rx="14" fill="#FFFFFF" stroke="#E4E0F6" stroke-width="1.5" />
    <polygon points="35,54 42,64 52,54" fill="#FFFFFF" />
    <text x="14" y="22" fill="#F59E0B" font-family="'Montserrat', sans-serif" font-size="11">★★★★★</text>
    <text x="80" y="22" fill="#6E64C8" font-family="'Montserrat', sans-serif" font-size="9" font-weight="700">REAL MENTORS</text>
    <text x="14" y="38" fill="#12183A" font-family="'Montserrat', sans-serif" font-size="9.5" font-weight="600">"Weekly 1:1 code reviews."</text>
    <text x="14" y="48" fill="#6E64C8" font-family="'Montserrat', sans-serif" font-size="8.5">Frontend Intern • Full Offer</text>
  </g>
</svg>"""

with open(os.path.join(OUT_DIR, "seniors_reviews_scene.svg"), "w", encoding="utf-8") as f:
    f.write(reviews_svg)

print("3. Generated seniors_reviews_scene.svg")


# -----------------------------------------------------------------------------
# 4. Organisers: Recruiter at laptop receiving Verified Badge
# -----------------------------------------------------------------------------
org_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 380" fill="none" role="img" aria-label="Recruiter at laptop receiving the Nextern Verified Organization badge">
  <defs>
    <filter id="org-shadow" x="-10%" y="-10%" width="125%" height="130%">
      <feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#12183A" flood-opacity="0.08" />
    </filter>
  </defs>

  <!-- Lavender blob -->
  <path d="M 70,190 C 50,90 140,40 250,40 C 370,40 480,90 490,200 C 500,300 420,360 300,360 C 180,360 90,300 70,190 Z" fill="#E4E1FA" />
  <circle cx="490" cy="110" r="10" fill="#D9D5F7" />

  <!-- Desk and Recruiter -->
  <g transform="translate(60, 70)">
    <!-- Shadow -->
    <ellipse cx="200" cy="275" rx="140" ry="14" fill="#12183A" opacity="0.08" />
    <!-- Desk -->
    <rect x="40" y="195" width="310" height="14" rx="7" fill="#FFFFFF" stroke="#D9D5F7" stroke-width="2" />
    <rect x="60" y="209" width="10" height="65" rx="5" fill="#D9D5F7" />
    <rect x="320" y="209" width="10" height="65" rx="5" fill="#D9D5F7" />

    <!-- Recruiter Sitting (wearing purple sweater) -->
    <path d="M 125,185 L 115,265 L 135,265 L 145,185 Z" fill="#12183A" />
    <!-- Torso -->
    <path d="M 110,120 C 100,95 160,90 170,120 L 160,200 C 145,205 125,205 115,200 Z" fill="#6E64C8" />
    <!-- Arm typing -->
    <path d="M 155,130 C 175,150 195,170 215,180 L 195,190 C 175,180 155,160 145,145 Z" fill="#5A50B5" />
    <circle cx="218" cy="182" r="6" fill="#E0A97E" />
    <!-- Head -->
    <rect x="132" y="85" width="12" height="14" fill="#E0A97E" />
    <ellipse cx="138" cy="70" rx="16" ry="18" fill="#E0A97E" />
    <path d="M 124,68 C 124,50 142,48 152,52 C 158,60 156,70 152,76 C 144,70 136,68 128,70 Z" fill="#12183A" />
    <ellipse cx="146" cy="68" rx="1.8" ry="2.2" fill="#12183A" />
    <path d="M 144,77 C 148,81 154,80 156,76" stroke="#12183A" stroke-width="1.8" stroke-linecap="round" fill="none" />

    <!-- Modern Laptop -->
    <polygon points="190,195 270,195 285,160 175,160" fill="#12183A" />
    <rect x="180" y="90" width="100" height="70" rx="6" fill="#12183A" />
    <rect x="185" y="95" width="90" height="60" rx="4" fill="#FFFFFF" />
    <!-- Laptop screen showing Verified badge -->
    <rect x="195" y="105" width="70" height="12" rx="4" fill="#ECFDF5" />
    <text x="202" y="114" fill="#065F46" font-family="'Montserrat', sans-serif" font-size="7" font-weight="700">✓ VERIFIED PARTNER</text>
    <rect x="195" y="125" width="60" height="4" rx="2" fill="#D9D5F7" />
    <rect x="195" y="133" width="45" height="4" rx="2" fill="#ECEAFB" />
  </g>

  <!-- Big Floating Verified Badge Award (Top Right) -->
  <g transform="translate(340, 40)" filter="url(#org-shadow)">
    <rect width="165" height="78" rx="16" fill="#FFFFFF" stroke="#6E64C8" stroke-width="2" />
    <!-- Purple Badge Seal -->
    <circle cx="36" cy="39" r="22" fill="#6E64C8" />
    <circle cx="36" cy="39" r="18" stroke="#FFFFFF" stroke-width="1.5" stroke-dasharray="3 2" fill="none" />
    <path d="M 28,39 L 34,45 L 45,33" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" fill="none" />
    <!-- Text -->
    <text x="68" y="32" fill="#12183A" font-family="'Montserrat', sans-serif" font-size="11.5" font-weight="800">Verified Badge</text>
    <text x="68" y="46" fill="#059669" font-family="'Montserrat', sans-serif" font-size="9" font-weight="700">Official Employer</text>
    <text x="68" y="58" fill="#6E64C8" font-family="'Montserrat', sans-serif" font-size="8">Reach 50,000+ students</text>
  </g>
</svg>"""

with open(os.path.join(OUT_DIR, "organisers_recruiter_scene.svg"), "w", encoding="utf-8") as f:
    f.write(org_svg)

print("4. Generated organisers_recruiter_scene.svg")


# -----------------------------------------------------------------------------
# 5. Tools: Person scanning offer with phone
# -----------------------------------------------------------------------------
tools_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 380" fill="none" role="img" aria-label="Student scanning an offer letter using Nextern phone scanner tool">
  <defs>
    <filter id="tools-shadow" x="-10%" y="-10%" width="125%" height="130%">
      <feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#12183A" flood-opacity="0.08" />
    </filter>
  </defs>

  <path d="M 80,180 C 50,80 150,40 270,40 C 390,40 480,90 490,200 C 500,310 410,360 290,360 C 170,360 100,300 80,180 Z" fill="#E4E1FA" />

  <!-- Person Holding Phone (Center Left) -->
  <g transform="translate(110, 70)">
    <!-- Shadow -->
    <ellipse cx="100" cy="275" rx="50" ry="10" fill="#12183A" opacity="0.08" />
    <!-- Legs -->
    <rect x="80" y="210" width="18" height="65" rx="6" fill="#12183A" />
    <rect x="104" y="210" width="18" height="65" rx="6" fill="#182046" />
    <!-- Torso (Lavender-purple sweater) -->
    <path d="M 75,130 C 70,105 130,100 135,130 L 125,215 C 110,220 90,220 80,215 Z" fill="#8A82D8" />
    <!-- Arms holding phone forward -->
    <path d="M 125,140 C 145,150 165,160 185,165 L 175,175 C 155,170 135,160 120,150 Z" fill="#6E64C8" />
    <circle cx="188" cy="168" r="6" fill="#F5B895" />
    <!-- Head -->
    <rect x="98" y="90" width="12" height="15" fill="#F5B895" />
    <ellipse cx="104" cy="75" rx="16" ry="18" fill="#F5B895" />
    <path d="M 90,72 C 90,55 106,50 118,54 C 122,62 120,72 118,78 C 110,72 102,70 94,72 Z" fill="#12183A" />
    <ellipse cx="110" cy="74" rx="1.8" ry="2.2" fill="#12183A" />
    <!-- Glasses (Smart navy frames) -->
    <circle cx="110" cy="74" r="5" stroke="#12183A" stroke-width="1.2" fill="none" />
  </g>

  <!-- Large Scanning Smartphone in Hand -->
  <g transform="translate(290, 50)" filter="url(#tools-shadow)">
    <rect x="0" y="0" width="180" height="260" rx="24" fill="#12183A" />
    <rect x="6" y="6" width="168" height="248" rx="18" fill="#FFFFFF" />
    <!-- Camera Viewfinder / Scanner -->
    <rect x="16" y="24" width="148" height="130" rx="12" fill="#F8F7FD" stroke="#6E64C8" stroke-width="1.5" />
    <!-- Laser Scanning Beam (Purple) -->
    <line x1="20" y1="85" x2="160" y2="85" stroke="#6E64C8" stroke-width="3" />
    <rect x="20" y="70" width="140" height="30" fill="#6E64C8" opacity="0.12" />

    <!-- Scanned Offer Document Inside Viewfinder -->
    <rect x="35" y="45" width="110" height="85" rx="6" fill="#FFFFFF" stroke="#D9D5F7" />
    <rect x="45" y="55" width="40" height="6" rx="2" fill="#6E64C8" />
    <rect x="45" y="66" width="90" height="4" rx="2" fill="#ECEAFB" />
    <rect x="45" y="74" width="80" height="4" rx="2" fill="#ECEAFB" />

    <!-- Scanner Results Card (Bottom of phone screen) -->
    <rect x="16" y="165" width="148" height="75" rx="12" fill="#ECFDF5" stroke="#A7F3D0" stroke-width="1.2" />
    <circle cx="32" cy="182" r="6" fill="#10B981" />
    <text x="44" y="185" fill="#065F46" font-family="'Montserrat', sans-serif" font-size="9" font-weight="800">SCAN VERIFIED: SAFE</text>
    <text x="24" y="202" fill="#047857" font-family="'Montserrat', sans-serif" font-size="8.5">• Zero fee requested</text>
    <text x="24" y="214" fill="#047857" font-family="'Montserrat', sans-serif" font-size="8.5">• Corporate email verified</text>
    <text x="24" y="226" fill="#047857" font-family="'Montserrat', sans-serif" font-size="8.5">• Domain active 6+ years</text>
  </g>
</svg>"""

with open(os.path.join(OUT_DIR, "tools_phone_scanner_scene.svg"), "w", encoding="utf-8") as f:
    f.write(tools_svg)

print("5. Generated tools_phone_scanner_scene.svg")


# -----------------------------------------------------------------------------
# 6. FAQ: Character thinking with question clouds
# -----------------------------------------------------------------------------
faq_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 380" fill="none" role="img" aria-label="Student thinking with question mark clouds and verification answers">
  <defs>
    <filter id="faq-shadow" x="-10%" y="-10%" width="125%" height="130%">
      <feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#12183A" flood-opacity="0.08" />
    </filter>
  </defs>

  <path d="M 80,180 C 50,80 150,40 270,40 C 390,40 480,90 490,200 C 500,310 410,360 290,360 C 170,360 100,300 80,180 Z" fill="#E4E1FA" />

  <!-- Character Thinking (Center) -->
  <g transform="translate(200, 100)">
    <!-- Shadow -->
    <ellipse cx="65" cy="245" rx="55" ry="11" fill="#12183A" opacity="0.08" />
    <!-- Legs -->
    <rect x="45" y="195" width="18" height="50" rx="6" fill="#12183A" />
    <rect x="69" y="195" width="18" height="50" rx="6" fill="#182046" />
    <!-- Torso (Purple Hoodie #6E64C8) -->
    <path d="M 40,115 C 35,90 95,85 100,115 L 90,200 C 75,205 55,205 45,200 Z" fill="#6E64C8" />
    <!-- Arm with hand on chin in thoughtful pose -->
    <path d="M 45,125 C 30,140 30,165 45,175 L 55,165 Z" fill="#5A50B5" />
    <circle cx="48" cy="85" r="7" fill="#E0A97E" />
    <!-- Head -->
    <rect x="58" y="75" width="12" height="15" fill="#E0A97E" />
    <ellipse cx="64" cy="60" rx="16" ry="18" fill="#E0A97E" />
    <path d="M 50,57 C 50,40 66,35 78,39 C 82,47 80,57 78,63 C 70,57 62,55 54,57 Z" fill="#12183A" />
    <ellipse cx="60" cy="58" rx="1.8" ry="2.2" fill="#12183A" />
    <path d="M 60,67 C 64,65 68,66 72,69" stroke="#12183A" stroke-width="1.8" stroke-linecap="round" fill="none" />
  </g>

  <!-- Question Cloud 1 (Left) -->
  <g transform="translate(30, 40)" filter="url(#faq-shadow)">
    <rect width="165" height="65" rx="18" fill="#FFFFFF" stroke="#E4E0F6" stroke-width="1.5" />
    <circle cx="28" cy="32" r="14" fill="#6E64C8" />
    <text x="24" y="38" fill="#FFFFFF" font-family="'Montserrat', sans-serif" font-size="16" font-weight="800">?</text>
    <text x="50" y="26" fill="#12183A" font-family="'Montserrat', sans-serif" font-size="9.5" font-weight="700">Is Nextern really free?</text>
    <text x="50" y="39" fill="#059669" font-family="'Montserrat', sans-serif" font-size="8.5" font-weight="600">Yes, 100% free forever</text>
    <text x="50" y="50" fill="#6E64C8" font-family="'Montserrat', sans-serif" font-size="8">No hidden student charges</text>
  </g>

  <!-- Question Cloud 2 (Right) -->
  <g transform="translate(340, 50)" filter="url(#faq-shadow)">
    <rect width="170" height="65" rx="18" fill="#FFFFFF" stroke="#E4E0F6" stroke-width="1.5" />
    <circle cx="28" cy="32" r="14" fill="#12183A" />
    <text x="24" y="38" fill="#FFFFFF" font-family="'Montserrat', sans-serif" font-size="16" font-weight="800">?</text>
    <text x="50" y="26" fill="#12183A" font-family="'Montserrat', sans-serif" font-size="9.5" font-weight="700">How do you verify?</text>
    <text x="50" y="39" fill="#6E64C8" font-family="'Montserrat', sans-serif" font-size="8.5" font-weight="600">20+ heuristic scans</text>
    <text x="50" y="50" fill="#3A4166" font-family="'Montserrat', sans-serif" font-size="8">Domain DNS + senior proof</text>
  </g>

  <!-- Question Cloud 3 (Bottom Left) -->
  <g transform="translate(45, 230)" filter="url(#faq-shadow)">
    <rect width="150" height="55" rx="16" fill="#FFFFFF" stroke="#E4E0F6" stroke-width="1.5" />
    <circle cx="25" cy="27" r="12" fill="#10B981" />
    <text x="21" y="32" fill="#FFFFFF" font-family="'Montserrat', sans-serif" font-size="12" font-weight="800">✓</text>
    <text x="44" y="25" fill="#12183A" font-family="'Montserrat', sans-serif" font-size="9.5" font-weight="700">Zero Fee Guarantee</text>
    <text x="44" y="38" fill="#6E64C8" font-family="'Montserrat', sans-serif" font-size="8">Strict rule: No deposits</text>
  </g>
</svg>"""

with open(os.path.join(OUT_DIR, "faq_thinking_student_scene.svg"), "w", encoding="utf-8") as f:
    f.write(faq_svg)

print("6. Generated faq_thinking_student_scene.svg")


# -----------------------------------------------------------------------------
# 7. Final CTA: Student celebrating with N-check seal
# -----------------------------------------------------------------------------
cta_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 380" fill="none" role="img" aria-label="Student celebrating landing a verified offer with the Nextern check seal">
  <defs>
    <filter id="cta-shadow" x="-10%" y="-10%" width="125%" height="130%">
      <feDropShadow dx="0" dy="12" stdDeviation="16" flood-color="#12183A" flood-opacity="0.10" />
    </filter>
  </defs>

  <path d="M 70,180 C 40,80 150,30 270,35 C 390,40 490,95 500,205 C 510,315 410,365 290,365 C 170,365 100,305 70,180 Z" fill="#E4E1FA" />
  <!-- Confetti Elements -->
  <rect x="90" y="60" width="8" height="16" rx="3" fill="#6E64C8" transform="rotate(25 90 60)" />
  <rect x="420" y="55" width="8" height="16" rx="3" fill="#F59E0B" transform="rotate(-30 420 55)" />
  <circle cx="120" cy="110" r="5" fill="#10B981" />
  <circle cx="440" cy="110" r="6" fill="#6E64C8" />
  <rect x="480" y="160" width="10" height="10" rx="3" fill="#9B97EA" />

  <!-- Celebrating Student (Center) -->
  <g transform="translate(190, 80)">
    <!-- Shadow -->
    <ellipse cx="80" cy="265" rx="60" ry="12" fill="#12183A" opacity="0.08" />
    <!-- Legs in lively stance -->
    <path d="M 60,195 L 45,260 L 65,260 L 75,195 Z" fill="#12183A" />
    <path d="M 85,195 L 95,260 L 115,260 L 100,195 Z" fill="#182046" />
    <!-- Shoes -->
    <path d="M 35,258 C 45,252 65,255 67,265 L 35,265 Z" fill="#6E64C8" />
    <path d="M 95,258 C 105,252 125,255 127,265 L 95,265 Z" fill="#6E64C8" />

    <!-- Torso (Navy and Purple sweatshirt) -->
    <path d="M 55,115 C 50,90 110,85 115,115 L 105,200 C 90,205 70,205 60,200 Z" fill="#12183A" />
    <!-- Arms raised in victory -->
    <!-- Left Arm raised holding offer letter -->
    <path d="M 58,125 C 40,95 25,65 15,45 L 30,38 C 40,55 55,85 68,115 Z" fill="#182046" />
    <circle cx="18" cy="40" r="7" fill="#E0A97E" />
    <!-- Offer Letter in Hand -->
    <rect x="-8" y="5" width="38" height="48" rx="4" fill="#FFFFFF" stroke="#6E64C8" stroke-width="1.5" transform="rotate(-15 -8 5)" />
    <rect x="-2" y="16" width="24" height="4" rx="2" fill="#10B981" transform="rotate(-15 -8 5)" />

    <!-- Right Arm raised celebrating -->
    <path d="M 110,125 C 130,95 145,65 155,45 L 140,38 C 130,55 115,85 100,115 Z" fill="#182046" />
    <circle cx="152" cy="40" r="7" fill="#E0A97E" />

    <!-- Head & Joyful Smile -->
    <rect x="75" y="80" width="12" height="15" fill="#E0A97E" />
    <ellipse cx="81" cy="65" rx="16" ry="18" fill="#E0A97E" />
    <path d="M 67,62 C 67,45 83,40 95,44 C 99,52 97,62 95,68 C 87,62 79,60 71,62 Z" fill="#6E64C8" />
    <!-- Closed happy eyes (arcs) -->
    <path d="M 74,65 Q 77,61 80,65" stroke="#12183A" stroke-width="1.8" stroke-linecap="round" fill="none" />
    <path d="M 84,65 Q 87,61 90,65" stroke="#12183A" stroke-width="1.8" stroke-linecap="round" fill="none" />
    <!-- Big joyful open smile -->
    <path d="M 75,72 Q 82,82 89,72 Z" fill="#12183A" />
  </g>

  <!-- Big Official N-Check Seal (Right) -->
  <g transform="translate(350, 190)" filter="url(#cta-shadow)">
    <circle cx="45" cy="45" r="42" fill="#6E64C8" />
    <circle cx="45" cy="45" r="36" stroke="#FFFFFF" stroke-width="2" stroke-dasharray="4 3" fill="none" />
    <path d="M 32,45 L 42,55 L 58,35" stroke="#FFFFFF" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none" />
    <text x="21" y="98" fill="#12183A" font-family="'Montserrat', sans-serif" font-size="9" font-weight="700">NEXTERN VERIFIED</text>
  </g>
</svg>"""

with open(os.path.join(OUT_DIR, "final_cta_celebrating_student.svg"), "w", encoding="utf-8") as f:
    f.write(cta_svg)

print("7. Generated final_cta_celebrating_student.svg")


# -----------------------------------------------------------------------------
# 8. 404 Page: Student explorer with map
# -----------------------------------------------------------------------------
not_found_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 380" fill="none" role="img" aria-label="Student explorer with map searching for lost path on 404 page">
  <defs>
    <filter id="nf-shadow" x="-10%" y="-10%" width="125%" height="130%">
      <feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#12183A" flood-opacity="0.08" />
    </filter>
  </defs>

  <path d="M 80,180 C 50,80 150,40 270,40 C 390,40 480,90 490,200 C 500,310 410,360 290,360 C 170,360 100,300 80,180 Z" fill="#E4E1FA" />

  <!-- 404 Numbers Bold Background -->
  <text x="140" y="110" fill="#D9D5F7" font-family="'Montserrat', sans-serif" font-size="96" font-weight="900" opacity="0.6">404</text>

  <!-- Explorer Student (Center) -->
  <g transform="translate(180, 90)">
    <ellipse cx="80" cy="255" rx="55" ry="11" fill="#12183A" opacity="0.08" />
    <rect x="60" y="200" width="18" height="55" rx="6" fill="#12183A" />
    <rect x="84" y="200" width="18" height="55" rx="6" fill="#182046" />
    <!-- Torso (Purple sweater) -->
    <path d="M 55,125 C 50,100 110,95 115,125 L 105,205 C 90,210 70,210 60,205 Z" fill="#6E64C8" />
    <!-- Holding unfolded map -->
    <polygon points="20,140 70,130 90,165 40,175" fill="#FFFFFF" stroke="#6E64C8" stroke-width="1.5" />
    <line x1="45" y1="135" x2="65" y2="170" stroke="#D9D5F7" stroke-width="1.5" />
    <circle cx="55" cy="150" r="4" fill="#EF4444" />
    <!-- Head with explorer hat -->
    <rect x="75" y="85" width="12" height="15" fill="#E0A97E" />
    <ellipse cx="81" cy="70" rx="16" ry="18" fill="#E0A97E" />
    <!-- Hat -->
    <ellipse cx="81" cy="58" rx="26" ry="6" fill="#12183A" />
    <rect x="68" y="44" width="26" height="14" rx="4" fill="#12183A" />
    <ellipse cx="86" cy="70" rx="1.8" ry="2.2" fill="#12183A" />
    <path d="M 84,79 C 87,77 91,78 93,81" stroke="#12183A" stroke-width="1.8" stroke-linecap="round" fill="none" />
  </g>

  <!-- Direction Signpost (Right) -->
  <g transform="translate(350, 150)" filter="url(#nf-shadow)">
    <!-- Wooden post in Navy -->
    <rect x="40" y="0" width="10" height="150" rx="4" fill="#12183A" />
    <!-- Sign 1: /internships -->
    <rect x="0" y="20" width="115" height="28" rx="6" fill="#FFFFFF" stroke="#6E64C8" stroke-width="1.5" />
    <text x="14" y="38" fill="#12183A" font-family="'Montserrat', sans-serif" font-size="10" font-weight="700">Internships &rarr;</text>
    <!-- Sign 2: /jobs -->
    <rect x="15" y="60" width="100" height="28" rx="6" fill="#FFFFFF" stroke="#6E64C8" stroke-width="1.5" />
    <text x="25" y="78" fill="#6E64C8" font-family="'Montserrat', sans-serif" font-size="10" font-weight="700">&larr; Fresh Jobs</text>
  </g>
</svg>"""

with open(os.path.join(OUT_DIR, "not_found_404_explorer.svg"), "w", encoding="utf-8") as f:
    f.write(not_found_svg)

print("8. Generated not_found_404_explorer.svg")


# -----------------------------------------------------------------------------
# 9. Empty State: Saved Listings
# -----------------------------------------------------------------------------
empty_saved_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 260" fill="none" role="img" aria-label="Student holding empty bookmark folder">
  <defs>
    <filter id="es-shadow" x="-10%" y="-10%" width="125%" height="130%">
      <feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#12183A" flood-opacity="0.08" />
    </filter>
  </defs>

  <path d="M 60,130 C 40,60 110,30 190,30 C 270,30 330,70 330,150 C 330,220 270,250 190,250 C 110,250 80,200 60,130 Z" fill="#E4E1FA" />
  <circle cx="310" cy="60" r="8" fill="#D9D5F7" />

  <!-- Character holding empty folder -->
  <g transform="translate(100, 45)">
    <ellipse cx="80" cy="180" rx="45" ry="9" fill="#12183A" opacity="0.08" />
    <rect x="65" y="140" width="14" height="40" rx="5" fill="#12183A" />
    <rect x="85" y="140" width="14" height="40" rx="5" fill="#182046" />
    <!-- Torso -->
    <path d="M 60,85 C 55,65 105,60 110,85 L 100,145 C 90,150 75,150 70,145 Z" fill="#6E64C8" />
    <!-- Folder in hands -->
    <rect x="50" y="95" width="60" height="42" rx="6" fill="#FFFFFF" stroke="#12183A" stroke-width="1.5" />
    <path d="M 75,102 L 85,102 L 85,122 L 80,117 L 75,122 Z" fill="#6E64C8" />
    <!-- Head -->
    <rect x="75" y="55" width="10" height="12" fill="#F5B895" />
    <ellipse cx="80" cy="42" rx="14" ry="15" fill="#F5B895" />
    <path d="M 68,40 C 68,26 80,22 92,25 C 96,32 94,40 92,45 C 86,40 78,38 72,40 Z" fill="#12183A" />
    <ellipse cx="85" cy="42" rx="1.5" ry="1.8" fill="#12183A" />
    <path d="M 82,49 Q 86,53 90,49" stroke="#12183A" stroke-width="1.5" stroke-linecap="round" fill="none" />
  </g>
</svg>"""

with open(os.path.join(OUT_DIR, "empty_state_saved.svg"), "w", encoding="utf-8") as f:
    f.write(empty_saved_svg)

print("9. Generated empty_state_saved.svg")


# -----------------------------------------------------------------------------
# 10. Empty State: Application Tracker
# -----------------------------------------------------------------------------
empty_tracker_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 260" fill="none" role="img" aria-label="Student with clipboard ready to track applications">
  <path d="M 60,130 C 40,60 110,30 190,30 C 270,30 330,70 330,150 C 330,220 270,250 190,250 C 110,250 80,200 60,130 Z" fill="#E4E1FA" />

  <!-- Character with Clipboard -->
  <g transform="translate(100, 45)">
    <ellipse cx="80" cy="180" rx="45" ry="9" fill="#12183A" opacity="0.08" />
    <rect x="65" y="140" width="14" height="40" rx="5" fill="#12183A" />
    <rect x="85" y="140" width="14" height="40" rx="5" fill="#182046" />
    <!-- Torso -->
    <path d="M 60,85 C 55,65 105,60 110,85 L 100,145 C 90,150 75,150 70,145 Z" fill="#12183A" />
    <!-- Clipboard in Hand -->
    <rect x="45" y="90" width="45" height="55" rx="5" fill="#6E64C8" />
    <rect x="50" y="95" width="35" height="45" rx="3" fill="#FFFFFF" />
    <!-- Checkmarks -->
    <circle cx="58" cy="106" r="3" fill="#10B981" />
    <rect x="65" y="104" width="15" height="3" rx="1.5" fill="#D9D5F7" />
    <circle cx="58" cy="118" r="3" fill="#6E64C8" />
    <rect x="65" y="116" width="15" height="3" rx="1.5" fill="#D9D5F7" />
    <!-- Head -->
    <rect x="75" y="55" width="10" height="12" fill="#E0A97E" />
    <ellipse cx="80" cy="42" rx="14" ry="15" fill="#E0A97E" />
    <path d="M 68,40 C 68,26 80,22 92,25 C 96,32 94,40 92,45 C 86,40 78,38 72,40 Z" fill="#6E64C8" />
    <ellipse cx="85" cy="42" rx="1.5" ry="1.8" fill="#12183A" />
    <path d="M 82,49 Q 86,53 90,49" stroke="#12183A" stroke-width="1.5" stroke-linecap="round" fill="none" />
  </g>
</svg>"""

with open(os.path.join(OUT_DIR, "empty_state_tracker.svg"), "w", encoding="utf-8") as f:
    f.write(empty_tracker_svg)

print("10. Generated empty_state_tracker.svg")


# -----------------------------------------------------------------------------
# 11. Empty State: Interview Prep
# -----------------------------------------------------------------------------
empty_prep_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 260" fill="none" role="img" aria-label="Student practicing technical questions with flashcards">
  <path d="M 60,130 C 40,60 110,30 190,30 C 270,30 330,70 330,150 C 330,220 270,250 190,250 C 110,250 80,200 60,130 Z" fill="#E4E1FA" />

  <!-- Character with flashcards -->
  <g transform="translate(100, 45)">
    <ellipse cx="80" cy="180" rx="45" ry="9" fill="#12183A" opacity="0.08" />
    <rect x="65" y="140" width="14" height="40" rx="5" fill="#12183A" />
    <rect x="85" y="140" width="14" height="40" rx="5" fill="#182046" />
    <path d="M 60,85 C 55,65 105,60 110,85 L 100,145 C 90,150 75,150 70,145 Z" fill="#8A82D8" />
    <!-- Flashcards floating -->
    <rect x="40" y="85" width="34" height="24" rx="4" fill="#FFFFFF" stroke="#6E64C8" stroke-width="1.5" transform="rotate(-10 40 85)" />
    <text x="46" y="100" fill="#6E64C8" font-family="'Montserrat', sans-serif" font-size="8" font-weight="800">Q #1</text>
    <rect x="85" y="80" width="34" height="24" rx="4" fill="#FFFFFF" stroke="#10B981" stroke-width="1.5" transform="rotate(12 85 80)" />
    <text x="91" y="95" fill="#10B981" font-family="'Montserrat', sans-serif" font-size="8" font-weight="800">SAFE</text>
    <!-- Head with lightbulb -->
    <circle cx="115" cy="25" r="9" fill="#F59E0B" />
    <path d="M 112,34 L 118,34" stroke="#12183A" stroke-width="2" stroke-linecap="round" />
    <rect x="75" y="55" width="10" height="12" fill="#F5B895" />
    <ellipse cx="80" cy="42" rx="14" ry="15" fill="#F5B895" />
    <path d="M 68,40 C 68,26 80,22 92,25 C 96,32 94,40 92,45 C 86,40 78,38 72,40 Z" fill="#12183A" />
    <ellipse cx="85" cy="42" rx="1.5" ry="1.8" fill="#12183A" />
    <path d="M 82,49 Q 86,53 90,49" stroke="#12183A" stroke-width="1.5" stroke-linecap="round" fill="none" />
  </g>
</svg>"""

with open(os.path.join(OUT_DIR, "empty_state_prep.svg"), "w", encoding="utf-8") as f:
    f.write(empty_prep_svg)

print("11. Generated empty_state_prep.svg")

print("All 11 illustrations generated successfully!")
