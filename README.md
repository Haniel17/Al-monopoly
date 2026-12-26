<img src="docs/brand/logo-1024.png" width="140" alt="">

# Omani Monopoly (المونوبولي العُماني)

A 3D property-trading game set in Oman, for 3 to 6 people, each on their own phone held sideways. Classic board-game rules, except that you build one house each time you land on your own place. Played in an open world: a bay city modelled on Muscat, with white houses under bare brown mountains, a corniche, forts, palms and real traffic in clear daylight. Everyone rolls once at the start to set the turn order, and it stays the same all game.

## Play

Open the site, start a game, and share the 4 letters or the QR code.

To put it on a phone: on Android press Install the app on the start screen; on iPhone open the site in Safari, press Share, then Add to Home Screen.

To run it yourself: `npm install`, then `npm start`, and open one of the addresses it prints. Three tabs on one computer make three players.

## Where games live

| | |
|---|---|
| `DATABASE_URL` is set | In Postgres. Needed online, where several servers run at once. The table is made automatically. |
| Not set | In memory, on one computer. Stopping the server ends the games. |

## Online (Vercel)

`vercel.json` builds the static site into `dist/` (one minified script, gzipped models, addresses that change with their contents so phones keep them) and runs `api/play.js` as the live connection. Connect a Postgres database to the project (Storage, then Neon) so that `DATABASE_URL` is set, and redeploy. `/api/play` tells you which store is in use.

## Change things

| What | Where |
|---|---|
| Places, prices, rents and cards | `shared/board.js` |
| Rules | `shared/engine.js` |
| Rooms, auction clock, away players | `server/rooms.js`, `server/store.js` |
| Board, dice, camera, characters | `public/world.js` |
| City layout, roads, sea, trees, bank, traffic, people | `public/land.js` |
| Coins, confetti, dust, labels, bubbles | `public/fx.js` |
| Screens and buttons | `public/app.js`, `public/style.css` |
| Logo and app icons | `blender/logo.py`, `public/icons/`, `public/manifest.webmanifest` |
| Playing pieces: the list and names | `KINDS` in `shared/board.js`; each needs `public/models/pieces/<id>.glb` and `<id>.webp` |
| Playing pieces: the models | `blender/cars.py`, `garage.py`, `toys.py`, `characters.py`; build one with `blender -b -P blender/cars.py -- chiron` |
| Buildings | `blender/places.py`, everything rebuilt with `blender/build.sh` (Blender 5.2) |
| Smaller models | After rebuilding `town`, run `blender -b -P blender/far.py`. Then pack mosque, side0 to side3, palace and town with `npx @gltf-transform/cli meshopt in.glb out.glb --level high --quantize-position 15 --quantize-normal 10 --quantize-texcoord 14` |

Tests: `npm test`. Set `TEST_DATABASE_URL` to a scratch Postgres to include the test with two servers. Design notes: `docs/design.md`.
