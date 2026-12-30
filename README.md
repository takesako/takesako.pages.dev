# takesako portfolio

Static site for `https://takesako.pages.dev/` (existing Pages project: `takesako`).

## Preview and build

- `preview.html`: self-contained offline UI preview, with hash-based page navigation. Open in a browser.
- `public/`: generated production files. **Deploy this directory only.**
- `source/portfolio.yaml` / `source/portfolio.json`: source data, not public assets. The generator uses JSON; use `source/convert.py` to regenerate it from YAML if needed.
- `build.py`, `content.py`: Python static generator. Run `python3 build.py` from this directory (Python 3.12+).
- `test_site.py`: static and Chromium browser checks. Browser checks require Beautiful Soup, Playwright, Chromium and localhost access. Static checks passed; the latest browser rerun was blocked by the execution environment (ERR_BLOCKED_BY_ADMINISTRATOR). Mobile visibility CSS has been corrected but not reverified visually.

## URLs

All real pages live under `/ja/` and `/en/`. There are 24 language-specific pages and 12 neutral language selectors, including `/`, `/arcade/`, individual game routes, `/support/`, etc. The neutral URL offers two crawlable links for new users; browser language only prioritizes their order. A stored locale or explicit `?lang=ja` / `?lang=en` redirects to the matching path. Language toggles on real pages link to the equivalent page in the other language. No forced redirect on a language-specific page.

SEO: reciprocal hreflang including x-default, self canonical, per-page metadata, sitemap, robots.txt, Open Graph, Person/ProfilePage/VideoGame JSON-LD. Shared assets in `/assets/`; one laptop PNG for both languages and appearances; original brand SVG rendered via CSS mask. CSS hides the hardware on small/short viewports. All content is rendered as static HTML and remains available without JavaScript. Publications without a translated title retain their original wording. Game artwork is illustrative and two game links and support payments are still pending. The source contains 195 public researchmap records.

## Deploy to the existing Cloudflare Pages project

Network access and credentials are required. This build has **not** been deployed. The current shell could not resolve npm or Cloudflare API hostnames; do not attempt to bypass execution restrictions. Use a Work/Codex or local terminal environment with authorized network access. Do not deploy source files or credentials.

```sh
npm install --global cf@latest
cf --version
cf auth login --no-browser
cf auth whoami
cf pages get takesako
cf pages deploy --help
```

Open the official sign-in link and complete the one-time-code approval yourself if prompted. Check that the project is `takesako`, that its subdomain is `takesako.pages.dev`, and identify its production branch. Inspect the installed CLI's Pages upload support and target selection before deploying `public/` to the existing project. `cf pages deploy public --dry-run` can inspect the command; the published command reference does not document a project selection flag for `cf pages deploy`. Do not use `cf deploy` (Workers) or create another project as a substitute. If the installed cf version cannot upload to an existing Pages project, use Wrangler (separate login if needed):

```sh
npm install --global wrangler@latest
wrangler login
wrangler pages deploy public --project-name=takesako --branch=<EXISTING_PRODUCTION_BRANCH>
```

Replace the placeholder with the branch from the existing project. Preserve existing project settings. Verify the deployed URL and representative paths (`/`, `/ja/`, `/en/`, `/arcade/`, `/support/`, `/sitemap.xml`) and check both screen sizes and both themes. Never paste API tokens or passwords into a chat or source file.

References:
- https://developers.cloudflare.com/cf/get-started/
- https://developers.cloudflare.com/api/tooling/pages/deploy/
