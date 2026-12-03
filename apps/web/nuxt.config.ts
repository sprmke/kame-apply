import tailwindcss from "@tailwindcss/vite";

const siteUrl = "https://app.kame.apply";

export default defineNuxtConfig({
  compatibilityDate: "2026-10-01",
  devtools: { enabled: false },
  // App routes are a SPA; public/marketing/legal pages opt back into prerendering below.
  ssr: false,
  modules: ["@nuxt/eslint", "@nuxt/icon", "@nuxt/fonts", "@nuxtjs/i18n", "@pinia/nuxt"],
  css: ["~/assets/css/main.css"],
  // Reset, verify and invite links carry tokens in the query string; never send them as a Referer.
  app: {
    head: {
      title: "kame apply",
      meta: [
        { name: "referrer", content: "no-referrer" },
        {
          name: "description",
          content: "Find real jobs, score fit, flag risk, and apply with help. You click Submit.",
        },
        { name: "theme-color", content: "#D34528" },
        { name: "application-name", content: "kame apply" },
        { name: "apple-mobile-web-app-title", content: "kame apply" },
        { name: "apple-mobile-web-app-capable", content: "yes" },
        { name: "apple-mobile-web-app-status-bar-style", content: "default" },
        { name: "msapplication-config", content: "/browserconfig.xml" },
        { name: "msapplication-TileColor", content: "#CD4421" },
        { name: "color-scheme", content: "light dark" },
        { property: "og:type", content: "website" },
        { property: "og:site_name", content: "kame apply" },
        { property: "og:title", content: "kame apply: job search that stays honest" },
        {
          property: "og:description",
          content: "Find real jobs, score fit, flag risk, and apply with help. You click Submit.",
        },
        { property: "og:url", content: siteUrl },
        { property: "og:image", content: `${siteUrl}/og-image.png` },
        { property: "og:image:type", content: "image/png" },
        { property: "og:image:width", content: "1200" },
        { property: "og:image:height", content: "630" },
        { property: "og:image:alt", content: "kame apply: job search that stays honest" },
        { property: "og:locale", content: "en_US" },
        { name: "twitter:card", content: "summary_large_image" },
        { name: "twitter:title", content: "kame apply: job search that stays honest" },
        {
          name: "twitter:description",
          content: "Find real jobs, score fit, flag risk, and apply with help. You click Submit.",
        },
        { name: "twitter:image", content: `${siteUrl}/og-image.png` },
      ],
      link: [
        { rel: "icon", href: "/favicon.ico", sizes: "any" },
        { rel: "icon", type: "image/svg+xml", href: "/favicon.svg" },
        { rel: "mask-icon", href: "/safari-pinned-tab.svg", color: "#CD4421" },
        { rel: "icon", type: "image/png", sizes: "32x32", href: "/favicon-32.png" },
        { rel: "apple-touch-icon", sizes: "180x180", href: "/apple-touch-icon.png" },
        { rel: "manifest", href: "/manifest.webmanifest" },
      ],
      // CSP for the SPA shell. API calls go to apiBase; fonts from Google Fonts provider.
      htmlAttrs: { lang: "en" },
    },
  },
  vite: { plugins: [tailwindcss()] },
  routeRules: {
    "/": { prerender: true },
    "/legal/**": { prerender: true },
    "/**": {
      headers: {
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "no-referrer",
        "X-Frame-Options": "DENY",
        "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
        "Content-Security-Policy":
          "default-src 'self'; base-uri 'self'; frame-ancestors 'none'; object-src 'none'; img-src 'self' data: blob: https:; font-src 'self' https://fonts.gstatic.com data:; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; script-src 'self' 'unsafe-inline'; connect-src 'self' https: http://127.0.0.1:* http://localhost:*; worker-src 'self' blob:",
      },
    },
  },
  typescript: { strict: true, typeCheck: false },
  icon: { serverBundle: "local", clientBundle: { scan: true } },
  fonts: {
    families: [
      { name: "Poppins", provider: "google", weights: [500, 600, 700] },
      { name: "Nunito Sans", provider: "google", weights: [400, 600, 700] },
    ],
  },
  i18n: {
    defaultLocale: "en",
    strategy: "no_prefix",
    locales: [{ code: "en", language: "en-US", file: "en.json" }],
  },
  runtimeConfig: {
    // enableDesign exposes the /_design style guide outside dev (e2e builds set NUXT_PUBLIC_ENABLE_DESIGN=true).
    public: {
      apiBase: "http://localhost:8100",
      enableDesign: false,
      // Chrome extension id for Settings → Connect (NUXT_PUBLIC_EXTENSION_ID).
      extensionId: "",
      // Optional Sentry browser DSN (NUXT_PUBLIC_SENTRY_DSN).
      sentryDsn: "",
    },
  },
  devServer: { port: 3100 },
});
