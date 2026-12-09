"use client";
import { useEffect, useRef, useState } from "react";
import { gsap, ScrollTrigger } from "@/lib/gsap";
import { site } from "@/lib/site";

/**
 * First-visit intro: counter 0→100, pixel tiles flicker, logo outline draws itself,
 * then the curtain splits away. Shown once per session.
 */
export function Preloader() {
  const [show, setShow] = useState(true);
  const root = useRef<HTMLDivElement>(null);
  const count = useRef<HTMLSpanElement>(null);

  useEffect(() => {
    if (sessionStorage.getItem("intro-seen") || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setShow(false); return;
    }
    window.__lenis?.stop();
    document.documentElement.style.overflow = "hidden";
    const ctx = gsap.context(() => {
      const obj = { v: 0 };
      const tl = gsap.timeline({
        onComplete: () => {
          sessionStorage.setItem("intro-seen", "1");
          document.documentElement.style.overflow = "";
          window.__lenis?.start();
          setShow(false);
          requestAnimationFrame(() => ScrollTrigger.refresh());
        },
      });
      tl.to(".pl-path", { strokeDashoffset: 0, duration: 2.2, ease: "power2.inOut", stagger: 0.25 }, 0)
        .to(obj, { v: 100, duration: 2.6, ease: "power2.inOut", onUpdate: () => { if (count.current) count.current.textContent = String(Math.round(obj.v)).padStart(2, "0"); } }, 0)
        .to(".pl-tile", { opacity: () => Math.random() * 0.5, duration: 0.15, stagger: { each: 0.02, from: "random", repeat: 3, yoyo: true } }, 0)
        .to(".pl-fill", { opacity: 1, duration: 0.5 }, 2.2)
        .to(".pl-name", { opacity: 1, letterSpacing: "0.6em", duration: 0.8, ease: "power3.out" }, 2.0)
        .to(".pl-top", { yPercent: -100, duration: 0.9, ease: "power4.inOut" }, 3.0)
        .to(".pl-bottom", { yPercent: 100, duration: 0.9, ease: "power4.inOut" }, 3.0)
        .to(".pl-center", { opacity: 0, scale: 1.15, duration: 0.6 }, 2.9);
    }, root);
    return () => { ctx.revert(); document.documentElement.style.overflow = ""; };
  }, []);

  if (!show) return null;
  const tiles = Array.from({ length: 48 });
  return (
    <div ref={root} className="pl-root fixed inset-0 z-[100]" aria-hidden>
      <div className="pl-top absolute inset-x-0 top-0 h-1/2 bg-black" />
      <div className="pl-bottom absolute inset-x-0 bottom-0 h-1/2 bg-black" />
      <div className="pointer-events-none absolute left-0 top-0 grid h-full w-[8vw] grid-cols-2 opacity-60">
        {tiles.map((_, i) => <span key={i} className="pl-tile border border-white/5 bg-accent/20 opacity-0" />)}
      </div>
      <span ref={count} className="absolute left-6 top-4 font-num text-5xl font-light tracking-wider text-white/90 md:text-7xl">00</span>
      <div className="pl-center absolute inset-0 flex flex-col items-center justify-center gap-10">
        <div className="absolute h-[40vmin] w-[40vmin] rounded-full bg-accent/15 blur-3xl" />
        <svg viewBox="0 0 64 64" className="relative h-[34vmin] w-[34vmin]">
          <defs><linearGradient id="pl-g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#b04dff" /><stop offset=".55" stopColor="#6d6ff2" /><stop offset="1" stopColor="#3ee6c8" /></linearGradient></defs>
          <path className="pl-fill" opacity="0" d="M32 3 57 17.5v29L32 61 7 46.5v-29L32 3Z" fill="url(#pl-g)" fillOpacity=".12" />
          {["M32 3 57 17.5v29L32 61 7 46.5v-29L32 3Z", "M32 16 45 23.5v17L32 48 19 40.5v-17L32 16Z", "M32 16v32M19 23.5l26 17M45 23.5l-26 17"].map((d) => (
            <path key={d} className="pl-path" d={d} fill="none" stroke="url(#pl-g)" strokeWidth=".6" pathLength={1} strokeDasharray="1" strokeDashoffset="1" />
          ))}
        </svg>
        <span className="pl-name relative font-display text-xs tracking-[0.2em] text-mist opacity-0">{site.name}</span>
      </div>
    </div>
  );
}
