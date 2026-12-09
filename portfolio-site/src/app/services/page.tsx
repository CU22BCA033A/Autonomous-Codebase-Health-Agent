import type { Metadata } from "next";
import Link from "next/link";
import { services } from "@/lib/site";
import { PageHero } from "@/components/PageHero";
import { Reveal } from "@/components/Reveal";
import { Icon } from "@/components/Icon";
import { TiltCard } from "@/components/TiltCard";
import { CtaBand } from "@/components/CtaBand";

export const metadata: Metadata = { title: "Services" };

export default function Services() {
  return (
    <>
      <PageHero title="Services" accent="& Practices" body="Four practices, one engineering mindset. Pick a starting point — most engagements end up touching more than one." icon="layers" />
      <section id="practices" data-section="Practices" className="mx-auto w-[90%] max-w-7xl pb-24">
        <Reveal className="grid gap-6 md:grid-cols-2">
          {services.map((s, i) => (
            <TiltCard key={s.slug} className="rounded-sm">
              <Link href={`/services/${s.slug}`} className="hud-brackets flex h-full flex-col gap-5 bg-white/[0.02] p-8 transition-colors hover:bg-white/[0.05]">
                <div className="flex items-center justify-between"><Icon name={s.icon} className="h-10 w-10 text-accent-2" /><span className="font-num text-4xl text-white/10">0{i + 1}</span></div>
                <h2 className="font-display text-lg tracking-[0.12em]">{s.title} <span className="text-gradient">{s.accent}</span></h2>
                <p className="text-sm leading-relaxed text-haze">{s.summary}</p>
                <span className="mt-auto font-display text-[0.55rem] tracking-[0.2em] text-mist/70">Explore →</span>
              </Link>
            </TiltCard>
          ))}
        </Reveal>
      </section>
      <CtaBand text="Not sure where to start? Let's map it out together." />
    </>
  );
}
