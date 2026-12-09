"use client";
import { useRef } from "react";

/** 3D tilt on hover with a light spot following the cursor. */
export function TiltCard({ children, className = "", max = 8 }: { children: React.ReactNode; className?: string; max?: number }) {
  const ref = useRef<HTMLDivElement>(null);
  const move = (e: React.MouseEvent) => {
    const el = ref.current!; const r = el.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
    el.style.transform = `perspective(900px) rotateX(${(0.5 - y) * max}deg) rotateY(${(x - 0.5) * max}deg)`;
    el.style.setProperty("--x", `${x * 100}%`); el.style.setProperty("--y", `${y * 100}%`);
  };
  return (
    <div ref={ref} onMouseMove={move} onMouseLeave={() => (ref.current!.style.transform = "")}
      className={`group relative transition-transform duration-300 ease-out will-change-transform ${className}`}>
      <div className="pointer-events-none absolute inset-0 z-10 rounded-[inherit] opacity-0 transition-opacity duration-300 group-hover:opacity-100 [background:radial-gradient(400px_circle_at_var(--x)_var(--y),rgba(255,255,255,0.08),transparent_60%)]" />
      {children}
    </div>
  );
}
