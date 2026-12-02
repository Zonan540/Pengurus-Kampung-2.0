import type { Config } from "@netlify/functions"
import { getStore } from "@netlify/blobs"
import { activate, parseKey, type Verify } from "../lib/lic.mts"
import { jsonCors as json, preflight } from "../lib/cors.mts"

// Semak Download Key itch di server itch. 'error' = itch tak boleh dicapai (bukan salah pembeli).
const verify: Verify = async (dlKey) => {
  const apiKey = Netlify.env.get("ITCH_API_KEY"), gameId = Netlify.env.get("ITCH_GAME_ID")
  if (!apiKey || !gameId) return "error"
  try {
    const r = await fetch(`https://itch.io/api/1/key/game/${encodeURIComponent(gameId)}/download_keys?download_key=${encodeURIComponent(dlKey)}`,
      { headers: { Authorization: apiKey }, signal: AbortSignal.timeout(8000) })
    if (r.status >= 500 || r.status === 429 || r.status === 401 || r.status === 403) return "error"
    if (!r.ok) return "invalid"
    const j: any = await r.json()
    return j?.download_key && String(j.download_key.game_id) === String(gameId) ? "valid" : "invalid"
  } catch { return "error" }
}
export default async (req: Request) => {
  const pf = preflight(req); if (pf) return pf
  let body: any
  try { body = await req.json() } catch { return json({ error: "format" }, 400) }
  if (!parseKey(body?.key)) return json({ error: "format" }, 400)
  try {
    const r = await activate(getStore({ name: "licenses", consistency: "strong" }), verify, body.key, body.deviceId, body.via)
    if (r.ok) return json({ ok: true, token: r.token })
    return json({ error: r.error }, r.error === "format" ? 400 : r.error === "itch_unavailable" || r.error === "busy" ? 503 : 403)
  } catch { return json({ error: "server" }, 500) }
}
export const config: Config = {
  path: "/api/activate", method: ["POST", "OPTIONS"],
  rateLimit: { windowLimit: 20, windowSize: 60, aggregateBy: ["ip", "domain"] },
}
