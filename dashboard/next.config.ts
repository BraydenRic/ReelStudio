import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  images: {
    unoptimized: true,
  },
  outputFileTracingIncludes: {
    "/*": ["./src/data/dashboard-data.json", "../stats/dashboard-data.json"],
  },
};

export default nextConfig;
