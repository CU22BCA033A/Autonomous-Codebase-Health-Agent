/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // Works around a Vercel build-packaging bug: the output file tracer can
  // reference .next/export-detail.json (and export-marker.json) in its
  // trace manifest even when this project never runs `next export` and
  // the file is never actually written — Vercel's packaging step then
  // fails trying to read/copy a file that doesn't exist, right after
  // "Traced Next.js server files" succeeds. Excluding both from every
  // route's trace stops that phantom reference. See:
  // https://community.vercel.com/t/build-succeeds-but-deployment-fails-with-enoent-export-detail-json-error-next-js-app-router/45172
  outputFileTracingExcludes: {
    "**/*": [".next/export-detail.json", ".next/export-marker.json"],
  },
};

export default nextConfig;
