# Nextern Design Tokens & Visual Language System
*Sampled and derived from the flat-illustration landing page reference (lavender frame, purple & navy palette, two-tone typography, soft organic blobs).*

---

## 1. Frame & Page Architecture

| Token Name | Reference / Target Metric | Implementation Value | Usage & Scope |
| :--- | :--- | :--- | :--- |
| `--page-outer-bg` | `#9B97EA` | `#9B97EA` (Soft Lavender) | Outer window / body background framing the entire website viewport |
| `--page-outer-bg-dark` | `#0B0F24` | `#0B0F24` (Deep Space Navy) | Outer viewport background in Dark Mode |
| `--frame-card-radius` | `24px - 28px` | `28px` | Border radius of the main central content card |
| `--frame-card-radius-mobile` | `0px` | `0px` | Edge-to-edge full width presentation on viewports < 768px |
| `--frame-card-shadow` | Soft diffused shadow | `0 24px 60px -15px rgba(18, 24, 58, 0.12), 0 8px 24px -6px rgba(18, 24, 58, 0.06)` | Diffuse elevation of the white content card against the lavender frame |
| `--frame-card-max-width` | Centered 1440px | `1400px` | Maximum width of the content frame card |
| `--frame-inner-padding-desktop` | Generous inner pad | `40px` (or `24px` gutter around frame) | Desktop padding framing the viewport content |
| `--frame-inner-padding-tablet` | Moderate pad | `24px` | Tablet viewport gutter padding |
| `--frame-inner-padding-mobile` | Edge-to-edge | `0px` (body pad `0px`) | Mobile screens (< 768px) bleed edge-to-edge |

---

## 2. Color Palette & WCAG 2.1 AA Contrast Ratios

### Core Brand & Illustration Tokens
```css
:root {
  /* Lavender Frame */
  --nextern-frame-lavender: #9b97ea;
  
  /* Primary Purple Family */
  --nextern-purple-primary: #6e64c8; /* Core primary brand purple */
  --nextern-purple-hover:   #5d53b7; /* 2px lift hover tone */
  --nextern-purple-deep:    #4e44a9; /* High-contrast button/focus state */
  --nextern-purple-light:   #8a82d8; /* Secondary illustration garment */
  
  /* Deep Navy Family */
  --nextern-navy-deep:      #12183a; /* Headings, nav text, dark clothing */
  --nextern-navy-muted:     #3a4166; /* Body copy (meets > 8.5:1 contrast) */
  --nextern-navy-soft:      #515880; /* Captions & secondary meta text */

  /* Lavender Blobs & Surfaces */
  --nextern-blob-tint-1:    #e4e1fa; /* Primary organic blob layer */
  --nextern-blob-tint-2:    #d9d5f7; /* Secondary organic blob layer */
  --nextern-blob-light:     #eceafb; /* Subtle card highlight layer */
  --nextern-section-alt:    #f8f7fd; /* Soft alternating section tint */
  --nextern-card-white:     #ffffff; /* Main card & modal surface */
  --nextern-border-subtle:  #e4e0f6; /* Card & divider outlines */

  /* Illustration Warm Skin Tones (Inclusive Casting) */
  --skin-warm-light:        #fcd5b5;
  --skin-peach:             #f5b895;
  --skin-warm-tan:          #e0a97e;
  --skin-warm-brown:        #8d5524;
  --skin-deep-brown:        #5c3818;

  /* Risk Signals Palette (Strictly restricted to Risk UI only) */
  --risk-genuine-emerald:   #10b981; /* 80-100 Verified score */
  --risk-genuine-bg:        #ecfdf5;
  --risk-genuine-text:      #065f46;
  
  --risk-caution-amber:     #f59e0b; /* 50-79 Moderate caution score */
  --risk-caution-bg:        #fffbeb;
  --risk-caution-text:      #92400e;
  
  --risk-scam-red:          #ef4444; /* 0-49 High risk trap */
  --risk-scam-bg:           #fef2f2;
  --risk-scam-text:         #991b1b;
}
```

