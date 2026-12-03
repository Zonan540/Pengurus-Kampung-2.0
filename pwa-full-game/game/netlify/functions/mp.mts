import type { Config } from "@netlify/functions"
import { getStore } from "@netlify/blobs"
import { mpAction, MAX_BODY } from "../lib/mp.mts"
import { jsonCors as json, preflight } from "../lib/cors.mts"
// POST /api/mp (multipemain 3.0). Tindakan dalam badan JSON: create, join, host, guest, leave. Tiada IP atau kunci dilog.
export default async (req: Request) => {
  const pf = preflight(req); if (pf) return pf
  let text: string
  try { text = await req.text() } catch { return json({ error: "format" }, 400) }
  if (text.length > MAX_BODY) return json({ error: "too_big" }, 413)
  let b: any
  try { b = JSON.parse(text) } catch { return json({ error: "format" }, 400) }
  try {
    const r = await mpAction(getStore({ name: "licenses", consistency: "strong" }) as any, getStore({ name: "mp", consistency: "strong" }) as any, b)
    return json(r.body, r.status)
  } catch { return json({ error: "server" }, 500) }
}
export const config: Config = {
  path: "/api/mp", method: ["POST", "OPTIONS"],
  // dua telefon pada Wi-Fi sama berkongsi IP: host ~30/minit, kawan ~40/minit, tambah ruang untuk cuba semula
  rateLimit: { windowLimit: 150, windowSize: 60, aggregateBy: ["ip", "domain"] },
}
