# Blueprints

Posters A3 façon plan d'ingénieur, générés à partir de modèles 3D. Cliquer sur une image ouvre le PDF en pleine résolution.

| | |
|---|---|
| [![SO-101](poster/so101_blueprint_A3_preview.jpg)](poster/so101_blueprint_A3.pdf) | [![Cyborg Hand](cyborg_hand/cyborg_hand_blueprint_A3_preview.jpg)](cyborg_hand/cyborg_hand_blueprint_A3.pdf) |
| **SO-101** · paire de bras leader / follower | **Mega Cyborg Hand** · main hydraulique Thames & Kosmos |
| [![MacBook Air M4](macbook/macbook_air_m4_blueprint_A3_preview.jpg)](macbook/macbook_air_m4_blueprint_A3.pdf) | [![Jetson Orin Nano](jetson/jetson_orin_nano_blueprint_A3_preview.jpg)](jetson/jetson_orin_nano_blueprint_A3.pdf) |
| **MacBook Air 13″ M4** (2025) | **Jetson Orin Nano** · kit de développement 8 Go |

## Organisation

Un dossier par objet. Dans chacun :

- `*_model.py` construit le modèle 3D, rend les vues en traits cachés et les écrit dans `views.json` ;
- `*_config.json` choisit les vues (direction, pose) ;
- `compose_*.py` met en page le poster A3 en SVG à partir de `views.json` ;
- le poster final en SVG, PDF et aperçu JPEG.

| Dossier | Modèle | Source des cotes |
|---|---|---|
| `scripts/`, `poster/` | URDF + STL officiels ([SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100), sous-module `vendor/`) | CAO officielle |
| `cyborg_hand/` | paramétrique (build123d) | manuel et photos |
| `macbook/` | paramétrique (build123d) | fiche technique Apple et photos |
| `jetson/` | paramétrique (build123d) | cotes NVIDIA et photos |

Code commun dans `scripts/` :

- `so101_lines.py` : moteur de rendu. Extrait arêtes vives et silhouettes, teste leur visibilité avec un depth buffer GPU (moderngl) et exporte des polylignes 2D en mm.
- `compose_poster.py` : fond, cadre, textes, cotes et bulles communs à tous les posters.

`jetson/compose_jetson.py` réutilise aussi les fonctions de cotation de `macbook/compose_macbook.py`.

## Installation

```sh
git clone --recurse-submodules git@github.com:alexandreeberhardt/SO-101-blueprint.git
cd SO-101-blueprint
python -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Le PDF et l'aperçu demandent `rsvg-convert` (librsvg), `pdftoppm` (poppler) et ImageMagick.

## Génération

Exemple avec le Jetson, depuis son dossier ; les autres dossiers suivent le même schéma.

```sh
cd jetson
../.venv/bin/python jetson_model.py jetson_config.json views.json
../.venv/bin/python compose_jetson.py views.json jetson_orin_nano_blueprint_A3.svg
rsvg-convert -f pdf -o jetson_orin_nano_blueprint_A3.pdf jetson_orin_nano_blueprint_A3.svg
pdftoppm -r 150 -png jetson_orin_nano_blueprint_A3.pdf page
magick page-1.png -resize 2000x -quality 88 jetson_orin_nano_blueprint_A3_preview.jpg
```

Pour le SO-101, depuis la racine :

```sh
.venv/bin/python scripts/so101_lines.py scripts/poster_config.json poster/views.json
.venv/bin/python scripts/compose_poster.py poster/views.json poster/so101_blueprint_A3.svg
```

Aperçu rapide des vues seules : `.venv/bin/python scripts/preview.py poster/views.json preview.png`.

### Viewer 3D de la main

`cyborg_hand/cyborg_hand_3d.html` est une page autonome qui s'ouvre hors ligne :

```sh
cd cyborg_hand
../.venv/bin/python export_glb.py cyborg_hand.glb
(cd viewer_src && npm init -y && npm i --ignore-scripts three@0.170.0 esbuild@0.24.0)
viewer_src/node_modules/.bin/esbuild viewer_src/viewer.js --bundle --minify --format=iife --outfile=viewer.bundle.js
../.venv/bin/python build_viewer.py cyborg_hand.glb viewer.bundle.js cyborg_hand_3d.html
```

## Polices

DIN Condensed, Avenir Next Condensed et PT Mono, fournies avec macOS.

## Licence

Les modèles CAO du SO-101 appartiennent à TheRobotStudio et sont distribués sous licence
Apache 2.0 (voir `vendor/SO-ARM100/LICENSE`). Les autres objets sont des modèles paramétriques
redessinés ; les marques citées appartiennent à leurs propriétaires.
