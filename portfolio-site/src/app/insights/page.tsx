import type { Metadata } from "next";
import { insights, projects } from "@/lib/site";
import { PageHero } from "@/components/PageHero";
import { SectionHeading } from "@/components/SectionHeading";
import { Reveal } from "@/components/Reveal";
import { ProjectCard } from "@/components/ProjectCard";
import { HudPanel } from "@/components/Hud";

export const metadata: Metadata = { title: "Insights" };

export default function Insights() {
  return (
    <>
      <PageHero title="Insights" accent="& Writing" body="Notes, essays and lessons learned from shipping real systems — practical, opinionated and grounded in execution." icon="spark" />
      <section id="blogs" data-section="Blogs" className="mx-auto w-[90%] max-w-6xl py-20">
        <SectionHeading eyebrow="My insights" accent="Blogs" title="" className="mb-14" />
        <Reveal className="grid gap-6 md:grid-cols-2">
          {insights.map((p) => (
            <article key={p.slug} id={p.slug} className="scroll-mt-28">
              <HudPanel className="h-full rounded-sm p-8">
                <span className="font-display text-[0.5rem] tracking-[0.25em] text-teal">{p.tag} · {p.read} · {new Date(p.date).toLocaleDateString("en-GB", { month: "short", year: "numeric" })}</span>
                <h2 className="mt-4 font-display text-sm leading-relaxed tracking-[0.1em]">{p.title}</h2>
                <p className="mt-4 text-sm leading-relaxed text-haze">{p.body}</p>
              </HudPanel>
            </article>
          ))}
        </Reveal>
      </section>
      <section id="case-studies" data-section="Case Studies" className="mx-auto w-[90%] max-w-7xl py-20">
        <SectionHeading eyebrow="My work so far" accent="Case" title="studies" className="mb-14" />
        <Reveal className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">{projects.slice(0, 3).map((p) => <ProjectCard key={p.slug} p={p} />)}</Reveal>
      </section>
    </>
  );
}
