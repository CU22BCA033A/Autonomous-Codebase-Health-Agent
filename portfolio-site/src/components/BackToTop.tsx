"use client";
import { useEffect, useRef, useState } from "react";
import { LogoMark } from "./Logo";

/** Floating round button with a scroll-progress ring. Scrolls to top. */
export function BackToTop() {
  const circle = useRef<SVGCircleElement>(null);
  const [vis, setVis] = useState(false);
  useEffect(() => {
    const on = () => {
      const max = document.documentElement.scrollHeight - innerHeight;
      const p = max > 0 ? scrollY / max : 0;
      circle.current?.style.setProperty("stroke-dashoffset", String(1 - p));
      setVis(scrollY > 300);
    };
    on(); addEventListener("scroll", on, { passive: true });
    return () => removeEventListener("scroll", on);
  }, []);
  return (
    <button
      onClick={() => (window.__lenis ? window.__lenis.scrollTo(0) : scrollTo({ top: 0, behavior: "smooth" }))}
      className={`fixed bottom-6 right-6 z-40 grid h-12 w-12 place-items-center rounded-full border border-line bg-ink/70 backdrop-blur transition-all duration-500 hover:scale-110 ${vis ? "opacity-100" : "pointer-events-none translate-y-4 opacity-0"}`}
      aria-label="Back to top"
    >
      <svg className="absolute inset-0 -rotate-90" viewBox="0 0 48 48"><circle ref={circle} cx="24" cy="24" r="22.5" fill="none" stroke="url(#btt)" strokeWidth="1.5" pathLength={1} strokeDasharray="1" strokeDashoffset="1" />
        <defs><linearGradient id="btt"><stop offset="0" stopColor="#6d6ff2" /><stop offset="1" stopColor="#3ee6c8" /></linearGradient></defs></svg>
      <LogoMark className="h-5 w-5" filled={false} />
    </button>
  );
}
