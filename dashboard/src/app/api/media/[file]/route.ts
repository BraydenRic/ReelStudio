import fs from "node:fs";
import { NextResponse } from "next/server";
import { resolveSafeMediaPath } from "@/lib/data";

export const dynamic = "force-dynamic";

export async function GET(
  req: Request,
  context: { params: Promise<{ file: string }> },
) {
  const { file } = await context.params;
  const fullPath = resolveSafeMediaPath(decodeURIComponent(file));
  if (!fullPath) {
    return NextResponse.json({ error: "Not found" }, { status: 404 });
  }

  const stat = fs.statSync(fullPath);
  const fileSize = stat.size;
  const range = req.headers.get("range");
  const contentType = fullPath.endsWith(".jpg") || fullPath.endsWith(".jpeg")
    ? "image/jpeg"
    : fullPath.endsWith(".png")
      ? "image/png"
      : "video/mp4";

  if (range) {
    const match = /bytes=(\d+)-(\d*)/.exec(range);
    if (match) {
      const start = Number(match[1]);
      const end = match[2] ? Math.min(Number(match[2]), fileSize - 1) : Math.min(start + 4 * 1024 * 1024 - 1, fileSize - 1);
      if (start >= fileSize) {
        return new NextResponse(null, {
          status: 416,
          headers: { "Content-Range": `bytes */${fileSize}` },
        });
      }
      const chunkSize = end - start + 1;
      const stream = fs.createReadStream(fullPath, { start, end });
      const webStream = new ReadableStream({
        start(controller) {
          stream.on("data", (chunk) => controller.enqueue(chunk));
          stream.on("end", () => controller.close());
          stream.on("error", (e) => controller.error(e));
        },
        cancel() {
          stream.destroy();
        },
      });
      return new NextResponse(webStream, {
        status: 206,
        headers: {
          "Content-Range": `bytes ${start}-${end}/${fileSize}`,
          "Accept-Ranges": "bytes",
          "Content-Length": String(chunkSize),
          "Content-Type": contentType,
          "Cache-Control": "no-store",
        },
      });
    }
  }

  const stream = fs.createReadStream(fullPath);
  const webStream = new ReadableStream({
    start(controller) {
      stream.on("data", (chunk) => controller.enqueue(chunk));
      stream.on("end", () => controller.close());
      stream.on("error", (e) => controller.error(e));
    },
    cancel() {
      stream.destroy();
    },
  });
  return new NextResponse(webStream, {
    status: 200,
    headers: {
      "Content-Length": String(fileSize),
      "Accept-Ranges": "bytes",
      "Content-Type": contentType,
      "Cache-Control": "no-store",
    },
  });
}
