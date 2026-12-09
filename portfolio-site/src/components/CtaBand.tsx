"use client";
import Link from "next/link";
import { useRef } from "react";
import { ScrambleText } from "./ScrambleText";
import { LogoMark } from "./Logo";

/** Closing call-to-action with a scrambling headline and a mouse-tilted 3D mark. */
export function CtaBand({ text, button = "Contact me", id = "contact-cta" }: { text: string; button?: string; id?: string }) {
  const mark = useRef<HTMLDivElement>(null);
  const onMove = (e: React.MouseEvent) => {
    const r = e.currentTarget.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
    mark.current!.style.transform = `perspective(800px) rotateY(${x * 30}deg) rotateX(${-y * 30}deg)`;
  };
  return (
    <section id={id} data-section="Contact" onMouseMove={onMove} onMouseLeave={() => (mark.current!.style.transform = "")} className="relative mx-auto flex w-[90%] max-w-7xl items-center justify-between gap-10 py-24 md:py-32">
      <div className="max-w-2xl">
        <ScrambleText as="h2" text={text} speed={22} className="font-display text-xl leading-relaxed tracking-[0.1em] md:text-3xl" />
        <Link href="/contact" className="btn-glow mt-8 inline-block rounded-md bg-white/5 px-5 py-2.5 font-display text-[0.6rem] tracking-[0.2em] transition-colors hover:bg-white/10">
          <ScrambleText text={button} trigger="hover" />
        </Link>
      </div>
      <div className="relative hidden md:block">
        <div className="absolute inset-0 rounded-full bg-accent/30 blur-[80px]" />
        <div ref={mark} className="relative transition-transform duration-300 ease-out [transform-style:preserve-3d]">
          <LogoMark className="h-56 w-56 drop-shadow-[0_0_40px_rgba(109,111,242,0.45)]" />
        </div>
      </div>
    </section>
  );
}
