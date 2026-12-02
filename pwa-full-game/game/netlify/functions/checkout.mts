import type { Config } from "@netlify/functions"
import { jsonCors as json, preflight } from "../lib/cors.mts"
import { createCheckout } from "../lib/pay.mts"

export default async (req: Request) => {
  const pf = preflight(req); if (pf) return pf
  const stripeKey = Netlify.env.get("STRIPE_SECRET_KEY")
  if (!stripeKey) return json({ error: "server" }, 500)
  const u = new URL(req.url)
  try {
    const url = await createCheckout(fetch, { stripeKey, resendKey: "", siteUrl: Netlify.env.get("SITE_URL") || "https://pengurus-kampung.com" },
      u.searchParams.get("lang"), u.searchParams.get("src"))
    return json({ url })
  } catch (e) { console.error("checkout gagal:", e instanceof Error ? e.message : "?"); return json({ error: "server" }, 502) }
}
export const config: Config = {
  path: "/api/checkout", method: ["POST", "OPTIONS"],
  rateLimit: { windowLimit: 10, windowSize: 60, aggregateBy: ["ip", "domain"] },
}
