// Pelayan ujian: guna kod SEBENAR lic.mts dan cors.mts dengan stor dalam memori. Hanya untuk test_zip.py.
// Guna: node --experimental-strip-types tools/zip_api_server.mts <port> [nocors]
import http from "node:http"
import { activate, check } from "../netlify/lib/lic.mts"
import { CORS, preflight, jsonCors } from "../netlify/lib/cors.mts"
import { parseStat, recordStat } from "../netlify/lib/stats.mts"
const port = Number(process.argv[2]), nocors = process.argv[3] === "nocors"
const GOOD = "htYoAChPEDTdOutxZZFYuWLW4ydKCysqaEwB83KU"
const m = new Map<string, { v: any; e: number }>(); let n = 0
const store: any = {
  async getWithMetadata(k: string) { const x = m.get(k); return x ? { data: structuredClone(x.v), etag: String(x.e) } : null },
  async setJSON(k: string, v: any, o: any = {}) {
    const x = m.get(k)
    if (o.onlyIfNew && x) return { modified: false }
    if (o.onlyIfMatch && (!x || String(x.e) !== o.onlyIfMatch)) return { modified: false }
    m.set(k, { v: structuredClone(v), e: ++n }); return { modified: true }
  },
}
let opts = 0; const statlog: any[] = []
const verify = async (k: string) => (k === GOOD ? ("valid" as const) : ("invalid" as const))
const plain = (b: unknown, status = 200) => Response.json(b, { status })
http.createServer(async (rq, rs) => {
  const url = new URL(rq.url!, "http://x"); const chunks: Buffer[] = []
  for await (const c of rq) chunks.push(c as Buffer)
  const req = new Request(url, { method: rq.method, body: ["GET", "HEAD", "OPTIONS"].includes(rq.method!) ? undefined : Buffer.concat(chunks) })
  let res: Response
  if (url.pathname === "/_state") res = plain([...m.values()].map((x) => x.v))
  else if (url.pathname === "/_reset") { m.clear(); res = plain({ ok: true }) }
  else if (url.pathname === "/_opts") res = plain({ opts })
  else if (url.pathname === "/_stats") res = plain((m.get("s/agg") || { v: null }).v)
  else if (url.pathname === "/_statlog") res = plain(statlog)
  else if (url.pathname === "/_revoke") { for (const [k, x] of m) m.set(k, { v: { ...x.v, status: "revoked" }, e: ++n }); res = plain({ ok: true }) }
  else if (req.method === "OPTIONS") { opts++; res = nocors ? new Response(null, { status: 405 }) : preflight(req)! }
  else {
    const J = nocors ? plain : jsonCors
    let body: any; try { body = await req.json() } catch { body = null }
    if (url.pathname === "/api/stat") {
      const ct = rq.headers["content-type"] || ""; const pr = parseStat(body); statlog.push({ ct, ok: !!pr, t: body?.t })
      if (!pr) res = J({ error: "format" }, 400); else { await recordStat(store, pr); res = J({ ok: true }) }
    } else if (!body) res = J({ error: "format" }, 400)
    else if (url.pathname === "/api/activate") {
      const r = await activate(store, verify, body.key, body.deviceId, body.via)
      res = r.ok ? J({ ok: true, token: r.token }) : J({ error: r.error }, r.error === "format" ? 400 : 403)
    } else if (url.pathname === "/api/check") res = J(await check(store, body.key, body.deviceId, body.token))
    else res = J({ error: "404" }, 404)
  }
  rs.writeHead(res.status, Object.fromEntries(res.headers)); rs.end(Buffer.from(await res.arrayBuffer()))
}).listen(port, "127.0.0.1", () => console.log("siap"))
void CORS
