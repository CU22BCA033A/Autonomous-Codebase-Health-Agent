import type { Metadata } from "next";
import { site, values } from "@/lib/site";
import { PageHero } from "@/components/PageHero";
import { SectionHeading } from "@/components/SectionHeading";
import { Timeline } from "@/components/Timeline";
import { Stats } from "@/components/Stats";
import { CtaBand } from "@/components/CtaBand";
import { Reveal } from "@/components/Reveal";
import { Icon } from "@/components/Icon";
import { HudPanel } from "@/components/Hud";
import { ScrambleText } from "@/components/ScrambleText";
import { Marquee } from "@/components/Marquee";
import { stack } from "@/lib/site";

export const metadata: Metadata = { title: "About" };

export default function About() {
  return (
    <>
      <PageHero center title="Engineered." accent="Delivered." body={`${site.name} — an engineering-led builder delivering real outcomes across product, platform, data and security.`} />

      <section id="story" data-section="My Story" className="mx-auto w-[90%] max-w-7xl py-24">
        <SectionHeading eyebrow="My story" accent="Why" title="I build" className="mb-14" />
        <Reveal className="grid gap-6 lg:grid-cols-[1fr_auto_1fr]">
          <HudPanel className="rounded-sm p-8">
            <Icon name="layers" className="h-10 w-10 text-accent-2" />
            <h3 className="mt-6 font-display text-lg tracking-[0.12em]">The usual way</h3>
            <ul className="mt-5 space-y-4 text-sm leading-relaxed text-haze">
              <li className="flex gap-3"><span className="text-accent-2">+</span>Strategy in one room, engineering in another, and outcomes lost in the hand-off.</li>
              <li className="flex gap-3"><span className="text-accent-2">+</span>Slide decks that describe systems nobody has actually built.</li>
            </ul>
          </HudPanel>
          <div className="hidden items-center justify-center px-6 lg:flex">
            <div className="flex gap-1 font-display text-3xl text-accent-2">{[0, 1, 2, 3, 4].map((i) => <span key={i} style={{ animation: `chevron 1.6s ${i * 0.15}s ease-in-out infinite` }}>›</span>)}</div>
          </div>
          <HudPanel className="rounded-sm bg-accent/[0.06] p-8">
            <Icon name="rocket" className="h-10 w-10 text-teal" />
            <h3 className="mt-6 font-display text-lg tracking-[0.12em]">My way</h3>
            <ul className="mt-5 space-y-4 text-sm leading-relaxed text-mist/90">
              <li className="flex gap-3"><span className="text-teal">+</span>Advice and execution together — I design it, build it and stay accountable for it.</li>
              <li className="flex gap-3"><span className="text-teal">+</span>Multidisciplinary by default: product, platform, data and security in one conversation.</li>
              <li className="flex gap-3"><span className="text-teal">+</span>Measured outcomes and honest reporting at every milestone.</li>
            </ul>
          </HudPanel>
        </Reveal>
      </section>

      <section id="ethos" data-section="My Ethos" className="mx-auto w-[90%] max-w-6xl py-24">
        <SectionHeading eyebrow="My ethos" accent="What" title="I believe" className="mb-14" />
        <Reveal className="grid border-l border-t border-white/10 md:grid-cols-2">
          {values.map((v) => (
            <div key={v.title} className="dot-grid group border-b border-r border-white/10 p-8 transition-colors hover:bg-accent/[0.06]">
              <Icon name={v.icon} className="h-9 w-9 text-mist transition-colors group-hover:text-teal" />
              <h3 className="mt-10 font-display text-xs leading-relaxed tracking-[0.15em] text-accent-2">{v.title}</h3>
              <p className="mt-3 text-sm leading-relaxed text-haze">{v.body}</p>
            </div>
          ))}
        </Reveal>
      </section>

      <section id="numbers" data-section="Numbers" className="mx-auto w-[90%] max-w-6xl py-24">
        <SectionHeading eyebrow="By the numbers" accent="Track" title="record" className="mb-14" />
        <Stats />
      </section>

      <section id="motto" data-section="Motto" className="relative mx-auto w-[90%] max-w-5xl py-28 text-center">
        <div className="hud-brackets px-6 py-16">
          <ScrambleText as="h2" text="Built by doing the work — and continuing to do it." speed={22} className="font-display text-lg leading-relaxed tracking-[0.12em] md:text-2xl" />
        </div>
      </section>

      <section id="journey" data-section="My Journey" className="py-16">
        <SectionHeading eyebrow="My journey" accent="From" title="then to now" className="mb-6" />
        <Timeline />
      </section>

      <section id="stack" data-section="Toolbox" className="mx-auto max-w-6xl py-20">
        <SectionHeading eyebrow="Toolbox" accent="Tools" title="I trust" className="mb-8" />
        <Marquee items={stack} />
        <Marquee items={[...stack].reverse()} reverse speed={50} />
      </section>

      <CtaBand text="Delivery earns trust. Not sales pitches." />
    </>
  );
}
