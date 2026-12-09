"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { insights, nav, projects, services, site } from "@/lib/site";

type Item = { label: string; hint: string; href: string };

/** ⌘K / Ctrl+K quick navigation across pages, services, work and posts. */
export function CommandPalette() {
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState("");
  const [idx, setIdx] = useState(0);
  const input = useRef<HTMLInputElement>(null);
  const router = useRouter();

  const all: Item[] = useMemo(() => [
    { label: "Home", hint: "Page", href: "/" },
    ...nav.map((n) => ({ label: n.label, hint: "Page", href: n.href })),
    { label: "Contact", hint: "Page", href: "/contact" },
    ...services.map((s) => ({ label: `${s.title} ${s.accent}`, hint: "Service", href: `/services/${s.slug}` })),
    ...projects.map((p) => ({ label: p.title, hint: "Case study", href: `/work/${p.slug}` })),
    ...insights.map((p) => ({ label: p.title, hint: "Insight", href: `/insights#${p.slug}` })),
    { label: `Email ${site.email}`, hint: "Action", href: `mailto:${site.email}` },
  ], []);

  const list = all.filter((i) => i.label.toLowerCase().includes(q.toLowerCase())).slice(0, 9);

  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") { e.preventDefault(); setOpen((o) => !o); }
      if (e.key === "Escape") setOpen(false);
    };
    const ev = () => setOpen(true);
    addEventListener("keydown", key); addEventListener("open-palette", ev);
    return () => { removeEventListener("keydown", key); removeEventListener("open-palette", ev); };
  }, []);
  useEffect(() => { if (open) { setQ(""); setIdx(0); setTimeout(() => input.current?.focus(), 30); window.__lenis?.stop(); } else window.__lenis?.start(); }, [open]);

  const go = (it: Item) => { setOpen(false); if (it.href.startsWith("mailto:")) location.href = it.href; else router.push(it.href); };

  if (!open) return null;
  return (
    <div className="fixed inset-0 z-[95] flex items-start justify-center bg-black/60 px-4 pt-[15vh] backdrop-blur-sm" onClick={() => setOpen(false)}>
      <div className="glass w-full max-w-xl overflow-hidden rounded-xl bg-ink-2/95" onClick={(e) => e.stopPropagation()} role="dialog" aria-label="Command palette">
        <input
          ref={input} value={q}
          onChange={(e) => { setQ(e.target.value); setIdx(0); }}
          onKeyDown={(e) => {
            if (e.key === "ArrowDown") { e.preventDefault(); setIdx((i) => Math.min(i + 1, list.length - 1)); }
            if (e.key === "ArrowUp") { e.preventDefault(); setIdx((i) => Math.max(i - 1, 0)); }
            if (e.key === "Enter" && list[idx]) go(list[idx]);
          }}
          placeholder="Jump to a page, service or project…"
          className="w-full border-b border-line bg-transparent px-5 py-4 text-sm outline-none placeholder:text-haze"
        />
        <ul className="max-h-[50vh] overflow-auto p-2">
          {list.map((it, i) => (
            <li key={it.href + it.label}>
              <button onMouseEnter={() => setIdx(i)} onClick={() => go(it)} className={`flex w-full items-center justify-between rounded-md px-3 py-2.5 text-left text-sm transition-colors ${i === idx ? "bg-accent/20 text-white" : "text-mist"}`}>
                {it.label}<span className="font-display text-[0.5rem] tracking-[0.2em] text-haze">{it.hint}</span>
              </button>
            </li>
          ))}
          {!list.length && <li className="px-3 py-6 text-center text-sm text-haze">No results</li>}
        </ul>
        <div className="flex gap-4 border-t border-line px-5 py-2 text-[0.65rem] text-haze"><span>↑↓ navigate</span><span>↵ open</span><span>esc close</span></div>
      </div>
    </div>
  );
}
