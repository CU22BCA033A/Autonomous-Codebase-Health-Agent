"use client";
import { useEffect, useRef } from "react";

/** Dot + lagging ring cursor. Ring grows over interactive elements. Desktop only. */
export function Cursor() {
  const dot = useRef<HTMLDivElement>(null);
  const ring = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!window.matchMedia("(pointer: fine)").matches) return;
    document.body.classList.add("has-cursor");
    const pos = { x: -100, y: -100 }, r = { x: -100, y: -100 };
    let hover = false, down = false, raf = 0;
    const move = (e: PointerEvent) => {
      pos.x = e.clientX; pos.y = e.clientY;
      hover = !!(e.target as HTMLElement).closest("a,button,[data-cursor],input,textarea,select,label");
    };
    const dn = () => (down = true), up = () => (down = false);
    const loop = () => {
      r.x += (pos.x - r.x) * 0.16; r.y += (pos.y - r.y) * 0.16;
      if (dot.current) dot.current.style.transform = `translate3d(${pos.x}px,${pos.y}px,0) translate(-50%,-50%)`;
      if (ring.current) {
        const s = (hover ? 1.8 : 1) * (down ? 0.8 : 1);
        ring.current.style.transform = `translate3d(${r.x}px,${r.y}px,0) translate(-50%,-50%) scale(${s})`;
        ring.current.style.borderColor = hover ? "rgb(62 230 200 / .8)" : "rgb(255 255 255 / .35)";
      }
      raf = requestAnimationFrame(loop);
    };
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerdown", dn); window.addEventListener("pointerup", up);
    raf = requestAnimationFrame(loop);
    return () => {
      cancelAnimationFrame(raf); document.body.classList.remove("has-cursor");
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerdown", dn); window.removeEventListener("pointerup", up);
    };
  }, []);

  return (
    <>
      <div ref={ring} className="pointer-events-none fixed left-0 top-0 z-[90] hidden h-9 w-9 rounded-full border transition-[border-color] duration-300 [@media(pointer:fine)]:block" />
      <div ref={dot} className="pointer-events-none fixed left-0 top-0 z-[91] hidden h-1.5 w-1.5 rounded-full bg-teal mix-blend-difference [@media(pointer:fine)]:block" />
    </>
  );
}
