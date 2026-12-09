"use client";
import { useState } from "react";
import { services } from "@/lib/site";

export function ContactForm() {
  const [state, setState] = useState<"idle" | "sending" | "ok" | "error">("idle");
  const [msg, setMsg] = useState("");
  const submit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setState("sending");
    const data = Object.fromEntries(new FormData(e.currentTarget));
    try {
      const res = await fetch("/api/contact", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(data) });
      const j = await res.json();
      if (!res.ok) throw new Error(j.error || "Something went wrong");
      setState("ok"); setMsg("Thanks — your message is in. I'll reply within two working days."); (e.target as HTMLFormElement).reset();
    } catch (err) { setState("error"); setMsg((err as Error).message); }
  };
  const field = "w-full rounded-md border border-line bg-white/[0.03] px-4 py-3 text-sm outline-none transition-colors placeholder:text-haze/70 focus:border-accent focus:bg-white/[0.05]";
  return (
    <form onSubmit={submit} className="grid gap-4 sm:grid-cols-2">
      <label className="sr-only" htmlFor="name">Name</label>
      <input id="name" name="name" required placeholder="Your name" className={field} />
      <label className="sr-only" htmlFor="email">Email</label>
      <input id="email" name="email" type="email" required placeholder="Email address" className={field} />
      <label className="sr-only" htmlFor="service">Service</label>
      <select id="service" name="service" className={`${field} sm:col-span-2`} defaultValue="">
        <option value="" disabled>What can I help with?</option>
        {services.map((s) => <option key={s.slug} value={s.slug} className="bg-ink">{s.title} {s.accent}</option>)}
        <option value="other" className="bg-ink">Something else</option>
      </select>
      <label className="sr-only" htmlFor="message">Message</label>
      <textarea id="message" name="message" required rows={6} placeholder="Tell me about your project, timeline and budget" className={`${field} sm:col-span-2`} />
      {/* honeypot */}
      <input name="company" tabIndex={-1} autoComplete="off" className="hidden" aria-hidden />
      <div className="flex flex-wrap items-center gap-4 sm:col-span-2">
        <button disabled={state === "sending"} className="btn-glow rounded-md bg-white/5 px-6 py-3 font-display text-[0.6rem] tracking-[0.2em] transition-colors hover:bg-white/10 disabled:opacity-50">
          {state === "sending" ? "Sending…" : "Send message"}
        </button>
        {msg && <p role="status" className={`text-sm ${state === "ok" ? "text-teal" : "text-red-400"}`}>{msg}</p>}
      </div>
    </form>
  );
}
