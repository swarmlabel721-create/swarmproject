import type { Config, Context } from "@netlify/functions";
import { stores, checkPassword } from "../lib/shared.mts";

// 承認済みの写真は誰でも見られる。承認待ちはパスワード（ヘッダー）が必要。
export default async (req: Request, context: Context) => {
  const id = context.params.id;
  const { sightings, sightingImages } = stores(context);
  const entry: any = await sightings.get(id, { type: "json" });
  if (!entry) return new Response("not found", { status: 404 });
  const approved = entry.status === "approved";
  if (!approved && !checkPassword(req.headers.get("x-upload-password"))) return new Response("not found", { status: 404 });
  const res = await sightingImages.getWithMetadata(id, { type: "arrayBuffer" });
  if (!res) return new Response("not found", { status: 404 });
  return new Response(res.data, {
    headers: {
      "content-type": String(res.metadata?.contentType || "image/jpeg"),
      "cache-control": approved ? "public, max-age=3600" : "no-store",
    },
  });
};

export const config: Config = { path: "/api/sighting-image/:id", method: "GET" };
