import type { Metadata } from "next";
import { PageHero } from "@/components/PageHero";
import { WorkGrid } from "@/components/WorkGrid";
import { CtaBand } from "@/components/CtaBand";

export const metadata: Metadata = { title: "Work" };

export default function Work() {
  return (
    <>
      <PageHero title="Selected" accent="Work" body="Case studies from platforms, products and transformations — each with the problem, the approach and the measurable outcome." icon="chart" />
      <section id="projects" data-section="Projects" className="mx-auto w-[90%] max-w-7xl pb-24"><WorkGrid /></section>
      <CtaBand text="Have a problem worth solving? Let's talk." />
    </>
  );
}
