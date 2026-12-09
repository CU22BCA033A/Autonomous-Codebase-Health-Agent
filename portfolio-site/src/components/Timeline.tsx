"use client";
import { useEffect, useRef, useState } from "react";
import { gsap, ScrollTrigger } from "@/lib/gsap";
import { timeline } from "@/lib/site";

/**
 * Pinned scroll timeline: the section pins while scrolling, the active year grows,
 * a progress rail fills and the detail card swaps. Falls back to a list on mobile.
 */
export function Timeline() {
  const ref = useRef<HTMLDivElement>(null);
  const [active, setActive] = useState(0);
  useEffect(() => {
    const el = ref.current!;
    const mm = gsap.matchMedia();
    mm.add("(min-width: 768px) and (prefers-reduced-motion: no-preference)", () => {
      const st = ScrollTrigger.create({
        trigger: el, start: "top top", end: `+=${timeline.length * 70}%`, pin: true, scrub: true,
        onUpdate: (self) => {
          setActive(Math.min(timeline.length - 1, Math.floor(self.progress * timeline.length)));
          el.style.setProperty("--p", String(self.progress));
        },
      });
      return () => st.kill();
    });
    return () => mm.revert();
  }, []);
  const item = timeline[active];
  return (
    <>
      <div ref={ref} className="relative hidden h-screen items-center md:flex">
        <div className="mx-auto grid w-[90%] max-w-6xl grid-cols-[1fr_1.4fr] items-center gap-16">
          <div className="relative pl-8">
            <div className="absolute left-0 top-0 h-full w-px bg-white/10"><div className="w-px bg-gradient-to-b from-accent to-teal" style={{ height: "calc(var(--p, 0) * 100%)" }} /></div>
            <ul className="flex flex-col gap-6">
              {timeline.map((t, i) => (
                <li key={t.year} className={`font-num transition-all duration-500 ${i === active ? "text-7xl text-white" : "text-3xl text-white/25"}`}>{t.year}</li>
              ))}
            </ul>
          </div>
          <div className="hud-brackets p-10">
            <div key={item.year} className="animate-[fadein_.6s_ease]">
              <h3 className="font-display text-2xl tracking-[0.12em]">{item.title}</h3>
              <ul className="mt-6 space-y-4">
                {item.points.map((p) => <li key={p} className="flex gap-3 text-sm text-mist/90"><span className="text-accent-2">+</span>{p}</li>)}
              </ul>
            </div>
          </div>
        </div>
      </div>
      <ul className="mx-auto flex w-[90%] flex-col gap-6 md:hidden">
        {timeline.map((t) => (
          <li key={t.year} className="hud-brackets p-6">
            <div className="font-num text-4xl">{t.year}</div>
            <h3 className="mt-3 font-display text-sm tracking-[0.12em]">{t.title}</h3>
            <ul className="mt-3 space-y-2">{t.points.map((p) => <li key={p} className="text-sm text-mist/80">+ {p}</li>)}</ul>
          </li>
        ))}
      </ul>
    </>
  );
}
