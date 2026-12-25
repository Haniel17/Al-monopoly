# Al Monopoly (المونوبولي)

A 3D property-trading game set in Oman, for 3 to 6 people, each on their own phone held sideways. The classic rules, on a living island, with an optional battle royale on top: a sandstorm that closes in, supply crates, duels, and one player left standing.

## Play

Open the site, start a game, and share the 4 letters or the QR code.

To run it yourself: `npm install`, then `npm start`, and open one of the addresses it prints. Three tabs on one computer make three players.

## Where games live

| | |
|---|---|
| `DATABASE_URL` is set | In Postgres. Needed online, where several servers run at once. The table is made automatically. |
| Not set | In memory, on one computer. Stopping the server ends the games. |

## Online (Vercel)

`vercel.json` builds the static site into `dist/` and runs `api/play.js` as the live connection. Connect a Postgres database to the project (Storage, then Neon) so that `DATABASE_URL` is set, and redeploy. `/api/play` tells you which store is in use.

## Change things

| What | Where |
|---|---|
| Places, prices, rents, cards, storm and items | `shared/board.js` |
| Rules | `shared/engine.js` |
| Rooms, auction clock, away players | `server/rooms.js`, `server/store.js` |
| Board, dice, camera, characters | `public/world.js` |
| Island, water, trees, village, bank, people | `public/land.js` |
| Storm, crates, coins, bubbles | `public/fx.js` |
| Screens and buttons | `public/app.js`, `public/style.css` |
| Buildings and characters | `blender/`, rebuilt with `blender/build.sh` (Blender 5.2) |

Tests: `npm test`. Set `TEST_DATABASE_URL` to a scratch Postgres to include the test with two servers. Design notes: `docs/design.md`.
