import type { Config } from "@netlify/functions"
import { getStore } from "@netlify/blobs"
import { check } from "../lib/lic.mts"
import { jsonCors as json, preflight } from "../lib/cors.mts"
export default async (req: Request) => {
  const pf = preflight(req); if (pf) return pf
  let body: any
  try { body = await req.json() } catch { return json({ error: "format" }, 400) }
  try {
    const r: any = await check(getStore({ name: "licenses", consistency: "strong" }), body?.key, body?.deviceId, body?.token)
    return r.error ? json(r, 400) : json(r)
  } catch { return json({ error: "server" }, 500) }
}
export const config: Config = {
  path: "/api/check", method: ["POST", "OPTIONS"],
  rateLimit: { windowLimit: 60, windowSize: 60, aggregateBy: ["ip", "domain"] },
}
