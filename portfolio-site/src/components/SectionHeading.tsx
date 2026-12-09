import { ScrambleText } from "./ScrambleText";

export function SectionHeading({ eyebrow, title, accent, align = "center", className = "" }: {
  eyebrow: string; title: string; accent?: string; align?: "center" | "left"; className?: string;
}) {
  return (
    <div className={`flex flex-col gap-4 ${align === "center" ? "items-center text-center" : "items-start"} ${className}`}>
      <span className="eyebrow">{eyebrow}</span>
      <h2 className="font-display text-xl leading-snug tracking-[0.12em] md:text-3xl">
        {accent && <ScrambleText text={accent} className="text-gradient" />} <ScrambleText text={title} delay={150} />
      </h2>
    </div>
  );
}
