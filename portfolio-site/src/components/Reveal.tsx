"use client";
import { useEffect, useRef } from "react";
import { gsap } from "@/lib/gsap";

/** Fades/slides direct children in, staggered, when scrolled into view. */
export function Reveal({ children, className, y = 40, stagger = 0.08, delay = 0, as: Tag = "div" }: {
  children: React.ReactNode; className?: string; y?: number; stagger?: number; delay?: number; as?: "div" | "ul" | "section";
}) {
  const ref = useRef<HTMLElement>(null);
  useEffect(() => {
    const el = ref.current;
    if (!el || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const ctx = gsap.context(() => {
      // fromTo with explicit end values: never re-reads (possibly mid-transition) computed styles on refresh
      gsap.fromTo(el.children, { y, opacity: 0, filter: "blur(6px)" }, {
        y: 0, opacity: 1, filter: "blur(0px)", clearProps: "filter,transform,opacity", duration: 1, ease: "power3.out", stagger, delay,
        scrollTrigger: { trigger: el, start: "top 85%", once: true },
      });
    }, el);
    return () => ctx.revert();
  }, [y, stagger, delay]);
  return <Tag ref={ref as never} className={className}>{children}</Tag>;
}
