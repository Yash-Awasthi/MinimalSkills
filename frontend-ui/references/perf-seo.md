# perf-seo

Load for Core Web Vitals, bundle size, images, fonts and crawlable output.

## core web vitals

| metric | good (poor is above 4 s, 500 ms, 0.25), at the 75th percentile of field data | typical fixes |
| --- | --- | --- |
| LCP | 2.5s or less | preload and prioritize the LCP image, cut render-blocking CSS and JS, serve from a CDN, server-render the content |
| INP | 200ms or less | break up long tasks, defer non-critical JS, avoid heavy work in event handlers, reduce hydration cost |
| CLS | 0.1 or less | explicit dimensions, reserved space for async content, metric-matched font fallbacks, no content inserted above existing content |

Lab tools (Lighthouse, local traces) are for iteration; field data (real users) is the truth. Measure the production build on a throttled profile for the pages that matter, and find the actual LCP element rather than guessing it. Optimize the measured bottleneck: often a third-party script, an oversized image or a waterfall of requests.

## images

```html
<img src="/hero.avif" width="1200" height="630" fetchpriority="high" alt="Descriptive text" />
```

- Modern formats (AVIF, WebP) with fallbacks, `srcset` and `sizes` so devices fetch appropriate widths.
- Explicit `width` and `height` (or `aspect-ratio`) always.
- Below the fold: `loading="lazy"` and `decoding="async"`. Above the fold, especially the LCP image: never lazy, prioritized or preloaded.
- A CSS background image cannot be prioritized like an `<img>`; use `<img>` for the hero.
- Decorative images have `alt=""`; informative images have a real description.

## fonts

Self-host WOFF2, subset to the scripts you use, preload only the weights used above the fold, and use a fallback with adjusted metrics (`size-adjust`, `ascent-override`) so swapping does not shift layout. `font-display: swap` shows text early at the cost of a possible shift; `optional` avoids shifts for non-critical fonts. Keep families and weights few. Variable fonts can replace several files.

## JavaScript and bundles

```bash
pnpm build        # read the build's size report
npx source-map-explorer '<build output>/**/*.js'   # or the framework's analyzer
```

- Split by route by default; dynamically import modals, editors, charts and anything below the fold.
- Check the cost of a dependency (bundlephobia-style) before adding it; prefer platform features (`Intl`, `fetch`, `<dialog>`, CSS) to libraries.
- Tree-shaking needs ESM and named imports; avoid barrel files that pull in whole libraries.
- Third-party scripts (analytics, chat, tag managers) are frequent causes of poor INP and LCP: load after interaction or idle, and audit them.
- A starting budget for a content page is on the order of a couple hundred KB of compressed JavaScript; set an explicit budget per project and enforce it in CI. The number matters less than having one.

## rendering and caching

Server-render or statically generate content that must be crawled or appear fast. Hashed asset filenames get long-lived immutable caching; HTML gets short or revalidated caching. Use compression (Brotli), HTTP/2 or HTTP/3 and a CDN. Prefetch likely next navigations on intent. Avoid client-side request waterfalls (fetch on the server or in parallel).

## SEO

| item | guidance |
| --- | --- |
| title | unique, descriptive, front-loaded; about 50-60 characters before truncation |
| meta description | unique, written for humans; around 120-160 characters (search engines may rewrite it) |
| canonical | one absolute canonical URL per page, consistent with sitemap and internal links |
| robots | `noindex` for duplicates and thin filtered pages; protect staging with authentication, since noindex is not access control |
| sitemap | generated from routes, with accurate `lastmod` |
| headings | one `h1`, logical order |
| structured data | JSON-LD that matches visible content; validate it |
| social | `og:title`, `og:description`, `og:image` (absolute URL, correct size) |
| international | `hreflang` annotations and consistent canonicals |
| links | crawlable `<a href>` elements, not click handlers |

A client-rendered page cannot promise what a crawler sees; check the HTML the server returns:

```bash
curl -s https://example.com/pricing | grep -E "<title>|<h1|rel=\"canonical\""
```

## gates

Run Lighthouse or an equivalent on the production build in CI (several runs, use the median), with budgets as failures not warnings, and make that check required in branch protection. Track real-user vitals in production and alert on regressions.

## sources

- web.dev, "How the Core Web Vitals metrics thresholds were defined" (updated May 2025): good and poor thresholds (LCP 2.5 s and 4 s, INP 200 ms and 500 ms, CLS 0.1 and 0.25), assessed at the 75th percentile of page views; a page passes only if all three are good. Lighthouse reports Total Blocking Time as a lab proxy for INP.