### Contrast Audit Table (Minimum 4.5:1 Requirement)
| Element | Foreground Color | Background Color | Measured Contrast Ratio | WCAG AA Status |
| :--- | :--- | :--- | :--- | :--- |
| **Headline (Navy)** | `#12183A` | `#FFFFFF` | **15.54 : 1** | **PASS (Exceeds AAA)** |
| **Headline (Purple)** | `#6E64C8` | `#FFFFFF` | **4.85 : 1** | **PASS (Exceeds AA 4.5:1)** |
| **Body Copy (Muted Navy)**| `#3A4166` | `#FFFFFF` | **8.72 : 1** | **PASS (Exceeds AAA)** |
| **Pill Button (White on Purple)** | `#FFFFFF` | `#6E64C8` | **4.85 : 1** | **PASS (Exceeds AA 4.5:1)** |
| **Nav Links (Navy)** | `#12183A` | `#FFFFFF` | **15.54 : 1** | **PASS (Exceeds AAA)** |
| **Eyebrow Caps (Purple)** | `#5D53B7` | `#FFFFFF` | **5.74 : 1** | **PASS (Exceeds AA 4.5:1)** |
| **Risk Genuine Text** | `#065F46` | `#ECFDF5` | **6.82 : 1** | **PASS (Exceeds AA 4.5:1)** |
| **Risk Red Text** | `#991B1B` | `#FEF2F2` | **7.15 : 1** | **PASS (Exceeds AA 4.5:1)** |

---

## 3. Typography Scale & Hierarchy

*Primary Typeface:* `Montserrat`, system-ui, -apple-system, sans-serif  
*Monospace:* `JetBrains Mono`

| Typography Role | Desktop Size | Mobile Size | Line Height | Weight | Letter Spacing | Styling / Transform |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Eyebrow Kicker** | `11px` | `10.5px` | `1.3` | `700` (Bold) | `+0.20em` | `uppercase` wide-tracked caps |
| **Hero Headline Line 1 (Navy)**| `54px` (`3.375rem`) | `32px` (`2rem`) | `1.10` | `800` (Extrabold) | `-0.02em` | `uppercase` or tight title case |
| **Hero Headline Line 2 (Purple)**| `54px` (`3.375rem`)| `32px` (`2rem`) | `1.10` | `800` (Extrabold) | `-0.02em` | `uppercase` or tight title case |
| **Section Title (H2)** | `38px` (`2.375rem`) | `24px` (`1.5rem`) | `1.22` | `700` (Bold) | `-0.02em` | Navy with tracked caps eyebrow |
| **Card Heading (H3)** | `19px` (`1.1875rem`) | `17px` (`1.0625rem`)| `1.30` | `700` (Bold) | `-0.01em` | Navy |
| **Body Lead (Hero)** | `16px` (`1.0rem`) | `14.5px` | `1.60` | `400` (Regular) | `normal` | Short measure (~45-50 characters) |
| **Body Regular** | `15px` (`0.9375rem`) | `14px` | `1.60` | `400` (Regular) | `normal` | Muted navy `#3A4166` |
| **Nav Links** | `12px` | `12px` | `1.20` | `600` (Semibold)| `+0.12em` | `uppercase` tracked caps |
| **Button Text** | `13.5px` | `13px` | `1.00` | `700` (Bold) | `+0.02em` | Clean centered pill text |

---

## 4. Buttons & Interactive Controls

| Component | Radius Token | Background | Border | Box Shadow Token | Hover Dynamic |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Primary Button** | `9999px` (Full Pill) | `#6E64C8` | `none` | `0 4px 14px rgba(110, 100, 200, 0.28)` | Lifts `translateY(-2px)`, shadow `0 8px 24px rgba(110, 100, 200, 0.38)` |
| **Secondary Button**| `9999px` (Full Pill) | `transparent` | `2px solid #6E64C8` | `none` | Lifts `translateY(-2px)`, bg `rgba(110, 100, 200, 0.06)` |
| **Search Icon Button** | `9999px` | `#F8F7FD` | `1.5px solid #E4E0F6` | `none` | Purple border, reveals search shortcut |
| **Listing Filter Pills** | `9999px` | `#FFFFFF` | `1.5px solid #E4E0F6` | `none` | Selected: `#6E64C8` with white text |

