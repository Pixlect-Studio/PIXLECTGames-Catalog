"""Packs the games in ../games into .pxg packages and refreshes catalog.json.

A .pxg file is a zip archive containing:
  address.json  - the package manifest (id, name, version, entry file, controls...)
  index.html    - the game itself
  cover.png     - capsule art shown by the launcher
  ...           - anything else the game loads (e.g. byte.js)

Run:  python catalog-test/build.py
"""
import hashlib
import json
import re
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAMES = HERE.parent / 'games'

# catalog id -> source html in ../games
SOURCES = {
    'voxel': 'voxel.html', 'cubes': 'cubes.html', 'racer3d': 'racer3d.html', 'shooter': 'shooter.html',
    'quest': 'platformer.html', 'racer': 'racer.html',
    'pong': 'pong.html', 'cycles': 'cycles.html',
    'voxelbox': 'voxelbox.html', 'geocrash': 'geocrash.html', 'teleportal': 'teleportal.html', 'pixeltube': 'pixeltube.html',
    'blaster': 'blaster.html', 'dungeon': 'dungeon.html', 'snake': 'snake.html', 'bricks': 'bricks.html', 'skyhop': 'skyhop.html',
    'bloxz': 'bloxz.html', 'merge': 'merge.html', 'mines': 'mines.html', 'puck': 'puck.html', 'rocks': 'rocks.html',
}
FIXED_TIME = (2026, 1, 1, 0, 0, 0)   # fixed zip timestamps so unchanged games rebuild byte-for-byte
MANIFEST_KEYS = ('id', 'name', 'version', 'studio', 'genre', 'desc', 'controls', 'players', 'map', 'map2')


def local_assets(html):
    """Relative files the page references with src="..." / href="..."."""
    refs = re.findall(r'(?:src|href)\s*=\s*"([^"#?]+)"', html)
    return sorted({r for r in refs if not re.match(r'^(?:[a-z]+:|//|/)', r, re.I)})


def build(game):
    gid = game['id']
    html = (GAMES / SOURCES[gid]).read_text(encoding='utf-8')
    manifest = {'format': 'pxg', 'formatVersion': 1, 'entry': 'index.html', 'cover': 'cover.png'}
    manifest.update({k: game[k] for k in MANIFEST_KEYS if k in game})
    out = HERE / game['package']
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        def put(name, data):
            info = zipfile.ZipInfo(name, FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
        put('address.json', json.dumps(manifest, indent=2))
        put('index.html', html)
        put('cover.png', (HERE / game['cover']).read_bytes())
        for asset in local_assets(html):
            put(asset, (GAMES / asset).read_bytes())
    data = out.read_bytes()
    game['bytes'] = len(data)
    game['sha256'] = hashlib.sha256(data).hexdigest()
    print(f'  {out.name:14} {len(data) / 1024:7.1f} KB')


def main():
    path = HERE / 'catalog.json'
    catalog = json.loads(path.read_text(encoding='utf-8'))
    print('Building packages...')
    for game in catalog['games']:
        if game.get('package'):
            build(game)
    path.write_text(json.dumps(catalog, indent=2), encoding='utf-8')
    print('catalog.json updated.')


if __name__ == '__main__':
    main()
