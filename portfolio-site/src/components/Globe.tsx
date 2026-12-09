"use client";
import { useEffect, useRef } from "react";

/** Rotating wireframe sphere with a tilted orbit ring and satellites (canvas 2D). */
export function Globe({ size = 420 }: { size?: number }) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const c = ref.current!; const ctx = c.getContext("2d")!;
    const dpr = Math.min(devicePixelRatio, 2);
    c.width = c.height = size * dpr; ctx.scale(dpr, dpr);
    const R = size * 0.2, cx = size / 2, cy = size * 0.42;
    const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
    let raf = 0;
    const draw = (t: number) => {
      const rot = reduce ? 0.6 : t * 0.00025;
      ctx.clearRect(0, 0, size, size);
      // glow
      const g = ctx.createRadialGradient(cx, cy, R * 0.2, cx, cy, R * 1.3);
      g.addColorStop(0, "rgba(140,130,255,0.55)"); g.addColorStop(0.7, "rgba(90,80,220,0.25)"); g.addColorStop(1, "rgba(90,80,220,0)");
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, R * 1.3, 0, 7); ctx.fill();
      ctx.lineWidth = 0.7;
      // latitudes
      for (let i = -4; i <= 4; i++) {
        const lat = (i / 5) * (Math.PI / 2), r = R * Math.cos(lat), y = cy + R * Math.sin(lat);
        ctx.strokeStyle = "rgba(200,205,255,0.35)"; ctx.beginPath(); ctx.ellipse(cx, y, r, r * 0.18, 0, 0, Math.PI * 2); ctx.stroke();
      }
      // longitudes
      for (let i = 0; i < 9; i++) {
        const a = rot + (i / 9) * Math.PI, rx = Math.abs(R * Math.cos(a));
        ctx.strokeStyle = `rgba(200,205,255,${0.15 + 0.3 * Math.abs(Math.sin(a))})`;
        ctx.beginPath(); ctx.ellipse(cx, cy, rx, R, 0, 0, Math.PI * 2); ctx.stroke();
      }
      // orbit rings
      for (const [k, op] of [[2.2, 0.25], [2.9, 0.12]] as const) {
        ctx.strokeStyle = `rgba(200,210,255,${op})`;
        ctx.beginPath(); ctx.ellipse(cx, cy + R * 0.9, R * k, R * k * 0.28, 0, 0, Math.PI * 2); ctx.stroke();
      }
      // satellites
      for (let i = 0; i < 3; i++) {
        const a = rot * (3 + i) + i * 2.1, k = 2.2 + (i % 2) * 0.7;
        const x = cx + Math.cos(a) * R * k, y = cy + R * 0.9 + Math.sin(a) * R * k * 0.28;
        ctx.fillStyle = "rgba(230,235,255,0.9)"; ctx.beginPath(); ctx.ellipse(x, y, 3, 1.6, 0.3, 0, 7); ctx.fill();
      }
      if (!reduce) raf = requestAnimationFrame(draw);
    };
    raf = requestAnimationFrame(draw);
    return () => cancelAnimationFrame(raf);
  }, [size]);
  return <canvas ref={ref} style={{ width: `min(${size}px, 100%)`, aspectRatio: "1 / 1" }} className="block" aria-hidden />;
}
