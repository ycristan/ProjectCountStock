import type { NextConfig } from 'next'
import { withSentryConfig } from '@sentry/nextjs/config'

const nextConfig: NextConfig = {
  experimental: { serverActions: { bodySizeLimit: '4.4mb' } },
  // Build-time copy for the browser Sentry tag (production / preview), set by Vercel at build.
  env: { NEXT_PUBLIC_VERCEL_ENV: process.env.VERCEL_ENV ?? '' },
}

// Source maps go to Sentry with SENTRY_AUTH_TOKEN (Vercel only) and are deleted after upload,
// so stack traces are readable in Sentry and the maps are never served. Without the token
// (CI, local) the upload is skipped and the build still succeeds.
export default withSentryConfig(nextConfig, {
  org: 'ycristan',
  project: 'javascript-nextjs',
  silent: true,
  widenClientFileUpload: true,
})
