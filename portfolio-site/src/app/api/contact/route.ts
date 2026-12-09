import { NextResponse } from "next/server";

/**
 * Contact endpoint. Validates input and logs it. To deliver messages by email,
 * add a provider here (e.g. Resend, SMTP) using a server-side env variable.
 */
export async function POST(req: Request) {
  let body: Record<string, unknown>;
  try { body = await req.json(); } catch { return NextResponse.json({ error: "Invalid request" }, { status: 400 }); }
  const name = String(body.name ?? "").trim();
  const email = String(body.email ?? "").trim();
  const message = String(body.message ?? "").trim();
  if (body.company) return NextResponse.json({ ok: true }); // honeypot: silently accept bots
  if (!name || name.length > 120) return NextResponse.json({ error: "Please enter your name." }, { status: 422 });
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return NextResponse.json({ error: "Please enter a valid email." }, { status: 422 });
  if (message.length < 10 || message.length > 5000) return NextResponse.json({ error: "Message should be 10–5000 characters." }, { status: 422 });
  console.log("[contact]", { name, email, service: body.service, length: message.length });
  return NextResponse.json({ ok: true });
}
