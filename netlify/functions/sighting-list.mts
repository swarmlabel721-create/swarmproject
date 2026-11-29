import type { Config, Context } from "@netlify/functions";
import { stores, json } from "../lib/shared.mts";

// 承認済みの投稿だけを返す（公開用）
export default async (_req: Request, context: Context) => {
  const { sightings } = stores(context);
  const { blobs } = await sightings.list();
  const items = (await Promise.all(blobs.map((b) => sightings.get(b.key, { type: "json" }))))
    .filter((x: any) => x && x.status === "approved")
    .map((x: any) => ({ id: x.id, kind: x.kind, name: x.name, place: x.place, comment: x.comment, date: x.date, image: `/api/sighting-image/${x.id}`, approved: x.approved }));
  // 承認順に通し番号（旅の何件目の目撃か）を振り、新しい順に返す
  items.sort((a: any, b: any) => String(a.approved).localeCompare(String(b.approved)));
  items.forEach((x: any, i: number) => (x.no = i + 1));
  items.reverse();
  return json({ sightings: items });
};

export const config: Config = { path: "/api/sightings", method: "GET" };
