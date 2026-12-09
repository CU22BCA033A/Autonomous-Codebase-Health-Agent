"use client";
import { useState } from "react";
import { projects } from "@/lib/site";
import { ProjectCard } from "./ProjectCard";

/** Filterable project grid. */
export function WorkGrid() {
  const cats = ["All", ...Array.from(new Set(projects.map((p) => p.category)))];
  const [cat, setCat] = useState("All");
  const list = cat === "All" ? projects : projects.filter((p) => p.category === cat);
  return (
    <>
      <div className="mb-10 flex flex-wrap justify-center gap-2">
        {cats.map((c) => (
          <button key={c} onClick={() => setCat(c)} className={`rounded-full border px-4 py-2 font-display text-[0.55rem] tracking-[0.18em] transition-all ${c === cat ? "border-accent bg-accent/20 text-white" : "border-line text-mist/70 hover:text-white"}`}>{c}</button>
        ))}
      </div>
      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {list.map((p) => <div key={p.slug} className="animate-[fadein_.5s_ease]"><ProjectCard p={p} /></div>)}
      </div>
    </>
  );
}
