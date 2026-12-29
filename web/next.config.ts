import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Vercel does not resize pictures for a project with several services, so the WebP files are used as they are.
  images: { unoptimized: true },
  cacheComponents: true,
  partialPrefetching: true,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
