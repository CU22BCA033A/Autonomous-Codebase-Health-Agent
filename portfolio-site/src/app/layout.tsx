import type { Metadata, Viewport } from "next";
import "@fontsource/michroma/400.css";
import "@fontsource/oxanium/300.css";
import "@fontsource/oxanium/400.css";
import "@fontsource-variable/sora";
import "./globals.css";
import { site } from "@/lib/site";
import { Nav } from "@/components/Nav";
import { Footer } from "@/components/Footer";
import { SmoothScroll } from "@/components/SmoothScroll";
import { Preloader } from "@/components/Preloader";
import { Cursor } from "@/components/Cursor";
import { BackToTop } from "@/components/BackToTop";
import { CommandPalette } from "@/components/CommandPalette";
import { Background } from "@/components/Background";
import { SectionIndexKeyed as SectionIndexHost } from "@/components/SectionIndexKeyed";

export const metadata: Metadata = {
  metadataBase: new URL(site.url),
  title: { default: `${site.name} — ${site.role}`, template: `%s | ${site.name}` },
  description: site.description,
  openGraph: { title: site.name, description: site.description, type: "website" },
};
export const viewport: Viewport = { themeColor: "#06060c" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-[200] focus:rounded focus:bg-white focus:px-3 focus:py-2 focus:text-black">Skip to content</a>
        <Preloader />
        <SmoothScroll />
        <Background />
        <Nav />
        <main id="main">{children}</main>
        <Footer />
        <SectionIndexHost />
        <BackToTop />
        <CommandPalette />
        <Cursor />
      </body>
    </html>
  );
}




