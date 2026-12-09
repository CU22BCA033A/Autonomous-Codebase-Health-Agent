# Portfolio Site

A dark, motion-rich, multi-page site built with **Next.js 16 (App Router) · TypeScript · Tailwind CSS v4 · GSAP + ScrollTrigger · Lenis · OGL (WebGL)**.

Its design patterns come from a study of a reference consulting site (see [Reference analysis](#reference-analysis)). All code, copy, logo and artwork here are original. **All content lives in `src/lib/site.ts`**: edit that one file to make the site your portfolio.

## Run

```bash
npm install
npm run dev        # http://localhost:3000
npm run build && npm start
```

## Pages

| Route | Contents |
|---|---|
| `/` | Hero (light rays, rotating scramble headline, wireframe globe, tech marquee), services tabs, industries grid, count-up stats, case studies, testimonials carousel, insights, FAQ, CTA |
| `/about` | HUD hero, "usual way vs my way" panels, ethos grid, stats, motto, **pinned scroll timeline**, toolbox marquees |
| `/services`, `/services/[slug]` | Practice cards with tilt; per-service hero with motto, offerings tabs, "difference" grid, related case studies, FAQ |
| `/work`, `/work/[slug]` | Filterable project grid; case study with challenge → approach → measured outcomes → next project |
| `/insights` | Articles + case studies |
| `/contact` | Contact details and a validated form posting to `/api/contact` (with a honeypot) |
| 404 | Scrambling "signal lost" page |

## Effects (where to find them)

| Effect | File |
|---|---|
| Intro preloader: counter, pixel tiles, self-drawing logo, split curtain (once per session; 6s CSS failsafe) | `components/Preloader.tsx` |
| WebGL stage-light rays that lean toward the mouse (paused off-screen) | `components/LightRays.tsx` |
| Text scramble/decode on view, hover or mount | `components/ScrambleText.tsx` |
| Lenis smooth scroll synced to GSAP ticker | `components/SmoothScroll.tsx` |
| Scroll-reveal with stagger + blur | `components/Reveal.tsx` |
| Pinned year timeline with progress rail | `components/Timeline.tsx` |
| Right-edge section index (expands on hover, tracks active section) | `components/SectionIndex.tsx` |
| HUD panels with corner nodes / bracket frames | `components/Hud.tsx`, `.hud-brackets` in `globals.css` |
| Rotating conic gradient button borders | `.btn-glow` in `globals.css` |
| Count-up stats with cursor spotlight | `components/Stats.tsx` |
| Wireframe globe + orbit satellites (canvas) | `components/Globe.tsx` |
| Footer wordmark revealed by a cursor spotlight | `components/Footer.tsx` |
| Custom cursor (dot + lagging ring) | `components/Cursor.tsx` |
| Back-to-top button with scroll-progress ring | `components/BackToTop.tsx` |

### Extras beyond the reference
- **⌘K / Ctrl+K command palette** for jumping to any page, service, project or post (`CommandPalette.tsx`)
- 3D tilt cards with a light spot, filterable work grid, autoplay/drag carousel
- Case-study pages with generated cover art (no image assets needed)
- Working contact API with validation and spam honeypot
- Hide-on-scroll-down nav, mega-dropdown, animated mobile menu
- `prefers-reduced-motion` respected everywhere; skip-link; keyboard-accessible tabs, FAQ and palette

## Make it yours
1. Edit `src/lib/site.ts`: name, role, email, socials, services, projects, timeline, stats, testimonials, FAQs.
2. Change the accent colours in `@theme` in `src/app/globals.css`.
3. Replace `LogoMark` in `components/Logo.tsx` with your own mark.
4. To have the contact form send email, add a provider in `src/app/api/contact/route.ts`.

## Reference analysis

The reference was analysed with the REA reverse-engineering tool (`rea analyze-javascript-application` on the downloaded bundles), plus a Playwright crawl of all 8 public pages with scroll-frame screenshots. Findings:

- **Stack:** Next.js (Turbopack chunks), Tailwind utility classes, GSAP (with ScrollTrigger and SplitText), Lenis (`lerp: .08, smoothWheel, syncTouch`), OGL for a WebGL "light rays" shader (uniforms for ray origin/direction, spread, length, mouse influence, noise, distortion), Lottie, an Embla-style carousel.
- **Visual language:** near-black navy (`#06060c`), indigo/violet accents (`#5859bc`, `#6366f1`) with a teal highlight. A wide, squared sci-fi display face for headings, letter-spaced eyebrow labels with dash rules, and a slate-to-purple gradient footer with a giant outlined wordmark.
- **Motion:** video preloader with a counter, scramble-decoded headings, stage-light rays in the hero, a rotating wireframe globe with orbit rings, a client-logo marquee, HUD corner-node frames, a tabbed services panel, dot-grid stat cells, a pinned year-by-year journey timeline, a right-edge section index, a floating round button, and a CTA band with a large gradient logo mark.
- **Eases observed:** `power2.out`, `power3.out`, `elastic.out(1,0.75)`, `power3.inOut`; stagger `.075`.

This site re-implements those *patterns* from scratch. It uses free fonts (Michroma, Oxanium, Sora) in place of the reference's commercial typefaces, and it contains no copied text, logos, client marks or assets.
