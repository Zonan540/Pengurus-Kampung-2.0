// (juga /api/mp sebenar untuk tools/test_30z.py)
// Server ujian tempatan: public/ + /api/cloud sebenar (cloudAction) di atas stor dalam memori. Untuk tools/test_cloud.py sahaja.
import { createServer } from "node:http"
import { readFile } from "node:fs/promises"
import { join, normalize, extname } from "node:path"
import { activate, check } from "../netlify/lib/lic.mts"
import { cloudAction } from "../netlify/lib/cloud.mts"
import { mpAction } from "../netlify/lib/mp.mts"

const m = new Map<string, { v: any; e: number }>(); let n = 0
const st: any = {
  async getWithMetadata(k: string) { const x = m.get(k); return x ? { data: structuredClone(x.v), etag: String(x.e) } : null },
  async setJSON(k: string, v: any, o: any = {}) {
    const x = m.get(k)
    if (o.onlyIfNew && x) return { modified: false }
    if (o.onlyIfMatch && (!x || String(x.e) !== o.onlyIfMatch)) return { modified: false }
    m.set(k, { v: structuredClone(v), e: ++n }); return { modified: true }
  },
  async list({ prefix }: { prefix: string }) { return { blobs: [...m.keys()].filter((k) => k.startsWith(prefix)).map((key) => ({ key })) } },
  async delete(k: string) { m.delete(k) },
}
// stor berasingan untuk bilik multipemain, bentuk sama
const mm = new Map<string, any>(); let mn = 0
const mpst: any = {
  async getWithMetadata(k: string) { const x = mm.get(k); return x ? { data: structuredClone(x.v), etag: String(x.e) } : null },
  async setJSON(k: string, v: any, o: any = {}) { const x = mm.get(k); if (o.onlyIfNew && x) return { modified: false }; mm.set(k, { v: structuredClone(v), e: ++mn }); return { modified: true } },
  async list() { return { blobs: [...mm.keys()].map((key) => ({ key })) } },
  async delete(k: string) { mm.delete(k) },
}
export const KEY = "PK-ABCD-EFGH-JKLM-NPQR"
const { createHash } = await import("node:crypto")
await st.setJSON("r/" + createHash("sha256").update(KEY).digest("hex"), { src: "pk", status: "active", created: Date.now(), devices: [] })
export const KEY2 = "PK-BBBB-EFGH-JKLM-NPQR"
await st.setJSON("r/" + createHash("sha256").update(KEY2).digest("hex"), { src: "pk", status: "active", created: Date.now(), devices: [] })
let skew = 0, fail = false
const root = join(import.meta.dirname, "..", "public")
const types: Record<string, string> = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".json": "application/json", ".png": "image/png", ".webmanifest": "application/manifest+json" }
createServer(async (req, res) => {
  const u = new URL(req.url!, "http://x")
  const send = (s: number, b: unknown) => { res.writeHead(s, { "content-type": "application/json" }); res.end(JSON.stringify(b)) }
  if (req.method === "POST") {
    let t = ""; for await (const c of req) t += c
    const b = JSON.parse(t || "{}")
    if (u.pathname === "/__t") { if (b.add) skew += b.add; if (b.fail !== undefined) fail = b.fail; return send(200, { keys: [...m.keys()].filter((k) => k.startsWith("c/")) }) }
    if (u.pathname === "/api/activate") return send(200, await activate(st, async () => "invalid", b.key, b.deviceId))
    if (u.pathname === "/api/check") return send(200, await check(st, b.key, b.deviceId, b.token))
    if (u.pathname === "/api/cloud") { if (fail) return send(500, { error: "server" }); const r = await cloudAction(st, b, Date.now() + skew); return send(r.status, r.body) }
    if (u.pathname === "/api/mp") { if (fail) return send(500, { error: "server" }); const r = await mpAction(st, mpst, b); return send(r.status, r.body) }
    return send(200, { ok: true })
  }
  const p = normalize(u.pathname === "/" ? "/index.html" : u.pathname)
  try { const d = await readFile(join(root, p)); res.writeHead(200, { "content-type": types[extname(p)] ?? "application/octet-stream", "cache-control": "no-cache" }); res.end(d) }
  catch { res.writeHead(404); res.end() }
}).listen(Number(process.env.PORT || 18790), "127.0.0.1", () => console.log("sedia"))