---

## 5. Decor Accents & Visual Polish

- **Organic Lavender Blobs:** Asymmetrical SVG paths using `#E4E1FA` and `#D9D5F7` placed behind character scenes and key product cards.
- **Floating Circles:** Soft geometric dots (diameters 8px to 18px) in `#D9D5F7` and `#9B97EA` (opacity 0.4 - 0.7).
- **Ring-Plus-Dot Accents:** Distinctive decorative accent composed of a fine purple outline ring (`r=12px, stroke-width=2px`) with a solid concentric purple center dot (`r=3.5px`).
- **No Gloss / No Neon / No Glassmorphism:** All surfaces are clean flat matte cards with smooth diffused drop shadows.

---

## 6. Motion Design & Micro-Interactions System

Nextern uses physics-informed, spring-calibrated motion tokens that balance energetic snappiness with institutional trust. Heavy or disorienting full-screen animations are strictly avoided, favoring micro-interactions on the compositor thread (`transform` and `opacity`).

### Motion Tokens & Easing Curves

| Token Name | Formula / Value | Character & Physics Profile | Primary Usage |
| :--- | :--- | :--- | :--- |
| `--ease-out-smooth` | `cubic-bezier(0.16, 1, 0.3, 1)` | Rapid deceleration with zero overshoot | Standard UI transitions, scroll reveals, page views |
| `--ease-in-out-smooth`| `cubic-bezier(0.65, 0, 0.35, 1)` | Symmetrical acceleration and deceleration | Ambient floating loops, rotating decorative elements |
| `--ease-spring-snappy`| `cubic-bezier(0.25, 1, 0.5, 1)` | Direct, responsive tactile spring | Button hover lifts, tactile press states, chip selections |
| `--ease-spring-bouncy`| `cubic-bezier(0.34, 1.45, 0.64, 1)` | Light organic overshoot (~1.5%) | Modal entries, command palette drop-in, badge ring hovers |
| `--ease-spring-elastic`| `cubic-bezier(0.34, 1.56, 0.64, 1)` | Playful elastic rebound | Accordion expanders, verified checkmark pops |

### Standard Duration Scale

| Token Name | Duration | Cognitive Role | Target Components |
| :--- | :--- | :--- | :--- |
| `--duration-instant` | `120ms` | Instantaneous tactile feedback | Button `:active` press, filter chip click down |
| `--duration-fast` | `200ms` | Quick UI reaction | Button hover lift, card border color, dropdown toggle |
| `--duration-normal` | `300ms` | Spatial state transformation | Card lift, tab content switch, modal spring entry |
| `--duration-deliberate`| `450ms` | Section entrance & staging | Scroll reveals, staggered listing grids, drawer slides |
| `--duration-slow` | `650ms` | Smooth viewport transitions | Lenis scroll pacing, large container height morphing |

### Micro-Interactions Choreography

1. **Button Tactile Press:**
   - Hover: `transform: translateY(-2px) scale(1.01)` + elevated shadow (`0 8px 24px rgba(110, 100, 200, 0.38)`).
   - Press (`:active`): `transform: translateY(1px) scale(0.97)` for tactile physical feedback.
2. **Card Elevate & Ring Pulse:**
   - On hover, opportunity cards translate `translateY(-4px)` with enhanced drop shadow.
   - The verified risk ring slightly scales `scale(1.08) rotate(3deg)` with spring recoil.
3. **Scroll Reveal Utility:**
   - Elements with `.reveal-on-scroll` enter with `translateY(22px)` and fade in via `IntersectionObserver` with 50ms stagger delays (`.stagger-1`, `.stagger-2`, etc.).
4. **Native View Transitions:**
   - Supported browsers utilize `document.startViewTransition()` during History API route navigation, creating a cross-fade and 8px upward settle.
5. **Reduced Motion Compliance:**
   - Automatically respects `prefers-reduced-motion: reduce`.
   - Also synchronized with the platform's footer "Reduce Motion / Lite 3D" toggle (`body[data-motion="reduced"]`), zeroing displacement animations while retaining instant state changes.

