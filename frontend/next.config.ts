import type { NextConfig } from "next";

const isGithubPages = process.env.GITHUB_PAGES === "true";

const nextConfig: NextConfig = {
  reactStrictMode: true,
  images: {
    unoptimized: true,
  },
  ...(isGithubPages
    ? {
        output: "export",
        basePath: "/scamnex",
        assetPrefix: "/scamnex/",
        trailingSlash: true,
      }
    : {}),
};

export default nextConfig;
