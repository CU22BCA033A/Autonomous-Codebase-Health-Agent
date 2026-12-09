import Link from "next/link";
import { LightRays } from "./LightRays";
import { HudPanel } from "./Hud";
import { ScrambleText } from "./ScrambleText";
import type { IconName } from "@/lib/site";
import { Icon } from "./Icon";

/** Inner-page hero: stage light, HUD panel with scrambled title, motto and CTA. */
export function PageHero({ title, accent, body, motto, cta = { label: "Let's talk", href: "/contact" }, icon, center = false }: {
  title: string; accent?: string; body: string; motto?: string[]; cta?: { label: string; href: string }; icon?: IconName; center?: boolean;
}) {
  return (
    <section id="intro" data-section="Introduction" className="relative flex min-h-[85vh] items-center overflow-x-clip pt-28 lg:min-h-screen">
      <LightRays />
      <div className={`relative mx-auto grid w-[90%] max-w-7xl items-center gap-10 ${icon ? "lg:grid-cols-[1.4fr_1fr]" : ""}`}>
        <HudPanel className={`rounded-sm p-8 md:p-12 ${center ? "mx-auto max-w-3xl text-center" : "max-w-3xl"}`}>
          {center && <span className="eyebrow mb-6">{title} {accent}</span>}
          <h1 className={`font-display tracking-[0.12em] ${center ? "text-lg leading-[1.7] md:text-2xl" : "text-2xl md:text-4xl"}`}>
            {center ? <ScrambleText text={body} speed={14} /> : <><ScrambleText text={title} /> {accent && <ScrambleText text={accent} className="text-gradient" delay={200} />}</>}
          </h1>
          {!center && <p className="mt-6 max-w-2xl text-sm leading-relaxed text-haze md:text-base">{body}</p>}
          {motto && <p className="mt-8 font-display text-xs tracking-[0.6em] text-mist"><ScrambleText text={motto.join(" ")} delay={400} /></p>}
          <Link href={cta.href} className="btn-glow mt-9 inline-block rounded-md bg-white/5 px-5 py-2.5 font-display text-[0.58rem] tracking-[0.2em] hover:bg-white/10"><ScrambleText text={cta.label} trigger="hover" /></Link>
        </HudPanel>
        {icon && (
          <div className="relative hidden justify-center lg:flex">
            <div className="absolute h-72 w-72 rounded-full bg-accent/20 blur-[90px]" />
            <div className="float relative grid h-64 w-64 place-items-center rounded-full border border-white/10">
              <div className="absolute inset-6 rounded-full border border-dashed border-white/10 animate-[spin_40s_linear_infinite]" />
              <Icon name={icon} className="h-28 w-28 text-mist/80" />
            </div>
          </div>
        )}
      </div>
      <div className="absolute bottom-8 left-1/2 flex -translate-x-1/2 flex-col items-center gap-2">
        <span className="font-display text-[0.5rem] tracking-[0.6em] text-mist/60">Scroll</span>
        <span className="scroll-line h-8 w-px bg-white/70" />
      </div>
    </section>
  );
}
