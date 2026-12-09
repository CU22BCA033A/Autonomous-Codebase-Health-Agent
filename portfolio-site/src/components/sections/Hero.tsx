"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { gsap } from "@/lib/gsap";
import { site, stack } from "@/lib/site";
import { LightRays } from "../LightRays";
import { ScrambleText } from "../ScrambleText";
import { Globe } from "../Globe";
import { Marquee } from "../Marquee";

export function Hero() {
  const ref = useRef<HTMLElement>(null);
  const [w, setW] = useState(0);
  useEffect(() => {
    const id = setInterval(() => setW((x) => (x + 1) % site.introRotating.length), 3000);
    const ctx = gsap.context(() => {
      gsap.fromTo(".hero-in", { y: 30, opacity: 0 }, { y: 0, opacity: 1, clearProps: "transform,opacity", duration: 1.1, stagger: 0.12, ease: "power3.out", delay: sessionStorage.getItem("intro-seen") ? 0.1 : 3.4 });
      // parallax: globe drifts and content fades as you scroll away
      gsap.to(".hero-globe", { yPercent: 25, ease: "none", scrollTrigger: { trigger: ref.current, start: "top top", end: "bottom top", scrub: true } });
      gsap.to(".hero-copy", { opacity: 0, y: -60, ease: "none", scrollTrigger: { trigger: ref.current, start: "30% top", end: "bottom top", scrub: true } });
    }, ref);
    return () => { clearInterval(id); ctx.revert(); };
  }, []);

  return (
    <section ref={ref} id="intro" data-section="Introduction" className="relative flex min-h-screen flex-col justify-center overflow-x-clip pt-24">
      <LightRays />
      <div className="relative mx-auto grid w-[90%] max-w-7xl items-center gap-10 lg:grid-cols-[1.3fr_1fr]">
        <div className="hero-copy min-w-0">
          <span className="hero-in eyebrow">Hi, I&apos;m {site.name}</span>
          <h1 className="hero-in mt-7 font-display text-2xl leading-[1.5] tracking-[0.1em] text-accent-2 sm:text-3xl md:text-[2.6rem]">
            <span className="block text-white">{site.intro}</span>
            <ScrambleText key={w} text={site.introRotating[w]} trigger="mount" className="text-gradient" speed={35} />
          </h1>
          <p className="hero-in mt-6 max-w-lg text-sm leading-relaxed text-haze md:text-base">{site.description}</p>
          <div className="hero-in mt-9 flex flex-wrap gap-4">
            <Link href="/work" className="btn-glow rounded-md bg-white/5 px-6 py-3 font-display text-[0.6rem] tracking-[0.2em] transition-colors hover:bg-white/10"><ScrambleText text="View my work" trigger="hover" /></Link>
            <Link href="/contact" className="rounded-md border border-line px-6 py-3 font-display text-[0.6rem] tracking-[0.2em] text-mist transition-colors hover:border-white/30 hover:text-white"><ScrambleText text="Get in touch" trigger="hover" /></Link>
          </div>
        </div>
        <div className="hero-globe hero-in flex min-w-0 justify-center"><Globe size={440} /></div>
      </div>
      <div className="relative mx-auto mt-10 w-full max-w-6xl"><Marquee items={stack} /></div>
      <div className="mt-8 flex flex-col items-center gap-2">
        <span className="font-display text-[0.5rem] tracking-[0.6em] text-mist/60">Scroll</span>
        <span className="scroll-line h-8 w-px bg-white/70" />
      </div>
    </section>
  );
}
