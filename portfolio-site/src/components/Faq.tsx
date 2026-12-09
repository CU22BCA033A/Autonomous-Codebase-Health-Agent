"use client";
import { useState } from "react";

export function Faq({ items }: { items: { q: string; a: string }[] }) {
  const [open, setOpen] = useState<number | null>(0);
  return (
    <ul className="divide-y divide-white/10 border-y border-white/10">
      {items.map((f, i) => (
        <li key={f.q}>
          <button onClick={() => setOpen(open === i ? null : i)} aria-expanded={open === i} className="flex w-full items-center justify-between gap-6 py-6 text-left">
            <span className={`font-display text-[0.7rem] leading-relaxed tracking-[0.14em] transition-colors md:text-xs ${open === i ? "text-white" : "text-mist/80"}`}>{f.q}</span>
            <span className={`relative h-4 w-4 shrink-0 transition-transform duration-500 ${open === i ? "rotate-45 text-teal" : ""}`}>
              <span className="absolute left-0 top-1/2 h-px w-4 bg-current" /><span className="absolute left-1/2 top-0 h-4 w-px bg-current" />
            </span>
          </button>
          <div className={`grid transition-all duration-500 ${open === i ? "grid-rows-[1fr] pb-6 opacity-100" : "grid-rows-[0fr] opacity-0"}`}>
            <p className="overflow-hidden text-sm leading-relaxed text-haze">{f.a}</p>
          </div>
        </li>
      ))}
    </ul>
  );
}
