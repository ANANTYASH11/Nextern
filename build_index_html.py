import os

def build():
    with open('templates/styles.css', 'r', encoding='utf-8') as f:
        styles = f.read()

    with open('templates/views.html', 'r', encoding='utf-8') as f:
        views = f.read()

    with open('templates/app.js', 'r', encoding='utf-8') as f:
        app_js = f.read()

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Nextern | Make your next move count</title>
  <meta name="description" content="Nextern checks internships, jobs and hackathons for scams and shows you what seniors actually experienced, so you can apply with confidence.">
  <meta property="og:title" content="Nextern | Make your next move count">
  <meta property="og:description" content="Verified internships, jobs and hackathons.">
  <meta property="og:image" content="/static/og-image.svg">
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32' fill='none'><path d='M7 25V7' stroke='%231d4ed8' stroke-width='3.6' stroke-linecap='round'/><path d='M25 7V19' stroke='%231d4ed8' stroke-width='3.6' stroke-linecap='round'/><path d='M7 7L20.5 24.5L29 12.5' stroke='%231d4ed8' stroke-width='3.6' stroke-linecap='round' stroke-linejoin='round'/></svg>">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700;800&family=Noto+Sans+Devanagari:wght@400;600;700&family=Source+Sans+3:wght@400;500;600;700&family=Montserrat:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">

  <!-- Three.js r128 from cdnjs + Loaders -->
  <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/DRACOLoader.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/RGBELoader.js"></script>
  <!-- GSAP & ScrollTrigger -->
  <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js"></script>
  <!-- Lenis Smooth Scroll -->
  <script src="https://cdn.jsdelivr.net/npm/lenis@1.1.18/dist/lenis.min.js"></script>

  <style>
{styles}
  </style>
</head>
<body>
{views}

  <script>
{app_js}
  </script>
</body>
</html>
"""

    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"Generated index.html successfully ({len(html)} bytes).")

if __name__ == '__main__':
    build()
