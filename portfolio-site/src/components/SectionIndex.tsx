"use client";
import { useEffect, useState } from "react";

/**
 * Right-edge section navigator: thin ticks that expand into labels on hover,
 * highlighting the section in view. Reads sections with [data-section].
 */
export function SectionIndex() {
  const [items, setItems] = useState<{ id: string; label: string }[]>([]);
  const [active, setActive] = useState("");

  useEffect(() => {
    const els = Array.from(document.querySelectorAll<HTMLElement>("[data-section]"));
    setItems(els.map((e) => ({ id: e.id, label: e.dataset.section! })));
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => e.isIntersecting && setActive(e.target.id));
    }, { rootMargin: "-45% 0px -50% 0px" });
    els.forEach((e) => io.observe(e));
    return () => io.disconnect();
  }, []);

  if (items.length < 2) return null;
  return (
    <nav className="group fixed right-3 top-1/2 z-40 hidden -translate-y-1/2 md:block" aria-label="Sections">
      <ul className="flex flex-col items-end gap-2.5 rounded-lg p-2 transition-colors duration-300 group-hover:bg-ink/80 group-hover:backdrop-blur">
        {items.map((it) => (
          <li key={it.id}>
            <a href={`#${it.id}`} className="flex items-center justify-end gap-3">
              <span className={`max-w-0 overflow-hidden whitespace-nowrap font-display text-[0.55rem] tracking-[0.2em] opacity-0 transition-all duration-300 group-hover:max-w-[220px] group-hover:opacity-100 ${active === it.id ? "text-teal" : "text-mist/70 hover:text-white"}`}>{it.label}</span>
              <span className={`block h-px transition-all duration-300 ${active === it.id ? "w-6 bg-teal" : "w-3 bg-white/40"}`} />
            </a>
          </li>
        ))}
      </ul>
    </nav>
  );
}
