/** Infinite horizontal scroller with soft faded edges. Pauses on hover. */
export function Marquee({ items, speed = 40, reverse = false }: { items: string[]; speed?: number; reverse?: boolean }) {
  const row = [...items, ...items];
  return (
    <div className="marquee relative overflow-hidden [mask-image:linear-gradient(90deg,transparent,#000_12%,#000_88%,transparent)]">
      <div className="marquee-track flex w-max gap-14 py-4" style={{ ["--marquee-speed" as string]: `${speed}s`, animationDirection: reverse ? "reverse" : "normal" }}>
        {row.map((t, i) => (
          <span key={i} className="whitespace-nowrap font-display text-sm tracking-[0.25em] text-mist/50 transition-colors hover:text-white">{t}</span>
        ))}
      </div>
    </div>
  );
}
