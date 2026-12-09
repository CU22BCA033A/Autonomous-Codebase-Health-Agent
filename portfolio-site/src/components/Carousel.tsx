"use client";
import { useEffect, useRef, useState } from "react";

/** Snap-scrolling carousel with arrow controls, drag-to-scroll and autoplay. */
export function Carousel({ children, autoplay = 5000 }: { children: React.ReactNode[]; autoplay?: number }) {
  const track = useRef<HTMLDivElement>(null);
  const [paused, setPaused] = useState(false);
  const step = (dir: number) => {
    const t = track.current!; const card = t.firstElementChild as HTMLElement | null;
    const w = (card?.offsetWidth ?? 300) + 24;
    const atEnd = t.scrollLeft + t.clientWidth >= t.scrollWidth - 8;
    t.scrollTo({ left: dir > 0 && atEnd ? 0 : t.scrollLeft + dir * w, behavior: "smooth" });
  };
  useEffect(() => {
    if (!autoplay || paused) return;
    const id = setInterval(() => step(1), autoplay);
    return () => clearInterval(id);
  }, [autoplay, paused]);
  // drag
  useEffect(() => {
    const t = track.current!; let down = false, sx = 0, sl = 0;
    const d = (e: PointerEvent) => { if (e.pointerType !== "mouse") return; down = true; sx = e.clientX; sl = t.scrollLeft; t.style.scrollSnapType = "none"; };
    const m = (e: PointerEvent) => { if (down) t.scrollLeft = sl - (e.clientX - sx); };
    const u = () => { down = false; t.style.scrollSnapType = ""; };
    t.addEventListener("pointerdown", d); addEventListener("pointermove", m); addEventListener("pointerup", u);
    return () => { t.removeEventListener("pointerdown", d); removeEventListener("pointermove", m); removeEventListener("pointerup", u); };
  }, []);
  return (
    <div className="relative" onMouseEnter={() => setPaused(true)} onMouseLeave={() => setPaused(false)}>
      <div ref={track} data-lenis-prevent className="flex snap-x snap-mandatory gap-6 overflow-x-auto pb-4 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
        {children.map((c, i) => <div key={i} className="w-[85%] shrink-0 snap-start sm:w-[45%] lg:w-[31%]">{c}</div>)}
      </div>
      <div className="mt-6 flex justify-center gap-3">
        {[-1, 1].map((d) => (
          <button key={d} onClick={() => step(d)} aria-label={d < 0 ? "Previous" : "Next"} className="grid h-10 w-10 place-items-center rounded-full border border-line transition-colors hover:border-accent hover:text-teal">{d < 0 ? "‹" : "›"}</button>
        ))}
      </div>
    </div>
  );
}
