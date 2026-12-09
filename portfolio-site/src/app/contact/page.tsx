import type { Metadata } from "next";
import { site } from "@/lib/site";
import { LightRays } from "@/components/LightRays";
import { ScrambleText } from "@/components/ScrambleText";
import { ContactForm } from "@/components/ContactForm";
import { HudPanel } from "@/components/Hud";
import { Globe } from "@/components/Globe";

export const metadata: Metadata = { title: "Contact" };

export default function Contact() {
  const rows = [
    { k: "Email me at", v: site.email, href: `mailto:${site.email}` },
    { k: "Call", v: site.phone, href: `tel:${site.phone.replace(/\s/g, "")}` },
    { k: "Based in", v: site.location },
  ];
  return (
    <section id="intro" data-section="Get In Touch" className="relative overflow-x-clip pb-24 pt-36">
      <LightRays />
      <div className="relative mx-auto grid w-[90%] max-w-7xl gap-12 lg:grid-cols-[1fr_1.2fr]">
        <div>
          <span className="eyebrow">Get in touch</span>
          <ScrambleText as="h1" text="Let's build something remarkable." speed={22} className="mt-6 block font-display text-2xl leading-snug tracking-[0.1em] md:text-4xl" />
          <ul className="mt-12 space-y-8">
            {rows.map((r) => (
              <li key={r.k}><span className="font-display text-[0.55rem] tracking-[0.25em] text-haze">{r.k}</span>
                {r.href ? <a href={r.href} className="mt-2 block text-lg text-mist transition-colors hover:text-teal">{r.v}</a> : <p className="mt-2 text-lg text-mist">{r.v}</p>}</li>
            ))}
            <li><span className="font-display text-[0.55rem] tracking-[0.25em] text-haze">Socials</span>
              <div className="mt-3 flex gap-3">{site.socials.map((s) => <a key={s.label} href={s.href} target="_blank" rel="noreferrer" className="rounded-md border border-line px-3 py-2 text-xs text-mist transition-colors hover:border-accent hover:text-white">{s.label}</a>)}</div></li>
          </ul>
          <div className="mt-6 hidden opacity-70 lg:block"><Globe size={300} /></div>
        </div>
        <HudPanel className="self-start rounded-sm p-8 md:p-10">
          <h2 className="mb-8 font-display text-sm tracking-[0.15em]">Send a message</h2>
          <ContactForm />
        </HudPanel>
      </div>
    </section>
  );
}
