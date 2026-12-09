"use client";
import Link from "next/link";
import { useState } from "react";
import type { Service } from "@/lib/site";
import { HudPanel } from "./Hud";
import { Icon } from "./Icon";

/** Vertical tab list + detail panel. Used for services on home and offerings on service pages. */
export function ServicesTabs({ tabs }: { tabs: { key: string; title: string; accent?: string; body: string; items: string[]; href?: string; icon?: Service["icon"] }[] }) {
  const [i, setI] = useState(0);
  const t = tabs[i];
  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
      <ul className="flex flex-col gap-3" role="tablist">
        {tabs.map((tab, k) => (
          <li key={tab.key}>
            <button role="tab" aria-selected={k === i} onClick={() => setI(k)} onMouseEnter={() => setI(k)}
              className={`group flex w-full items-center justify-between rounded-md border px-4 py-3.5 text-left transition-all duration-300 ${k === i ? "border-accent/50 bg-accent/10" : "border-line bg-white/[0.02] hover:bg-white/5"}`}>
              <span className="flex items-center gap-3">
                <span className={`transition-all duration-300 ${k === i ? "w-5 text-accent-2" : "w-3 text-white/40"}`}>→</span>
                <span className="font-display text-[0.62rem] tracking-[0.18em]">{tab.title} {tab.accent}</span>
              </span>
              <span className={`transition-transform ${k === i ? "translate-x-1 text-teal" : "text-white/40"}`}>›</span>
            </button>
          </li>
        ))}
      </ul>
      <HudPanel className="min-h-[360px] rounded-sm p-7 md:p-10">
        <div key={t.key} className="animate-[fadein_.6s_ease]">
          <div className="flex items-center gap-4 border-l-2 border-accent pl-4">
            {t.icon && <Icon name={t.icon} className="h-6 w-6 text-accent-2" />}
            <h3 className="font-display text-base tracking-[0.12em] md:text-xl">{i + 1}. {t.title} <span className="text-gradient">{t.accent}</span></h3>
          </div>
          <p className="mt-5 max-w-xl text-sm leading-relaxed text-haze">{t.body}</p>
          <h4 className="mt-8 font-display text-[0.6rem] tracking-[0.2em]">What I offer</h4>
          <ul className="mt-4 grid gap-x-6 gap-y-3 sm:grid-cols-2">
            {t.items.map((it) => <li key={it} className="flex items-start gap-3 text-sm text-mist/90"><span className="text-accent-2">+</span>{it}</li>)}
          </ul>
          {t.href && <Link href={t.href} className="btn-glow mt-10 inline-block rounded-md bg-white/5 px-6 py-2.5 font-display text-[0.58rem] tracking-[0.2em] hover:bg-white/10">Explore</Link>}
        </div>
      </HudPanel>
    </div>
  );
}
