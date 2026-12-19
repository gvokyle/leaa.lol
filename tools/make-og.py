#!/usr/bin/env python3
"""regenerates og.png (the 1200x630 link-preview image) from index.html.

builds a preview-card copy of the page (bigger text, no buttons/icon/stats/footer, a fixed
vision + ward so the fog of war shows), then screenshots it with headless chrome.

usage (from the site folder):  python3 tools/make-og.py
"""
import pathlib, subprocess, tempfile

SITE = pathlib.Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

STYLE = """  <style>
    /* link-preview card: 1200x630 */
    :root { --title: 92px; --text: 22px; }
    main { gap: 30px; }
    .get, .gh, .stats, footer { display: none !important; }
  </style>
</head>"""

SCRIPT = """  <script>
    // freeze a nice composition: vision on mid lane (upper right) and a ward near bot lane
    document.fonts.ready.then(() => {
      target.x = w * 0.74; target.y = h * 0.3;
      cur.x = target.x; cur.y = target.y; cur.on = 1;
      wards.push({ x: w * 0.24, y: h * 0.8, life: 99, ring: 1 });
      sparks = [];
    });
  </script>
</body>"""

html = (SITE / "index.html").read_text()
html = html.replace("</head>", STYLE, 1).replace("</body>", SCRIPT, 1)

with tempfile.TemporaryDirectory() as tmp:
    card = pathlib.Path(tmp) / "og.html"
    card.write_text(html)
    subprocess.run([
        CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=1", "--window-size=1200,630",
        "--virtual-time-budget=5000", f"--user-data-dir={tmp}/profile",
        f"--screenshot={SITE / 'og.png'}", card.as_uri(),
    ], check=True, capture_output=True)

# the card is pure black/white/grey: saving it as greyscale halves the file with no visible change
try:
    from PIL import Image
    Image.open(SITE / "og.png").convert("L").save(SITE / "og.png", optimize=True)
except ImportError:
    pass

print("wrote", SITE / "og.png")
