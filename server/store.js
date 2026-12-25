// Where games live. On one computer that is memory; online, several servers share a Postgres database.
// put() only succeeds if nobody else has moved since `n`, so two servers can never both apply a move.
const DAY = 24 * 3600e3;
export function memoryStore() {
  const rooms = new Map(); let tell = () => {};
  return {
    onChange: f => { tell = f; },
    get: async code => { const r = rooms.get(code); return r && { ...structuredClone(r.data), n: r.n, seen: { ...r.seen } }; },
    add: async (code, data) => { const old = rooms.get(code); if (old && Date.now() - old.used < DAY) return false; rooms.set(code, { n: 0, data: structuredClone(data), seen: {}, used: Date.now() }); return true; },
    put: async (code, data, n) => { const r = rooms.get(code); if (!r || r.n !== n) return false; r.n++; r.data = structuredClone(data); r.used = Date.now(); tell(code); return true; },
    seen: async (code, id, at, loud) => { const r = rooms.get(code); if (r) { r.seen[id] = at; if (loud) tell(code); } },
  };
}

export async function postgresStore(url, direct = url) {
  const { default: pg } = await import('pg'), pool = new pg.Pool({ connectionString: url, max: 4, idleTimeoutMillis: 20000 }); let tell = () => {}, lost = () => {}, ear;
  pool.on('error', () => {});
  const listen = async () => { // one open line per server that hears about every change
    const c = new pg.Client({ connectionString: direct }); let down = false; const again = () => { if (down) return; down = true; ear = null; c.end().catch(() => {}); setTimeout(listen, 1500).unref(); };
    c.on('error', again); c.on('end', again); c.on('notification', m => tell(m.payload)); try { await c.connect(); await c.query('listen rooms'); ear = c; lost(); } catch { again(); }
  };
  await pool.query(`create table if not exists rooms (code text primary key, n int not null default 0, data jsonb not null, seen jsonb not null default '{}', used timestamptz not null default now())`); listen();
  const hush = code => { tell(code); return pool.query(`select pg_notify('rooms', $1)`, [code]); };
  return {
    shared: true, onChange: (f, all) => { tell = f; lost = all; }, get listening() { return !!ear; },
    get: async code => { const { rows: [r] } = await pool.query('select n, data, seen from rooms where code = $1', [code]); return r && { ...r.data, n: r.n, seen: r.seen }; },
    // a code nobody has used for a day is free again, so the table never outgrows the number of codes
    add: async (code, data) => (await pool.query(`insert into rooms (code, data) values ($1, $2) on conflict (code) do update set data = excluded.data, n = 0, seen = '{}', used = now() where rooms.used < now() - interval '1 day'`, [code, data])).rowCount === 1,
    put: async (code, data, n) => { const ok = (await pool.query('update rooms set data = $2, n = n + 1, used = now() where code = $1 and n = $3', [code, data, n])).rowCount === 1; if (ok) await hush(code); return ok; },
    seen: async (code, id, at, loud) => { await pool.query('update rooms set seen = seen || jsonb_build_object($2::text, $3::bigint) where code = $1', [code, id, at]); if (loud) await hush(code); },
  };
}
