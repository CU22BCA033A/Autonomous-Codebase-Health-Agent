"use client";
import { useEffect, useRef } from "react";
import { gsap } from "@/lib/gsap";
import { stats } from "@/lib/site";

/** Grid of figures that count up when scrolled into view; cells glow under the cursor. */
export function Stats() {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = ref.current!;
    const ctx = gsap.context(() => {
      el.querySelectorAll<HTMLElement>("[data-count]").forEach((n) => {
        const end = parseFloat(n.dataset.count!), dec = parseInt(n.dataset.dec || "0");
        const o = { v: 0 };
        gsap.to(o, { v: end, duration: 2, ease: "power3.out", scrollTrigger: { trigger: n, start: "top 90%", once: true },
          onUpdate: () => { n.textContent = o.v.toFixed(dec); } });
      });
      gsap.fromTo(el.querySelectorAll(".stat-cell"), { opacity: 0, y: 30 }, { opacity: 1, y: 0, clearProps: "transform,opacity", stagger: 0.06, duration: 0.8, ease: "power2.out", scrollTrigger: { trigger: el, start: "top 80%", once: true } });
    }, el);
    return () => ctx.revert();
  }, []);
  const onMove = (e: React.MouseEvent<HTMLDivElement>) => {
    const r = e.currentTarget.getBoundingClientRect();
    e.currentTarget.style.setProperty("--x", `${e.clientX - r.left}px`);
    e.currentTarget.style.setProperty("--y", `${e.clientY - r.top}px`);
  };
  return (
    <div ref={ref} className="grid grid-cols-2 border-l border-t border-white/10 md:grid-cols-4">
      {stats.map((s) => (
        <div key={s.label} onMouseMove={onMove} className="stat-cell dot-grid group relative flex min-h-40 flex-col justify-end overflow-hidden border-b border-r border-white/10 p-5 md:min-h-48">
          <div className="pointer-events-none absolute inset-0 opacity-0 transition-opacity duration-500 group-hover:opacity-100 [background:radial-gradient(260px_circle_at_var(--x)_var(--y),rgba(109,111,242,0.25),transparent_70%)]" />
          <div className="relative font-num text-4xl font-light md:text-5xl"><span data-count={s.value} data-dec={s.decimals ?? 0}>0</span>{s.suffix}</div>
          <div className="relative mt-2 font-display text-[0.55rem] leading-relaxed tracking-[0.18em] text-mist/70">{s.label}</div>
        </div>
      ))}
    </div>
  );
}
