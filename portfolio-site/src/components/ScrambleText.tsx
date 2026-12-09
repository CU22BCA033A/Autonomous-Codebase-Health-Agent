"use client";
import { useEffect, useRef } from "react";

const GLYPHS = "!<>-_\\/[]{}—=+*^?#%&$@";

type Props = {
  text: string;
  className?: string;
  as?: "span" | "h1" | "h2" | "h3" | "p" | "div";
  /** ms per character reveal */
  speed?: number;
  delay?: number;
  /** replay when it re-enters the viewport */
  replay?: boolean;
  trigger?: "view" | "hover" | "mount";
};

/**
 * Decodes text from random glyphs into the final string, left to right.
 * Runs when the element enters the viewport (or on hover / mount).
 */
export function ScrambleText({ text, className, as: Tag = "span", speed = 28, delay = 0, replay = false, trigger = "view" }: Props) {
  const ref = useRef<HTMLElement>(null);
  const raf = useRef(0);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce) { el.textContent = text; return; }

    const run = () => {
      cancelAnimationFrame(raf.current);
      const start = performance.now() + delay;
      const total = text.length * speed + 300;
      const tick = (now: number) => {
        const t = now - start;
        if (t < 0) { raf.current = requestAnimationFrame(tick); return; }
        const revealed = Math.floor((t / total) * text.length * 1.15);
        let out = "";
        for (let i = 0; i < text.length; i++) {
          const ch = text[i];
          if (ch === " " || i < revealed) out += ch;
          else if (i < revealed + 10) out += GLYPHS[(Math.random() * GLYPHS.length) | 0];
          else out += "\u00a0";
        }
        el.textContent = out;
        if (revealed < text.length) raf.current = requestAnimationFrame(tick);
        else el.textContent = text;
      };
      raf.current = requestAnimationFrame(tick);
    };

    if (trigger === "mount") { run(); return () => cancelAnimationFrame(raf.current); }
    if (trigger === "hover") {
      el.textContent = text;
      const parent = el.closest("a,button") ?? el;
      parent.addEventListener("mouseenter", run);
      return () => { parent.removeEventListener("mouseenter", run); cancelAnimationFrame(raf.current); };
    }
    el.textContent = text.replace(/\S/g, "\u00a0");
    let done = false;
    const io = new IntersectionObserver(([e]) => {
      if (e.isIntersecting && (!done || replay)) { done = true; run(); }
    }, { threshold: 0.3 });
    io.observe(el);
    return () => { io.disconnect(); cancelAnimationFrame(raf.current); };
  }, [text, speed, delay, replay, trigger]);

  return <Tag ref={ref as never} className={className} aria-label={text}>{text}</Tag>;
}
