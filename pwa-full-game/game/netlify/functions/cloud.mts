import type { Config } from "@netlify/functions"
import { getStore } from "@netlify/blobs"
import { cloudAction, MAX_BYTES } from "../lib/cloud.mts"
import { jsonCors as json, preflight } from "../lib/cors.mts"
// POST /api/cloud (simpanan awan 3.0). Semua tindakan dalam badan JSON: meta, get, put, delete.
// Pengesahan: kunci + deviceId + token peranti (sama seperti /api/check). Tiada IP, header atau kunci dilog.
export default async (req: Request) => {
  const pf = preflight(req); if (pf) return pf
  let text: string
  try { text = await req.text() } catch { return json({ error: "format" }, 400) }
  if (text.length > Math.ceil((MAX_BYTES * 4) / 3) + 4096) return json({ error: "too_big", max: MAX_BYTES }, 413)
  let b: any
  try { b = JSON.parse(text) } catch { return json({ error: "format" }, 400) }
  try {
    const r = await cloudAction(getStore({ name: "licenses", consistency: "strong" }) as any, b)
    return json(r.body, r.status)
  } catch { return json({ error: "server" }, 500) }
}
export const config: Config = {
  path: "/api/cloud", method: ["POST", "OPTIONS"],
  rateLimit: { windowLimit: 30, windowSize: 60, aggregateBy: ["ip", "domain"] },
}
