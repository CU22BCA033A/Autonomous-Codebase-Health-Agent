import { industries } from "@/lib/site";
import { Icon } from "../Icon";
import { Reveal } from "../Reveal";

export function Industries() {
  return (
    <Reveal className="mx-auto mt-14 grid max-w-4xl grid-cols-2 gap-4 sm:grid-cols-4">
      {industries.map((i) => (
        <div key={i.label} className="hud-brackets group flex aspect-square flex-col items-center justify-center gap-4 bg-white/[0.02] transition-[background-color,translate] duration-500 hover:-translate-y-1 hover:bg-accent/10">
          <Icon name={i.icon} className="h-12 w-12 text-mist transition-all duration-500 group-hover:scale-110 group-hover:text-teal" />
          <span className="text-xs text-mist/80">{i.label}</span>
        </div>
      ))}
    </Reveal>
  );
}
