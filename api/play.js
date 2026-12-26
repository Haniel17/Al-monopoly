// Vercel entry for the live connection. Everything else on the site is a static file.
import http from 'node:http'; import { openRooms } from '../server/rooms.js'; import { memoryStore, postgresStore } from '../server/store.js';
// Vercel puts the prefix chosen when connecting a database in front of each name; this project's prefix is DATABASE_URL.
const env = process.env, url = env.DATABASE_URL || env.POSTGRES_URL || env.DATABASE_URL_DATABASE_URL, server = http.createServer((q, r) => { r.writeHead(200, { 'content-type': 'application/json', 'cache-control': 'no-store' }); r.end(JSON.stringify({ game: 'Omani Monopoly', store: url ? 'postgres' : 'memory' })); });
if (!url) console.warn('No DATABASE_URL: games only live on one server');
openRooms(server, url ? await postgresStore(url, env.DATABASE_URL_POSTGRES_URL_NON_POOLING || env.DATABASE_URL_UNPOOLED || env.POSTGRES_URL_NON_POOLING || url) : memoryStore());
export default server;
