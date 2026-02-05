/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'export', // Export as static site for Vercel deployment
  trailingSlash: true, // Add trailing slashes to all routes
  images: {
    unoptimized: true, // Disable image optimization for static export
  },
  env: {
    NEXT_PUBLIC_BACKEND_URL: process.env.NEXT_PUBLIC_BACKEND_URL,
  },
  webpack: (config, { isServer }) => {
    // Don't polyfill node globals in server environment
    if (!isServer) {
      config.resolve.fallback = {
        ...config.resolve.fallback,
        fs: false,
      };
    }

    return config;
  },
};

module.exports = nextConfig;