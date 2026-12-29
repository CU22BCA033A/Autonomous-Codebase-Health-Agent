import { NextRequest } from "next/server";
import { runScan } from "@/lib/orchestrator";
import type { ScanEvent } from "@/lib/types";

// Node runtime required: this route spawns fetch+stream-extract of a
// tarball and reads/greps files from /tmp — not available on the Edge
// runtime.
export const runtime = "nodejs";
// 60s was too tight in practice: a real repo (several findings, each
// triaged via multiple sequential Groq calls) routinely exceeds it and
// Vercel kills the function mid-request, returning its own HTML/text error
// page instead of a JSON response. 300s is Vercel's documented ceiling for
// Hobby with Fluid Compute (the default since ~2025) — if your account
// predates that and this causes a deploy-time "maxDuration too high"
// error, enable Fluid Compute under Project Settings → Functions, or lower
// this back down and reduce DOCKET_MAX_FINDINGS to compensate.
export const maxDuration = 300;

export async function POST(req: NextRequest): Promise<Response> {
  let body: { repo?: string };
  try {
    body = await req.json();
  } catch {
    return Response.json({ error: "Invalid JSON body" }, { status: 400 });
  }

  if (!body.repo || typeof body.repo !== "string") {
    return Response.json({ error: "Missing 'repo' (e.g. \"owner/repo\" or a github.com URL)" }, { status: 400 });
  }

  if (!process.env.GROQ_API_KEY) {
    return Response.json(
      { error: "GROQ_API_KEY is not configured on this deployment. Get a free key at console.groq.com/keys." },
      { status: 500 },
    );
  }

  const repoInput = body.repo;

  // Streamed as NDJSON (one ScanEvent per line) rather than one big JSON
  // response at the end — a scan can take up to five minutes, and the
  // page should show real progress (phase changes, each finding the
  // moment it's triaged) instead of staring at a spinner with no signal.
  const encoder = new TextEncoder();
  const stream = new ReadableStream<Uint8Array>({
    async start(controller) {
      const emit = (event: ScanEvent) => {
        controller.enqueue(encoder.encode(`${JSON.stringify(event)}\n`));
      };
      try {
        await runScan(repoInput, emit);
      } catch (err) {
        emit({ type: "error", message: (err as Error).message });
      } finally {
        controller.close();
      }
    },
  });

  return new Response(stream, {
    headers: {
      "content-type": "application/x-ndjson; charset=utf-8",
      "cache-control": "no-cache, no-transform",
    },
  });
}
