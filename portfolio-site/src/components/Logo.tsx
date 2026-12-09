import { site } from "@/lib/site";

/** Original geometric monogram mark: a faceted hexagonal prism. Swap freely. */
export function LogoMark({ className = "h-7 w-7", filled = true }: { className?: string; filled?: boolean }) {
  return (
    <svg viewBox="0 0 64 64" className={className} aria-hidden>
      <defs>
        <linearGradient id="lm-g" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#b04dff" />
          <stop offset=".55" stopColor="#6d6ff2" />
          <stop offset="1" stopColor="#3ee6c8" />
        </linearGradient>
      </defs>
      <path d="M32 3 57 17.5v29L32 61 7 46.5v-29L32 3Z" fill={filled ? "url(#lm-g)" : "none"} stroke={filled ? "none" : "url(#lm-g)"} strokeWidth="2" />
      <path d="M32 16 45 23.5v17L32 48 19 40.5v-17L32 16Z" fill="#06060c" opacity={filled ? 0.9 : 0} stroke={filled ? "none" : "url(#lm-g)"} strokeWidth="2" />
      <path d="M32 16v32M19 23.5l26 17M45 23.5l-26 17" stroke={filled ? "#fff" : "url(#lm-g)"} strokeOpacity={filled ? 0.18 : 1} strokeWidth="1.2" />
    </svg>
  );
}

export function Logo() {
  return (
    <span className="flex items-center gap-2.5">
      <LogoMark />
      <span className="font-display text-sm tracking-[0.2em]">{site.short}</span>
    </span>
  );
}
