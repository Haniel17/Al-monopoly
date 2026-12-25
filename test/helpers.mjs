import { spawn } from 'node:child_process'; import WebSocket from 'ws';
export const sleep = ms => new Promise(r => setTimeout(r, ms));
/** Start the game server and wait until it is listening; a crash on start is an error, not a hang. */
export const start = (port, env = {}) => new Promise((ok, no) => { const p = spawn(process.execPath, ['server.js'], { env: { ...process.env, HOST: '127.0.0.1', ...env, PORT: port }, stdio: ['ignore', 'pipe', 'inherit'] }); p.stdout.once('data', () => ok(p)); p.once('exit', c => no(Error(`server stopped with ${c}`))); });
export const client = (port, origin) => new Promise((ok, no) => { const ws = new WebSocket(`ws://127.0.0.1:${port}/api/play`, origin ? { origin } : {}); ws.log = []; ws.on('message', m => { m = JSON.parse(m); ws.log.push(m); if (m.t === 'state') ws.s = m.s; if (m.t === 'seat') ws.seat = m; }); ws.say = m => ws.send(JSON.stringify(m)); ws.on('open', () => ok(ws)); ws.on('error', no); });
/** Wait for something to become true. */
export const until = async (what, ok, ms = 8000) => { for (const end = Date.now() + ms; !ok(); await sleep(20)) if (Date.now() > end) throw Error(`timed out waiting for ${what}`); };
