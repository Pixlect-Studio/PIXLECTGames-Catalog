# PIXELGames catalog

PIXELGames downloads its store from
[github.com/Pixlect-Studio/PIXLECTGames-Catalog](https://github.com/Pixlect-Studio/PIXLECTGames-Catalog),
reading the raw files at `https://raw.githubusercontent.com/Pixlect-Studio/PIXLECTGames-Catalog/main/`.
To publish, copy the contents of this folder to the root of that repository's `main` branch.
The repository must be **public**, or the app can't download from it.

```
catalog.json        the store listing
covers/<id>.png     capsule art (64x40, shown pixelated)
packages/<id>.pxg   the games
```

## .pxg packages

A `.pxg` file is a zip archive containing:

| file           | purpose                                                         |
|----------------|-----------------------------------------------------------------|
| `address.json` | manifest: `id`, `name`, `version`, `entry` (usually `index.html`), `cover`, `controls`, gamepad `map`/`map2` |
| `index.html`   | the game                                                        |
| anything else  | files the game loads with relative paths (e.g. `byte.js`)       |

## catalog.json entries

`id`, `name`, `studio`, `genre`, `cat` (`3d`, `2p`, `games`, `ports`), `price`, `release`,
`desc`, `cover`, plus for playable games `package`, `version`, `bytes`, `sha256`, `controls`, `map`.
Optional: `featured`, `isNew`, `is3D`, `players`, `soon` (coming soon, no package),
and `sale` (percent off; leave it out unless there is a real discount).

The app verifies every download against `sha256`, so rebuild after changing a game:

```
python build.py
```

`build.py` repacks `../games/*.html` into `packages/` and updates `bytes` and `sha256` in `catalog.json`.

## Reviews

Reviews are not part of the catalog. Players write them in the app after signing in, and they are
stored in Firebase (Cloud Firestore, project `pixlectgames`) under `games/{id}/reviews/{uid}`.
The rating labels ("VERY POSITIVE" etc.) are computed from those real reviews.
