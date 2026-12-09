"use client";
import { useEffect, useRef } from "react";

/** Fixed ambient layer: slow drifting colour glows plus a twinkling star field. */
export function Background() {
  const canvas = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const c = canvas.current!; const ctx = c.getContext("2d")!;
    let w = 0, h = 0, raf = 0;
    const stars = Array.from({ length: 90 }, () => ({ x: Math.random(), y: Math.random(), r: Math.random() * 1.1 + 0.2, p: Math.random() * Math.PI * 2, s: 0.4 + Math.random() }));
    const resize = () => { w = c.width = innerWidth * devicePixelRatio; h = c.height = innerHeight * devicePixelRatio; };
    resize(); addEventListener("resize", resize);
    const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const draw = (t: number) => {
      ctx.clearRect(0, 0, w, h);
      for (const s of stars) {
        const a = reduce ? 0.5 : 0.25 + 0.75 * Math.abs(Math.sin(t * 0.0006 * s.s + s.p));
        ctx.fillStyle = `rgba(210,220,255,${a * 0.7})`;
        ctx.beginPath(); ctx.arc(s.x * w, s.y * h, s.r * devicePixelRatio, 0, 7); ctx.fill();
      }
      if (!reduce) raf = requestAnimationFrame(draw);
    };
    raf = requestAnimationFrame(draw);
    return () => { cancelAnimationFrame(raf); removeEventListener("resize", resize); };
  }, []);
  return (
    <div className="pointer-events-none fixed inset-0 -z-10 overflow-hidden" aria-hidden>
      <div className="absolute -left-[20vw] top-[30vh] h-[60vh] w-[60vw] rounded-full bg-accent/10 blur-[120px] float" />
      <div className="absolute -right-[15vw] top-[60vh] h-[50vh] w-[50vw] rounded-full bg-violet/10 blur-[140px] float [animation-delay:-3s]" />
      <canvas ref={canvas} className="absolute inset-0 h-full w-full" />
      <div className="absolute inset-y-0 left-6 hidden w-px bg-gradient-to-b from-transparent via-white/5 to-transparent md:block" />
      <div className="absolute inset-y-0 right-6 hidden w-px bg-gradient-to-b from-transparent via-white/5 to-transparent md:block" />
    </div>
  );
}
