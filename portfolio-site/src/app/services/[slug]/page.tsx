import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { projects, services } from "@/lib/site";
import { PageHero } from "@/components/PageHero";
import { SectionHeading } from "@/components/SectionHeading";
import { ServicesTabs } from "@/components/ServicesTabs";
import { ProjectCard } from "@/components/ProjectCard";
import { Faq } from "@/components/Faq";
import { CtaBand } from "@/components/CtaBand";
import { Reveal } from "@/components/Reveal";

export function generateStaticParams() { return services.map((s) => ({ slug: s.slug })); }

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const { slug } = await params;
  const s = services.find((x) => x.slug === slug);
  return { title: s ? `${s.title} ${s.accent}` : "Service" };
}

export default async function ServicePage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const s = services.find((x) => x.slug === slug);
  if (!s) notFound();
  const related = projects.filter((p) => p.category.toLowerCase().includes(s.accent.toLowerCase()) || p.category.toLowerCase().includes(s.title.toLowerCase().replace("&", "").trim()));
  const work = related.length ? related : projects.slice(0, 2);
  return (
    <>
      <PageHero title={s.title} accent={s.accent} body={s.summary} motto={s.motto} icon={s.icon} cta={{ label: "Speak to me", href: "/contact" }} />

      <section id="offerings" data-section="Offerings" className="mx-auto w-[90%] max-w-7xl py-24">
        <SectionHeading eyebrow="Offerings" accent="How" title="I can help" className="mb-14" />
        <ServicesTabs tabs={s.offerings.map((o) => ({ key: o.title, title: o.title, body: o.body, items: o.items }))} />
      </section>

      <section id="difference" data-section="Difference" className="mx-auto w-[90%] max-w-6xl py-24">
        <SectionHeading eyebrow="What sets me apart" accent="The" title="difference" className="mb-14" />
        <Reveal className="grid gap-px overflow-hidden border border-white/10 bg-white/10 sm:grid-cols-2 lg:grid-cols-4">
          {s.difference.map((d, i) => (
            <div key={d} className="dot-grid flex min-h-52 flex-col justify-between bg-ink p-7 transition-colors hover:bg-accent/[0.08]">
              <span className="font-num text-3xl text-white/20">0{i + 1}</span>
              <p className="text-sm leading-relaxed text-mist/90">{d}</p>
            </div>
          ))}
        </Reveal>
      </section>

      <section id="case-studies" data-section="Case Studies" className="mx-auto w-[90%] max-w-7xl py-24">
        <SectionHeading eyebrow="My work so far" accent="Case" title="studies" className="mb-14" />
        <Reveal className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">{work.map((p) => <ProjectCard key={p.slug} p={p} />)}</Reveal>
      </section>

      <section id="faqs" data-section="FAQs" className="mx-auto w-[90%] max-w-3xl py-24">
        <SectionHeading eyebrow="FAQ's" accent="Frequently" title="asked questions" className="mb-12" />
        <Faq items={s.faqs} />
      </section>

      <CtaBand text={`${s.motto.join(" ")} Let's build yours.`} />
    </>
  );
}
