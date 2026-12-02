import type { Config } from "@netlify/functions"
import { getStore } from "@netlify/blobs"
import { fulfil, verifySignature } from "../lib/pay.mts"

export default async (req: Request) => {
  const secret = Netlify.env.get("STRIPE_WEBHOOK_SECRET"), resendKey = Netlify.env.get("RESEND_API_KEY")
  if (!secret || !resendKey) return new Response("config", { status: 500 })
  const raw = await req.text()
  if (!verifySignature(raw, req.headers.get("stripe-signature"), secret)) return new Response("sig", { status: 400 })
  let event: any
  try { event = JSON.parse(raw) } catch { return new Response("json", { status: 400 }) }
  try {
    await fulfil(getStore({ name: "licenses", consistency: "strong" }) as any, fetch,
      { stripeKey: Netlify.env.get("STRIPE_SECRET_KEY") ?? "", resendKey, siteUrl: "" }, event)
    return new Response("ok")
  } catch (e) { console.error("webhook gagal", event?.id, String((e as Error)?.message)); return new Response("retry", { status: 500 }) }
}
export const config: Config = { path: "/api/stripe-webhook", method: ["POST"] }
