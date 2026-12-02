import type { Config } from "@netlify/functions"
import { getStore } from "@netlify/blobs"
import { jsonCors as json, preflight } from "../lib/cors.mts"
import { parseStat, recordStat } from "../lib/stats.mts"
// POST /api/stat. Badan JSON dihantar sebagai text/plain supaya zip dari file:// tak perlukan preflight.
// Tiada IP, header atau kunci dibaca atau disimpan.
export default async (req: Request) => {
  const pf = preflight(req); if (pf) return pf
  let b: any
  try { b = JSON.parse(await req.text()) } catch { return json({ error: "format" }, 400) }
  const p = parseStat(b); if (!p) return json({ error: "format" }, 400)
  try { await recordStat(getStore({ name: "licenses", consistency: "strong" }) as any, p); return json({ ok: true }) } catch { return json({ error: "server" }, 500) }
}
export const config: Config = {
  path: "/api/stat", method: ["POST", "OPTIONS"],
  rateLimit: { windowLimit: 30, windowSize: 60, aggregateBy: ["ip", "domain"] },
}
