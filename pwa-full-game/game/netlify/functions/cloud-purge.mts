import type { Config } from "@netlify/functions"
import { getStore } from "@netlify/blobs"
import { purgeRevoked } from "../lib/cloud.mts"
// Fungsi berjadual, sekali sehari. Padam data awan bagi kunci yang dibatalkan lebih 30 hari. Simpanan tempatan pemain tak disentuh.
export default async () => {
  const r = await purgeRevoked(getStore({ name: "licenses", consistency: "strong" }) as any)
  console.log("cloud-purge", JSON.stringify(r))   // hanya kiraan, tiada kunci atau id
}
export const config: Config = { schedule: "@daily" }
