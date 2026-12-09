"use client";
import Link from "next/link";
import { useRef } from "react";
import { nav, services, site } from "@/lib/site";
import { LogoMark } from "./Logo";

export function Footer() {
  const word = useRef<HTMLDivElement>(null);
  // spotlight that follows the mouse across the giant wordmark
  const onMove = (e: React.MouseEvent) => {
    const r = word.current!.getBoundingClientRect();
    word.current!.style.setProperty("--mx", `${e.clientX - r.left}px`);
    word.current!.style.setProperty("--my", `${e.clientY - r.top}px`);
  };
  return (
    <footer className="relative overflow-hidden bg-[linear-gradient(160deg,#1b2033_0%,#2b3550_45%,#3b2a55_100%)]">
      <div className="pointer-events-none absolute inset-0 opacity-50">
        {[[8,12],[92,10],[4,70],[96,64],[50,4],[30,90],[75,85]].map(([x, y], i) => (
          <span key={i} className="absolute h-1 w-1 bg-white" style={{ left: `${x}%`, top: `${y}%`, animation: `twinkle ${2 + i * 0.4}s ease-in-out infinite` }} />
        ))}
      </div>
      <div className="relative mx-auto grid max-w-7xl gap-12 px-6 pb-10 pt-20 md:grid-cols-5 md:px-10">
        <div>
          <h4 className="font-display text-[0.62rem] tracking-[0.2em]">Quick Links</h4>
          <ul className="mt-5 space-y-3 text-sm text-mist/80">
            {[{ label: "Home", href: "/" }, ...nav, { label: "Contact", href: "/contact" }].map((n) => <li key={n.href}><Link className="transition-colors hover:text-teal" href={n.href}>{n.label}</Link></li>)}
          </ul>
        </div>
        <div>
          <h4 className="font-display text-[0.62rem] tracking-[0.2em]">Services</h4>
          <ul className="mt-5 space-y-3 text-sm text-mist/80">
            {services.map((s) => <li key={s.slug}><Link className="transition-colors hover:text-teal" href={`/services/${s.slug}`}>{s.title} {s.accent}</Link></li>)}
          </ul>
        </div>
        <div>
          <h4 className="font-display text-[0.62rem] tracking-[0.2em]">Contact</h4>
          <ul className="mt-5 space-y-3 text-sm text-mist/80">
            <li><a className="hover:text-teal" href={`mailto:${site.email}`}>{site.email}</a></li>
            <li>{site.phone}</li>
            <li>{site.location}</li>
          </ul>
        </div>
        <div>
          <h4 className="font-display text-[0.62rem] tracking-[0.2em]">Elsewhere</h4>
          <ul className="mt-5 space-y-3 text-sm text-mist/80">
            {site.socials.map((s) => <li key={s.label}><a className="hover:text-teal" href={s.href} target="_blank" rel="noreferrer">{s.label} ↗</a></li>)}
          </ul>
        </div>
        <div className="flex flex-col items-center gap-4 text-center">
          <LogoMark className="h-12 w-12" />
          <p className="font-display text-[0.6rem] leading-relaxed tracking-[0.2em]">{site.role}</p>
          <Link href="/contact" className="btn-glow rounded-md bg-white/5 px-4 py-2 font-display text-[0.55rem] tracking-[0.2em]">Start a project</Link>
        </div>
      </div>
      <div ref={word} onMouseMove={onMove} className="relative select-none px-4 [--mx:-999px] [--my:-999px]">
        <div className="outline-text whitespace-nowrap text-center font-display text-[9vw] leading-none tracking-[0.04em]">{site.name}</div>
        <div className="pointer-events-none absolute inset-0 whitespace-nowrap px-4 text-center font-display text-[9vw] leading-none tracking-[0.04em] text-white/80 [mask-image:radial-gradient(220px_circle_at_var(--mx)_var(--my),#000,transparent)]">{site.name}</div>
      </div>
      <div className="relative mx-auto flex max-w-7xl flex-wrap items-center justify-center gap-4 px-6 py-8 text-xs text-mist/60">
        <span>© {new Date().getFullYear()} {site.name}. All rights reserved.</span><span>|</span>
        <span>Built with Next.js, GSAP & WebGL</span>
      </div>
    </footer>
  );
}
