import Link from "next/link";
import type { Project } from "@/lib/site";
import { TiltCard } from "./TiltCard";

/** Generated cover art: layered gradients + grid tinted by project hue (no image assets needed). */
export function ProjectCover({ p, className = "" }: { p: Project; className?: string }) {
  return (
    <div className={`relative overflow-hidden ${className}`} style={{ background: `radial-gradient(120% 90% at 80% 10%, hsl(${p.hue} 80% 55% / .55), transparent 60%), radial-gradient(90% 80% at 10% 100%, hsl(${(p.hue + 60) % 360} 80% 50% / .35), transparent 60%), #0b0b18` }}>
      <div className="dot-grid absolute inset-0 opacity-60" />
      <svg className="absolute inset-0 h-full w-full opacity-40" viewBox="0 0 400 250" preserveAspectRatio="none" aria-hidden>
        {Array.from({ length: 8 }).map((_, i) => <path key={i} d={`M0 ${200 - i * 18} C 120 ${140 - i * 10}, 260 ${240 - i * 22}, 400 ${120 - i * 12}`} fill="none" stroke="white" strokeOpacity={0.15 + i * 0.05} strokeWidth=".6" />)}
      </svg>
      <span className="absolute bottom-4 right-5 font-num text-6xl font-light text-white/10">{p.year}</span>
    </div>
  );
}

export function ProjectCard({ p }: { p: Project }) {
  return (
    <TiltCard className="h-full rounded-sm">
      <Link href={`/work/${p.slug}`} className="hud-brackets flex h-full flex-col bg-white/[0.02] p-4 transition-colors hover:bg-white/[0.05]">
        <ProjectCover p={p} className="aspect-[16/10] rounded-sm" />
        <span className="mt-5 font-display text-[0.55rem] tracking-[0.2em] text-teal">{p.category}</span>
        <h3 className="mt-2 font-display text-sm leading-relaxed tracking-[0.1em]">{p.title}</h3>
        <p className="mt-3 flex-1 text-sm leading-relaxed text-haze">{p.summary}</p>
        <span className="mt-5 flex items-center gap-2 font-display text-[0.55rem] tracking-[0.2em] text-mist/70 transition-colors group-hover:text-white">Read case study <span className="transition-transform group-hover:translate-x-1">→</span></span>
      </Link>
    </TiltCard>
  );
}
