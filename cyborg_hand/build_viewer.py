"""Packs the GLB and the bundled viewer into one HTML page that opens offline.

Usage: build_viewer.py model.glb viewer.bundle.js output.html
The bundle comes from viewer_src/viewer.js (three 0.170.0, esbuild --bundle --minify).
"""

import base64
import sys
from pathlib import Path

PAGE = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cyborg Hand</title>
<style>
  html, body {{ margin: 0; height: 100%; overflow: hidden; background: #e9edf2; font: 14px system-ui, sans-serif; }}
  canvas {{ display: block; touch-action: none; }}
  nav {{ position: fixed; left: 16px; bottom: 16px; display: flex; gap: 8px; flex-wrap: wrap; }}
  header {{ position: fixed; left: 16px; top: 16px; right: 16px; color: #1b2740; pointer-events: none; }}
  h1 {{ margin: 0 0 4px; font-size: 18px; }}
  p {{ margin: 0; color: #4a5568; }}
  button {{ font: inherit; padding: 8px 12px; border: 1px solid #b9c2cf; border-radius: 6px; background: #fff; color: #1b2740; cursor: pointer; }}
  button:hover {{ background: #f1f4f8; }}
</style>
</head>
<body>
<header>
  <h1>Cyborg Hand</h1>
  <p>Modèle 3D non officiel du Mega Cyborg Hand de Thames &amp; Kosmos, cotes estimées.</p>
</header>
<nav>
  <button data-view="ensemble">Ensemble</button>
  <button data-view="dessus">Dessus</button>
  <button data-view="pouce">Côté pouce</button>
  <button data-view="dessous">Dessous</button>
</nav>
<script>window.GLB_BASE64 = "{glb}";</script>
<script>{bundle}</script>
</body>
</html>
"""


def main(glb_path, bundle_path, output_path):
    glb = base64.b64encode(Path(glb_path).read_bytes()).decode()
    bundle = Path(bundle_path).read_text().replace("</script", "<\\/script")
    Path(output_path).write_text(PAGE.format(glb=glb, bundle=bundle))


if __name__ == "__main__":
    main(*sys.argv[1:4])
