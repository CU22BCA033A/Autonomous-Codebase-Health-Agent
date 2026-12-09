import Link from "next/link";
import { ScrambleText } from "@/components/ScrambleText";
import { LightRays } from "@/components/LightRays";

export default function NotFound() {
  return (
    <section className="relative flex min-h-screen flex-col items-center justify-center gap-6 overflow-x-clip text-center">
      <LightRays />
      <ScrambleText as="h1" text="404" trigger="mount" speed={120} className="relative font-num text-8xl font-light" />
      <p className="relative font-display text-xs tracking-[0.3em] text-mist">Signal lost. This page does not exist.</p>
      <Link href="/" className="btn-glow relative rounded-md bg-white/5 px-5 py-2.5 font-display text-[0.58rem] tracking-[0.2em]">Return home</Link>
    </section>
  );
}
