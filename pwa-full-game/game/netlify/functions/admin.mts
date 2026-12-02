import type { Config } from "@netlify/functions"
import { getStore } from "@netlify/blobs"
import { createHash, timingSafeEqual } from "node:crypto"
import { adminAction } from "../lib/admin.mts"

const h = (s: string) => createHash("sha256").update(s).digest()
const json = (b: unknown, status = 200) => Response.json(b, { status, headers: { "Cache-Control": "no-store" } })

export default async (req: Request) => {
  const secret = Netlify.env.get("ADMIN_TOKEN")
  if (!secret || secret.length < 24) return json({ error: "ADMIN_TOKEN belum diset" }, 503)
  const given = (req.headers.get("authorization") || "").replace(/^Bearer\s+/i, "")
  if (!timingSafeEqual(h(given), h(secret))) return json({ error: "tak dibenarkan" }, 401)
  let body: any
  try { body = await req.json() } catch { return json({ error: "format" }, 400) }
  try {
    const r = await adminAction(getStore({ name: "licenses", consistency: "strong" }) as any, body)
    return json(r.body, r.status)
  } catch { return json({ error: "server" }, 500) }
}
export const config: Config = {
  path: "/api/admin", method: ["POST"],
  rateLimit: { windowLimit: 30, windowSize: 60, aggregateBy: ["ip", "domain"] },
}
