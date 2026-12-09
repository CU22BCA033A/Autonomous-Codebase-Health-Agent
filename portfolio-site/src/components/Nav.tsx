"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { nav, services } from "@/lib/site";
import { Logo } from "./Logo";
import { Icon } from "./Icon";
import { ScrambleText } from "./ScrambleText";

export function Nav() {
  const pathname = usePathname();
  const [scrolled, setScrolled] = useState(false);
  const [hidden, setHidden] = useState(false);
  const [open, setOpen] = useState(false);
  const [drop, setDrop] = useState(false);

  useEffect(() => {
    let last = 0;
    const on = () => {
      const y = window.scrollY;
      setScrolled(y > 30);
      setHidden(y > 400 && y > last + 4);
      if (y < last - 4) setHidden(false);
      last = y;
    };
    on(); window.addEventListener("scroll", on, { passive: true });
    return () => window.removeEventListener("scroll", on);
  }, []);
  useEffect(() => { setOpen(false); setDrop(false); }, [pathname]);

  const isActive = (href: string) => (href === "/" ? pathname === "/" : pathname.startsWith(href));

  return (
    <header className={`fixed inset-x-0 top-0 z-50 transition-transform duration-500 ${hidden && !open ? "-translate-y-full" : ""}`}>
      <nav className={`mx-auto flex items-center justify-between px-5 py-3.5 transition-all duration-500 md:px-10 ${scrolled ? "bg-ink/70 backdrop-blur-xl border-b border-line" : ""}`}>
        <Link href="/" aria-label="Home"><Logo /></Link>

        <ul className="hidden items-center gap-9 lg:flex">
          {nav.map((n) => (
            <li key={n.href} className="relative" onMouseEnter={() => n.children && setDrop(true)} onMouseLeave={() => n.children && setDrop(false)}>
              <Link href={n.href} className={`group flex items-center gap-1 font-display text-[0.62rem] tracking-[0.2em] transition-colors ${isActive(n.href) ? "text-white" : "text-mist/70 hover:text-white"}`}>
                <ScrambleText text={n.label} trigger="hover" speed={20} />
                {n.children && <svg className={`h-3 w-3 transition-transform ${drop ? "rotate-180" : ""}`} viewBox="0 0 12 12" fill="none" stroke="currentColor"><path d="m3 4.5 3 3 3-3" /></svg>}
                <span className={`absolute -bottom-2 left-0 h-px bg-gradient-to-r from-accent to-teal transition-all duration-500 ${isActive(n.href) ? "w-full" : "w-0 group-hover:w-full"}`} />
              </Link>
              {n.children && (
                <div className={`absolute left-1/2 top-full w-[540px] -translate-x-1/2 pt-5 transition-all duration-300 ${drop ? "visible translate-y-0 opacity-100" : "invisible -translate-y-2 opacity-0"}`}>
                  <div className="glass grid grid-cols-2 gap-2 rounded-xl bg-ink/90 p-3">
                    {services.map((s) => (
                      <Link key={s.slug} href={`/services/${s.slug}`} className="group/i flex items-start gap-3 rounded-lg p-3 transition-colors hover:bg-white/5">
                        <span className="mt-0.5 rounded-md border border-line p-2 text-accent-2 transition-colors group-hover/i:text-teal"><Icon name={s.icon} className="h-5 w-5" /></span>
                        <span>
                          <span className="block font-display text-[0.6rem] tracking-[0.18em]">{s.title} {s.accent}</span>
                          <span className="mt-1 block text-xs leading-relaxed text-haze line-clamp-2">{s.summary}</span>
                        </span>
                      </Link>
                    ))}
                  </div>
                </div>
              )}
            </li>
          ))}
          <li>
            <button onClick={() => window.dispatchEvent(new Event("open-palette"))} className="flex h-7 items-center gap-2 rounded-md border border-line px-2 text-[0.6rem] text-haze transition-colors hover:text-white" aria-label="Open command palette">
              <svg viewBox="0 0 16 16" className="h-3 w-3" fill="none" stroke="currentColor"><circle cx="7" cy="7" r="4.5" /><path d="m10.5 10.5 3 3" /></svg>
              <kbd className="font-sans">⌘K</kbd>
            </button>
          </li>
        </ul>

        <div className="flex items-center gap-3">
          <Link href="/contact" className="btn-glow hidden rounded-md bg-white/[0.04] px-4 py-2 font-display text-[0.58rem] tracking-[0.2em] transition-colors hover:bg-white/10 sm:block">
            <ScrambleText text="Contact" trigger="hover" />
          </Link>
          <button onClick={() => setOpen((o) => !o)} className="relative h-9 w-9 lg:hidden" aria-label="Toggle menu" aria-expanded={open}>
            <span className={`absolute left-2 right-2 top-3 h-px bg-white transition-transform ${open ? "translate-y-[5px] rotate-45" : ""}`} />
            <span className={`absolute left-2 right-2 top-[23px] h-px bg-white transition-transform ${open ? "-translate-y-[6px] -rotate-45" : ""}`} />
          </button>
        </div>
      </nav>

      {/* mobile sheet */}
      <div className={`fixed inset-0 top-[60px] z-40 bg-ink/95 backdrop-blur-xl transition-all duration-500 lg:hidden ${open ? "visible opacity-100" : "invisible opacity-0"}`}>
        <ul className="flex flex-col gap-1 p-6">
          {[{ label: "Home", href: "/" }, ...nav, { label: "Contact", href: "/contact" }].map((n, i) => (
            <li key={n.href} style={{ transitionDelay: `${open ? i * 60 : 0}ms` }} className={`transition-all duration-500 ${open ? "translate-x-0 opacity-100" : "-translate-x-6 opacity-0"}`}>
              <Link href={n.href} className="block border-b border-line py-4 font-display text-lg tracking-[0.15em]">{n.label}</Link>
            </li>
          ))}
          <li className="mt-4 grid grid-cols-2 gap-2">
            {services.map((s) => <Link key={s.slug} href={`/services/${s.slug}`} className="rounded-md border border-line p-3 text-xs text-haze">{s.title} {s.accent}</Link>)}
          </li>
        </ul>
      </div>
    </header>
  );
}
