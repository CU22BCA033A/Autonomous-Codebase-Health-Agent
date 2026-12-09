/** Panel with small square corner nodes — the "HUD" frame used across the site. */
export function HudPanel({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return (
    <div className={`hud glass ${className}`}>
      <span className="hud-c -left-[4px] -top-[4px]" />
      <span className="hud-c -right-[4px] -top-[4px]" />
      <span className="hud-c -bottom-[4px] -left-[4px]" />
      <span className="hud-c -bottom-[4px] -right-[4px]" />
      {children}
    </div>
  );
}
