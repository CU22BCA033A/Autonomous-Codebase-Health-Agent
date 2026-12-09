import Link from "next/link";
import { faqs, insights, projects, services, testimonials } from "@/lib/site";
import { Hero } from "@/components/sections/Hero";
import { Industries } from "@/components/sections/Industries";
import { SectionHeading } from "@/components/SectionHeading";
import { ServicesTabs } from "@/components/ServicesTabs";
import { Stats } from "@/components/Stats";
import { ProjectCard } from "@/components/ProjectCard";
import { Carousel } from "@/components/Carousel";
import { Faq } from "@/components/Faq";
import { CtaBand } from "@/components/CtaBand";
import { Reveal } from "@/components/Reveal";
import { HudPanel } from "@/components/Hud";

export default function Home() {
  return (
    <>
      <Hero />

      <section id="services" data-section="Services" className="mx-auto w-[90%] max-w-7xl py-24 md:py-32">
        <SectionHeading eyebrow="What I do" accent="Capabilities" title="that drive impact" className="mb-14" />
        <ServicesTabs tabs={services.map((s) => ({ key: s.slug, title: s.title, accent: s.accent, body: s.summary, items: s.offerings.flatMap((o) => o.items).slice(0, 6), href: `/services/${s.slug}`, icon: s.icon }))} />
      </section>

      <section id="industries" data-section="Industries" className="mx-auto w-[90%] max-w-7xl py-20">
        <SectionHeading eyebrow="Industries served" accent="Trusted" title="across domains" />
        <Industries />
      </section>

      <section id="impact" data-section="Impact" className="mx-auto w-[90%] max-w-6xl py-24">
        <SectionHeading eyebrow="Proven impact" accent="Numbers" title="that speak" className="mb-14" />
        <Stats />
      </section>

      <section id="work" data-section="Selected Work" className="mx-auto w-[90%] max-w-7xl py-24">
        <div className="mb-14 flex flex-wrap items-end justify-between gap-6">
          <SectionHeading eyebrow="Selected work" accent="Case" title="studies" align="left" />
          <Link href="/work" className="font-display text-[0.58rem] tracking-[0.2em] text-mist/70 hover:text-teal">All projects →</Link>
        </div>
        <Reveal className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {projects.slice(0, 3).map((p) => <ProjectCard key={p.slug} p={p} />)}
        </Reveal>
      </section>

      <section id="testimonials" data-section="Testimonials" className="mx-auto w-[90%] max-w-7xl py-24">
        <SectionHeading eyebrow="Kind words" accent="What clients" title="say" className="mb-14" />
        <Carousel>
          {testimonials.map((t, i) => (
            <HudPanel key={i} className="flex h-full flex-col justify-between gap-8 rounded-sm p-7">
              <p className="text-sm leading-relaxed text-mist/90">“{t.quote}”</p>
              <div><div className="font-display text-[0.62rem] tracking-[0.18em]">{t.name}</div><div className="mt-1 text-xs text-haze">{t.role}</div></div>
            </HudPanel>
          ))}
        </Carousel>
      </section>

      <section id="insights" data-section="Insights" className="mx-auto w-[90%] max-w-7xl py-24">
        <SectionHeading eyebrow="Writing" accent="Latest" title="insights" className="mb-14" />
        <Reveal className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
          {insights.map((p) => (
            <Link key={p.slug} href={`/insights#${p.slug}`} className="hud-brackets group flex flex-col gap-4 bg-white/[0.02] p-6 transition-colors hover:bg-white/[0.05]">
              <span className="font-display text-[0.5rem] tracking-[0.25em] text-teal">{p.tag} · {p.read}</span>
              <h3 className="text-sm leading-relaxed text-mist group-hover:text-white">{p.title}</h3>
              <span className="mt-auto text-xs text-haze">{new Date(p.date).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" })}</span>
            </Link>
          ))}
        </Reveal>
      </section>

      <section id="faqs" data-section="FAQs" className="mx-auto w-[90%] max-w-3xl py-24">
        <SectionHeading eyebrow="FAQ's" accent="Frequently" title="asked questions" className="mb-12" />
        <Faq items={faqs} />
      </section>

      <CtaBand text="Engineering that earns trust through delivery, not decks." />
    </>
  );
}
