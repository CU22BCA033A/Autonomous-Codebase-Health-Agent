import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { projects } from "@/lib/site";
import { ProjectCover } from "@/components/ProjectCard";
import { ScrambleText } from "@/components/ScrambleText";
import { SectionHeading } from "@/components/SectionHeading";
import { Reveal } from "@/components/Reveal";
import { CtaBand } from "@/components/CtaBand";
import { LightRays } from "@/components/LightRays";

export function generateStaticParams() { return projects.map((p) => ({ slug: p.slug })); }
export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const { slug } = await params;
  const p = projects.find((x) => x.slug === slug);
  return { title: p?.title ?? "Case study" };
}

export default async function CaseStudy({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const i = projects.findIndex((x) => x.slug === slug);
  if (i < 0) notFound();
  const p = projects[i], next = projects[(i + 1) % projects.length];
  return (
    <>
      <section id="intro" data-section="Overview" className="relative overflow-x-clip pt-36">
        <LightRays className="opacity-60" />
        <div className="relative mx-auto w-[90%] max-w-5xl">
          <Link href="/work" className="font-display text-[0.55rem] tracking-[0.2em] text-mist/60 hover:text-teal">← All work</Link>
          <span className="mt-8 block font-display text-[0.6rem] tracking-[0.25em] text-teal">{p.category}</span>
          <ScrambleText as="h1" text={p.title} speed={18} className="mt-4 block font-display text-2xl leading-snug tracking-[0.1em] md:text-4xl" />
          <dl className="mt-10 grid grid-cols-2 gap-6 border-y border-white/10 py-6 text-sm md:grid-cols-4">
            {[["Client", p.client], ["Industry", p.industry], ["Year", p.year], ["Stack", p.stack.slice(0, 3).join(", ")]].map(([k, v]) => (
              <div key={k}><dt className="font-display text-[0.5rem] tracking-[0.25em] text-haze">{k}</dt><dd className="mt-2 text-mist">{v}</dd></div>
            ))}
          </dl>
          <ProjectCover p={p} className="mt-10 aspect-[21/9] rounded-sm" />
        </div>
      </section>
      <section id="challenge" data-section="Challenge" className="mx-auto w-[90%] max-w-5xl py-20">
        <SectionHeading eyebrow="The challenge" accent="What" title="needed solving" align="left" className="mb-8" />
        <p className="max-w-3xl text-base leading-relaxed text-mist/90">{p.challenge}</p>
      </section>
      <section id="approach" data-section="Approach" className="mx-auto w-[90%] max-w-5xl py-20">
        <SectionHeading eyebrow="The approach" accent="How" title="it was done" align="left" className="mb-10" />
        <Reveal as="ul" className="grid gap-4 md:grid-cols-2">
          {p.approach.map((a, k) => <li key={a} className="hud-brackets flex gap-5 bg-white/[0.02] p-6 text-sm leading-relaxed text-mist/90"><span className="font-num text-2xl text-accent-2">0{k + 1}</span>{a}</li>)}
        </Reveal>
      </section>
      <section id="outcomes" data-section="Outcomes" className="mx-auto w-[90%] max-w-5xl py-20">
        <SectionHeading eyebrow="The outcome" accent="Measured" title="results" align="left" className="mb-10" />
        <Reveal className="grid border-l border-t border-white/10 sm:grid-cols-3">
          {p.outcomes.map((o) => <div key={o.label} className="dot-grid border-b border-r border-white/10 p-8"><div className="font-num text-5xl font-light text-gradient">{o.value}</div><div className="mt-3 font-display text-[0.55rem] tracking-[0.2em] text-mist/70">{o.label}</div></div>)}
        </Reveal>
        <div className="mt-10 flex flex-wrap gap-2">{p.stack.map((t) => <span key={t} className="rounded-full border border-line px-3 py-1 text-xs text-haze">{t}</span>)}</div>
      </section>
      <section className="mx-auto w-[90%] max-w-5xl py-10">
        <Link href={`/work/${next.slug}`} className="group flex items-center justify-between border-y border-white/10 py-10">
          <span><span className="font-display text-[0.55rem] tracking-[0.25em] text-haze">Next case study</span><span className="mt-3 block font-display text-lg tracking-[0.1em] transition-colors group-hover:text-teal md:text-2xl">{next.title}</span></span>
          <span className="text-3xl transition-transform group-hover:translate-x-2">→</span>
        </Link>
      </section>
      <CtaBand text="Want results like these? Let's talk." />
    </>
  );
}
