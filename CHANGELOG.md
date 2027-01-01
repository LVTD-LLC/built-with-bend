## 2027-01-01 — Copyright year

- Show the current year automatically in the directory footer.

## 2027-01-01

- Show when a project's repository was last updated and which license it has on project listings that link to a GitHub repository. Listings also say when the author has archived the repository or GitHub shows no license. The facts come from the hourly star refresh, which now also follows renamed repositories, and disappear if the repository can't be read for a week.
- Archive Gaudium and ibeatkids reconstruction backend, whose authors removed their Bend code in December. Jonlib's listing links to its last Bend version by commit, because the tag that kept it is gone. Replace three source links on the Eukhe and Bend Bootstrap listings that opened a "not found" page because the files had moved.

## 2026-12-31

- Publish a page that shows which listed projects work on Bend 2.0.41, with a dated result for each project we ran, the errors that stopped the others and how to fix them. Thirteen projects were tested for the first time: Bend DB, Bend 2 Life, Bend-UI, bend-algebra, bend-deck, bend-ml, bend-sat, bend-text, bend-time, bendlib, Bendoom, Portal Bend and Terrarium. Tested listings show their result, and the homepage, category pages, footer and llms.txt link to the page.

## 2026-12-30

- Show what happened when we ran them on seven more project listings: belajar-fv, bend-codec, bend-net, bend-parse, ezimg, llama.bend and RustyBends. The notes give the edits that make belajar-fv, llama.bend and bend-codec's Base64 work on Bend 2.0.41, and short programs that read a time, print text as hexadecimal and turn a PNG into a JPEG.
- Link each category page to two to four guides instead of one, so developer tools leads to the command-line guide and libraries leads to the JSON, database and HTTP guides.
- Update three descriptions: llama.bend also runs Llama 3.2 1B, ezimg says which images it can't read, and Bend SVG Studio now uses separate BendHub packages.
- Publish a tested guide to databases in Bend 2. It runs seven listed projects (Typed SQL, bend-kit, bend-pg, bend-orm, bend-data, MyLSM and BendKV), says what worked and what failed, and has a small notes app that works with SQLite and Postgres. Those seven listings and the file I/O, JSON and map lookup guides link to it.

## 2026-12-29

- Publish a tested guide to building a command-line tool in Bend 2: reading arguments, exit codes, standard input and compiling to a native program. It writes the same tool in plain Bend, with shake and with bend-cli, and compares 32 sets of arguments, build time and program size on Bend 2.0.41. The shake listing, the file I/O guide and the JSON guide link to it.

## 2026-12-28

- Show what happened when we ran them on six project listings: bean, bend-mem, Bend 2 Bank Ledger, bend-python, ezhttp and Quarter Prime Certificate. Each note is dated, says what passed, what failed and what we did not test, and gives code or commands to repeat it. The bean note also says that the "bean" on the Lean Kernel Arena leaderboard is a different project.
- Update two descriptions: bend-mem now mentions its typed buffers, entity system and GPU demos, and Bend 2 Bank Ledger mentions the two browser games in the same repository.

## 2026-12-27

- Publish a tested Bend 2 vs TLA+ guide: one small double-charge bug written in both tools, what each reports, how a TLA+ limit can hide the bug, and why a failed Bend proof is not always a bug. It also reruns the models, proofs and deliberately broken versions from the "Learn formal verification: TLA+ and Bend 2" project on Bend 2.0.41. That listing now shows what happened when we ran it, above its source links. The formal verification and proof workflow guides link to the new guide.

## 2026-12-26

- Make tables in blog articles readable on phones. Wide tables now scroll sideways; before, words in narrow columns were split between letters.
- Publish a tested guide to JSON in Bend 2: a program that reads a JSON file, how to write JSON, and a comparison of five libraries from the directory (ezjson, bend-kit, bend_json, bend-json and Bend2-libs) on the same inputs, with speed, memory and proof results on Bend 2.0.41. Those five listings, the file I/O guide and the HTTP server guide link to it.

## 2026-12-25

- Rerun the 17 proof files in the formal verification guide on Bend 2.0.40 and 2.0.41. Fifteen pass on 2.0.40 and nine on 2.0.41, because Bend 2.0.41 changed how `Nat.div` and `Nat.mod` are defined. The guide shows the error, the edit that fixes it and how it did on six projects' proofs. It also covers bend2rattle 0.1.0: which laws from ten proof files it translates. The proof workflow guide links to the fix.
- Update the bend2rattle listing for its 0.1.0 release (#101).
- Archive Rust Testing and Optimization Protocol Suite and Reflex, which no longer contain any Bend. Jonlib's listing now describes and links to its preserved Bend 2 version, because the project restarted in another language.
- Follow five renamed repositories: Gralha Tar (was Bend Tar), RulePin Harness (was Verified Application Harness), El cubo de Leo (was El cubo de Edgar), The Rules and FlashProve Verifier. Page addresses stay the same.
- Replace 16 source links on listings that opened a "not found" page because files had been moved or removed.

## 2026-12-24

- Stop showing stray backticks around inline code in blog articles. The typography styles added them; the article text never contained them.
- Publish a tested guide to solving Advent of Code in Bend 2: a starter program that reads and splits long inputs without overflowing the stack, sample answers as laws, blank-line groups, number limits, and what happened when we ran three public 2026 repositories on Bend 2.0.41. Those three listings, the file I/O guide and the map lookup guide link to it. The JosePedroDias listing now says it covers all twelve days instead of Day 1. The games category page now leads to the game tutorial instead of the Bendoom random table guide.
- Turn `/llms.txt` into instructions for AI agents: how to search the directory by URL with every filter and its accepted values, what a project page contains, which sources to cite, that the site covers Bend 2 rather than Bend 1, and that sponsor links are paid and separate from listings. It no longer lists categories and guides as links.
- Publish `/llms.txt`, a plain-text map of the site for AI assistants: what the directory is, how many projects it lists, each category page, every guide with its update date, and the submit, newsletter, sponsor, privacy and terms pages. Categories and guides are read from the same sources as the sitemap, so new ones appear without an edit. Every footer links to it.

## 2026-12-23

- Turn the blog index into a page of Bend 2 tutorials and guides: a title and description that say what it holds instead of describing the project directory, and guides grouped by what a reader wants to do (start, build, prove, experiment) with links to each group. A new post appears first, under "Latest", until it is given a group. Articles link back to it by that name; their text and URLs are unchanged.
- Publish a tested tutorial for making a small game in Bend 2 with `App.run`: rules as pure functions, a clock-based step that plays the same at 60 Hz and 120 Hz, drawing, scripted tests with `App.play` that need no window, two proved rules, the errors we hit, and why three directory games open the window themselves. The Bendoom random table and JavaScript guides link to it.

## 2026-12-22

- Give apps, games, developer tools, libraries and research their own pages, such as `/category/libraries/`, each with its own title, description, introduction and guide link. They join the sitemap, and every project listing links to its category. Before this, category views told search engines they were copies of the homepage, and Google was indexing filter and campaign-tag URLs instead. Filter and pagination links no longer carry campaign tags, and `/?category=` links keep working.

## 2026-12-21

- Retitle the Bend programming language introduction to "Bend 2 Programming Language: What It Is, First Steps, 5 Projects" and rewrite its search description around what Bend 2 is and how to start (browser editor, install check, five projects). Most of its search impressions are for "bend2", "bend 2" and "bend lang", which the old project-gallery title did not answer. The article body is unchanged.

## 2026-12-20

- Archive three listings whose source repositories, and every source link on them, have returned 404 since December 18: Cloverleaf, Avalon and Bend Documentation (lambdasolver2). The lambdasolver2 documentation site is gone too. Their links drop out of related projects on other listings. The records are kept and can be restored.

## 2026-12-19

- Link the Bend 1 vs Bend 2 comparison from the Bend 2 version notes in the HTTP server, file I/O, proof workflow, custom effects, JavaScript and package imports guides, so readers holding Bend 1 code reach the tested port instead of only the general introduction.

## 2026-12-17

- Publish a tested Bend 1 vs Bend 2 comparison: the Bend 1 README's parallel sum run on Bend 1 (bend-lang 0.2.38, HVM 2.0.22) and Bend 2.0.41, each error Bend 2 raises while porting it (untyped `def`, `if`, the termination check), two working ports (`@unsafe`, or a depth argument that passes `--check-only` and `--verdict`), and why the outputs differ (24-bit, `U32` and exact `Nat` results). The introduction and CPU parallelism guides link to it.

## 2026-12-16

- Add three more HTTP projects to the HTTP server guide, checked on Bend 2.0.41. ezhttp built from its repository and answered GET, HEAD, body POSTs and a malformed request; its README's hub import (0.22.0.0) predates the fix for Bend 2.0.40. bend-net stopped with a compile error. The BWF starter ran without PostgreSQL and returned 404 and 405 for paths and methods it does not declare.
- Publish a tested guide to Bend 2 custom effects: the official clock effect on three lanes, wrapping a function from your own C library with a manual clang link, matching a JavaScript twin's text bytes to the C side, and keeping laws in files that do not import effects. The JavaScript and file I/O guides now link to it.
- Support Cloudflare R2 media uploads and separate public image URLs while retaining existing storage defaults.

## 2026-12-15

- Recheck the HTTP server guide on Bend 2.0.41. The official demo now targets 2.0.41. Its accept loop changed in 2.0.40 to count down connections instead of using `@unsafe`, so it passes `--check-only`; the 2.0.39 copy fails that check. The guide explains what that pass does and does not show. Rebuilt on 2.0.41, the official demo and Bendo's hello gave the same responses as in November. Bendo still pins 2.0.38. Body-bearing POSTs to the demo are recorded as unresolved.

## 2026-12-14

- Add bend-orm to the formal-verification guide: its 27 proofs pass `--check-only` and `--verdict` on Bend 2.0.41 at a pinned commit, and the guide separates the laws that hold for every input from those proved on one example. The bend-orm listing now links to the guide, and the guide notes that each Bend release needs its own BendTT kernel.

## 2026-12-13

- Archive eight listings whose source repositories and every source link have returned 404 since December 11: Plow, pubend, bendown, Heph v3, F platform, F(s) near-function, Bend Quantum Simulator and Bend2 Footsies. Plow's site now redirects to a page that does not mention Bend, so it cannot replace the source. The records are kept and can be restored.

## 2026-12-12

- Archive the Lattice listing: its repository was renamed and repurposed, and its Bend laws were removed on November 10, so it no longer contains Bend source. The record is kept and can be restored.
- Follow two renamed repositories: Allegedly is now Avalon (its Bend model moved, so the old source link returned 404) and Bend-Conv is now Stelliferous. Titles and source links use the new names, and only these two listings get a new sitemap date.

## 2026-12-11

- Archive the Bend Trace Context listing: its only source repository and every source link on the page have returned 404 since December 9. The record is kept and can be restored.

## 2026-12-10

- Link the six project listings mapped in the JavaScript guide to that guide, and update only their sitemap dates.

## 2026-12-09

- Correct the JavaScript guide: note that ES module output includes prefixed imported definitions, state the tree-shaking experiment's patch and bundling conditions precisely, credit the guide for in-place array behavior, and drop a project link whose source repository is no longer available.
- Publish a tested guide to calling Bend 2 from JavaScript: ES modules, page bundles, value shapes at the boundary and recursion depth, with links from the CPU and HTTP guides.

## 2026-12-03

- Link the introduction’s opening Bendoom example to its project page and source.

## 2026-12-01

- Distinguish direct article clicks on GitHub repositories and Bend source files from project-listing clicks, without recording destination URLs.

## 2026-11-28

- Distinguish two similarly named Zed language servers in the Bend 2 editor guide and link their directory profiles.

## 2026-11-27

- Show how bounded line reads distinguish blank lines, partial lines and end-of-file in native Bend 2.

## 2026-11-25

- Add a runnable Pocket Workshop exercise to the proof guide showing how a false law can pass every sampled input.

## 2026-11-24

- Introduce the folded-b logo, downloadable media kit and matching social previews for the directory and individual project links.

## 2026-11-21

- Add a Bend 2.0.40 kernel retest and false-law control to the proof workflow; preserve the original 2.0.39 result.

## 2026-11-18

- Shorten the file-I/O guide title so the existing site suffix keeps its rendered title under 60 characters.

- Publish a checked Bend 2 file-I/O walkthrough with exclusive creation, native read-back, failure controls and storage-project next steps; link it from the language and package guides.

## 2026-11-17

- Add a checked todo/typed-client next step to the Bendo listing, with pinned sources, response-handling guidance, regeneration instructions and explicit test limits. Preserve the original project metadata and hello check.

## 2026-11-09

- Correct MyLSM's former in-memory-facade description in the project listing and Bend 2 introduction; link the current durable API examples and make explicit flush, platform-validation and proof boundaries clear.

## 2026-11-08

- Restore a usable package-walkthrough path during JendHub’s search-index outage with checked, version-pinned exact-name/source links; preserve the original compiler example.
- Add a checked Helix highlighting path to the existing editor guide, distinguishing parser/query health, grammar revision pins and separately configured language-server diagnostics.

## 2026-11-07

- Add the source-reviewed Helix configuration to Bend 2 related-project discovery, preserving the complete category browse ring and dating only changed recommendation lists.

## 2026-11-06

- Link the Bend 2 introduction directly to the reviewed browser workshop, with a checked example path and a clear ordinary-checker/kernel boundary.

## 2026-11-05

- Add a pinned, checked stdio first-use path to the ezmcp listing, with successful and failed tool-response examples and explicit local-only verification limits.

## 2026-11-04

- Add a checked, pinned Knot source-build alternative and compiler-example outputs to its existing listing, preserving the published-binary glibc limitation and original project metadata.

- Publish a tested Bend 2 HTTP-server first-use guide comparing pinned official and Bendo hello responses, with path/method probes, source-only compatibility limits and contextual discovery links.

## 2026-11-03

- Add a public newsletter signup and past-issues page, automatically refreshed from the Listmonk public archive with cached outage fallback.

- Publish a tested Bend 2 proof workflow with separate law/witness files, negative controls, and an explicitly unsuccessful additional-kernel check; add contextual discovery links.

## 2026-11-03

- Add a dated, independently checked native-package first-use result to the
  existing Neovim listing: Neovim 0.11.7, Bend 2.0.39, workspace check and
  Proof Explorer, with explicit platform, suite and proven-kernel limits.
- Preserve the listing’s original metadata, publication order and source actions;
  advance only its source-matched sitemap content date.

## 2026-11-02

- Add a checked, version-pinned local hello path to Bendo’s listing, with checkout-only scaffolding and explicit pre-alpha/proof limits. Preserve original metadata, actions and publication; update only its content date.

## 2026-11-01

- Add source-linked native Neovim and no-install browser paths to the existing Bend 2 editor guide, distinguishing compiler requirements and browser proof limits while retaining its title and publication date.

## 2026-10-31

- Prefer source-reviewed Bend 2 peers in related builds on six verified tool listings, while retaining the complete category browse ring so classic and unclassified projects remain discoverable. Preserve source actions, publication order and content-specific sitemap dates.

## 2026-10-29

- Add the reviewed ezmcp Bend 2 library listing with pinned original sources, a bounded native-demo check and explicit MCP/authorization limits. Publish through the existing directory service after deployment; no new runtime or analytics behavior.

## 2026-10-30

- Add a reviewed Bend 2 pocket workshop publication payload with checked browser first use, pinned sources and explicit single-core/kernel limits, plus source-identity-guarded app/breadcrumb markup.

## 2026-10-28

- Add a source-bound Knot first-use note with versioned npm metadata, pinned installation/source-build links, and the observed Linux x64/glibc startup limit; preserve original listing content, dates and source actions.

## 2026-10-25

- Restore the package walkthrough’s JendHub search and pinned-source links after its API change, retaining the tested package version.
- Distinguish the editor guide’s published server from newer source-only changes and explain compiler-mismatch checks.

## 2026-10-24

- Limit deployment IndexNow notifications to new, changed and removed sitemap URLs instead of resubmitting unchanged pages.

## 2026-10-23

- Add a no-install proof-demo exercise and introduction link to the source-bound Bend, Explained listing, with explicit checker and optional-LLM limits.

## 2026-10-22

- Link the Bend HTTP Server listing to a separately checked official loopback demo, retaining the original project’s compatibility warning and distinguishing a local HTTP response from passing proofs.

## 2026-10-21

- Connect the JendHub and Bend Packages listings to the checked package-import walkthrough, with scoped content dates and original project links kept primary.

## 2026-10-18

- Added a source-backed Bend 2 package-import walkthrough with a checked ASCII hex example, exact compiler/package boundaries, and contextual discovery from the editor guide.

## 2026-10-17

- Restore the JendHub listing’s live search link and replace its dead implementation source with a pinned current source; preserve its original description and publication date.

## 2026-10-15

- Add a dated Bend HTTP Server compatibility check and pinned source-reading links, distinguishing passing computation proofs from server build compatibility.

# Changelog

## 2026-11-16

- Add a source-reviewed MyLSM upgrade and example-selection path: the 0.6.0.2 native rebuild notice, text versus binary access, and snapshot resource lifetimes. Preserve original catalog copy and clearly distinguish upstream validation from our source review.

- Publish a checked Bend 2 CPU-parallelism walkthrough with native result comparisons, two wrong-partition controls and a reusable project-evaluation checklist; connect it from the introduction, HTTP guide and blog index without performance claims.

- Keep the CPU-parallelism result table readable on narrow screens with a keyboard-focusable horizontal scroll region instead of compressed columns.

## 2026-10-27

- Add a source-reviewed first-use path to the Bend 2 for Neovim listing: installation
  choices, editing versus compiler-backed features, and the maintainer’s proof-workflow
  example. Preserve original project links and make untested compatibility explicit.

## 2026-10-16

- Link the Bend introduction to a browser-based proof demo, with checked pass/fail examples and explicit compiler-version and simulation limits.

- Remove project screenshot/thumbnail previews from catalog cards and project detail pages; preserve social-sharing images and owner avatars.

## 2026-10-14

- Correct Knot’s directory listing to identify its published npm package, retaining the TypeScript and planned-test-runner caveats; update only its sitemap content date.

## 2026-10-13

- Help visitors to the Nuxyel and bend2-lsp listings compare editor/compiler setups with a contextual link to the Bend 2 editor guide; keep source actions primary and record the listings' content-change date in the sitemap.

## 2026-10-11

- Make article links and table-of-contents links visibly underlined in both themes with keyboard-focus outlines.

- Add a Bend 2 editor-tools guide comparing VS Code and language-server choices, with a contextual link from the introductory project guide.

## 2026-10-09

- Add a tested Bend 2 toolchain check to the project guide, helping readers recognize older HVM tutorials before trying a directory project.

## 2026-10-08

- Point production deployments at the renamed `builtwithbend` web and worker apps and document their private network.
- Let guide readers opt into the existing weekly Bend newsletter below the article, using the same configuration gate, consent copy, and double-opt-in flow as the directory.
- Add the weekly newsletter signup to every published project page, reusing the homepage form and double-opt-in flow.

## 2026-10-07

- Preserve separate IndexNow snapshots for deployment retries so artifact-name conflicts cannot block a rerun.

- Activate IndexNow after verified deployments and daily for new, removed or sitemap-date-changed public pages, with retryable checkpoints.

- Add a weekly Bend news/projects newsletter signup with email confirmation, accessible no-JavaScript forms, rate limiting and recoverable provider errors.


## 2026-10-06

- Correct Rowset and CiteGuild sponsor destinations and replace all four team sponsor placeholders with locally served official logos.

- Add same-category project links so visitors can keep exploring published builds without returning to the catalog.

## 2026-10-01

- Give the project submission page its own search description, explaining public links, human review, and account-free submission instead of repeating the directory homepage.

## 2026-09-30

- Link the homepage introduction directly to the existing five-project Bend 2 guide, while preserving the official language link and focused search/filter views. Reconcile SEO continuity with the released first-run hold and standing review waiver.

## 2026-09-29

### Removed

- Remove this repository's ReviewGate PR-review GitHub Actions workflow; retain application CI and deployment workflows.

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
with release sections grouped by ISO 8601 date headings (`## YYYY-MM-DD`).

## Types of changes

**Added** for new features.
**Changed** for changes in existing functionality.
**Deprecated** for soon-to-be removed features.
**Removed** for now removed features.
**Fixed** for any bug fixes.
**Security** in case of vulnerabilities.

## 2026-09-29

- Add privacy-safe public project/article analytics identities and bounded outbound project-link events; preserve sanitized routes and disable session replay. Establish non-secret SEO configuration with private research continuity.

## 2026-09-25

- Give unfiltered directory pagination its own canonical URL so later project pages are not treated as copies of the homepage. Preserve existing canonical handling for search, filters, and alternate sort orders.
- Added a navbar search with keyboard focus shortcut and filter preservation, plus a cached PostHog pageview total for the rolling last 24 hours.

## 2026-09-24

- Generate individual project share images on demand with fitted titles, descriptions, categories, and author credits.

- Add branded, self-hosted social preview images and consistent Open Graph/X metadata across public pages, including projects and guides.
- Fix sponsorship Checkout on Stripe accounts that enable Managed Payments by default.

- Add configurable R2 hosting for reviewed project thumbnails, with background imports, validated raster conversion, hosted URL/status API fields, bounded retries, and separate bucket credentials. R2 activation requires verified account access and runtime configuration.

- Add optional HTTPS project thumbnail URLs to ingestion, reviewed submissions, and admin; display previews on project cards and detail pages with broken-image fallback.

- Add anonymous $100 USD one-week sponsorship Checkout, with verified payment activation, automatic seven-day expiry, refund/dispute removal, and retry-safe fulfillment. Checkout stays closed until the dedicated Stripe account is configured.
- Add Blog to the main navigation on desktop and mobile, and remove Guides from the footer.

- Publish the first blog post, introducing Bend 2 through five source-checked directory projects.
- Include the blog index in the sitemap, use the configured public host for directory sitemap URLs, and give blog pages one description with theme-aware reading styles.

- Replace UUID project URLs with stable readable slugs; redirect existing public links and update the sitemap.
- Redesign the catalog with source tabs, a project-type sidebar, compact cards, and Rowset, CiteGuild, TastefulKit, and Djass sponsor links. Remove decorative eyebrows.
- Store GitHub stars and X likes; add minimum-count filters and popularity sorting, keeping unknown counts distinct from zero.
- Refresh public GitHub star counts daily through a bounded hourly worker job; allow observed X likes through the private ingestion API and admin.

## 2026-09-23

- Regenerate via hosted Djass job 34 with every feature enabled except DigitalOcean.
- Preserve the directory, moderation, admin ingestion API, and database while restoring AI, MCP/OAuth, S3, Stripe, blog/docs, analytics, monitoring, notifications, keyboard shortcuts, and ReviewGate.
- Keep public signup closed and remove implicit first-user admin promotion.
- Add a private Redis broker, Q2 worker and authenticated Qdrant service; verify worker revision readiness in deployment.
- Use project-scoped S3, PostHog and Sentry configuration; retain deferred Stripe activation.
- Upgrade MJML to remove reported npm vulnerabilities.
- Add the full Djass-generated Python dependency set, supporting agent references, and configured ReviewGate as a reviewed prerequisite to the full-feature integration.

- Create the non-root runtime home directory so Gunicorn can initialize its local control socket.
- Gate rolling updates on a local process/database healthcheck and require 12 consecutive live revision checks; cover mixed healthy/broken rollouts with regression tests.

- Generate through hosted Djass job 33 and specialize into Built with Bend.
- Add curated project/source models, search/filter/pagination, detail pages,
  anonymous submissions, private review queue, and superuser-only Ninja ingestion.
- Add responsive warm editorial UI, dark mode, accessibility controls, and sitemap.
- Remove public SaaS signup/billing and first-user promotion; store API key digests.
- Verify first-user privilege isolation and dark-mode secondary-action contrast.
- Deploy tested immutable main revisions to main CapRover using an app-scoped token.


- Keep all documentation publicly accessible without login or payment, with regression tests for anonymous and unpaid readers independently of product access controls.


- Use the SITE_URL repository variable for deployment notifications, matching the app setting name.

- Generate a unique public IndexNow key during project creation, include IndexNow unconditionally, and remove DigitalOcean deployment support.
- Include IndexNow verification and automated production-deploy notifications, activated by the INDEXNOW_SITE_URL repository variable.

- Separate user-facing README from TECHNICAL.md and AGENTS.md; add contributor guidance with a configured ReviewGate 5/5 requirement.

- Include ReviewGate reviews and maintainer rereviews that skip when the GitHub Actions OpenRouter secret is absent.

### Added
- Qdrant-enabled projects include a lazily initialized authenticated client,
  environment configuration, and focused connection tests.

### Changed
- Configured PostHog analytics now starts automatically for visitors and signed-in users, without an acceptance banner; legacy opt-outs are migrated before the first pageview, and account/checkout events no longer require consent cookies.
- Website docs are public, app-focused, and indexable. Operator guides live in repository-only `docs/maintainers/`; docs navigation is compact/responsive and only the hovered article link underlines.
- Public and authenticated pages now use a quieter, border-led design system
  with compact navigation, a single-column marketing hero, smaller controls,
  responsive settings and admin layouts, and consistent light/dark treatment.
- Keyboard shortcuts remain available when enabled without showing keycap
  badges in navigation.
- PostHog analytics now use opt-in consent, manual privacy-safe pageviews,
  bounded first/latest-touch attribution, optional first-party browser proxying,
  and profile-ID-based lifecycle events without email or raw URL properties.
- AI-enabled projects can separately opt into content-free Pydantic AI model
  and embedding performance spans.
- Logging now uses canonical dotted event names, binary outcomes,
  OpenTelemetry-style request/job/resource fields, and privacy-aware scalar
  context across console, JSON, and Sentry output.
- PostHog now receives a strictly allowlisted, fail-open clone of application
  logs through batched OTLP export when `POSTHOG_LOGS_ENABLED=True`.
- PostHog now records privacy-filtered MCP protocol and tool usage without
  argument values, tool responses, or exception payloads.
- Changelog entries now use date-based headings instead of version-based
  release placeholders.
- CI now runs parallel Python quality, frontend, and pytest jobs. Pytest uses
  `built_with_bend.test_settings` for local cache/media/email
  and Django Q2 isolation, strict markers, and slow-test duration reporting.
- Frontend assets now use Tailwind CLI plus Django staticfiles instead of a JavaScript bundler.
- AI-assisted development guidance now uses tool-neutral `AGENTS.md` files
  instead of agent-vendor-specific instruction files.
- Deployments now use one shared Docker image, one CapRover deploy workflow, and explicit `APP_PROCESS_TYPE` guards to choose server vs. worker at runtime.
- Align template runtimes on Python 3.14.5, Django 6.0.5, Node.js 24.15.0 LTS, PostgreSQL 18, and Redis 8.6.3.
- Sentry setup now includes release metadata, configurable tracing/profiling/log settings, logging breadcrumbs/events, and the `before_send` hook by default.
- Logging now uses plain Python `logging` call sites with explicit `extra={...}` structured fields, console output in development, structured JSON in production, and request correlation fields.
- Product AI dependencies now use `pydantic-ai-slim[openai]` for the
  OpenRouter-backed starter code instead of the full Pydantic AI meta-package.
- Transactional email logs now record template context keys/count only, avoiding context values that may contain verification codes or reset tokens.
- Frontend documentation now shows HTMX partial responses with explicit partial
  templates rather than unsupported template-fragment suffixes.
- Blog posts now render from repo-tracked Markdown files in `apps/pages/posts`
  instead of a database-backed blog model or internal admin API.

### Added
- Opt-in mutmut mutation testing for service and utility behavior kernels, with
  Django import-path handling, Makefile commands, and a documented survivor
  workflow.
- Schemathesis-powered API property tests that exercise the Django Ninja
  OpenAPI contract with test-owned authentication, including `make api-fuzz`
  for focused local runs.
- Hypothesis property-based testing, including a generated API-key round-trip
  invariant, Django database-test guidance, and seed-based failure reproduction
  commands.
- Local quality command contract in `docs/quality.md`, with Makefile targets
  for local CI, touched-area checks, frontend checks, migration checks, Django
  checks, pytest, static analysis, and typing visibility.
- No-Docker local terminal development path with `.env.terminal.example`,
  `terminal-*` Makefile targets, generated docs, and
  `.agents/skills/local-terminal-development`.
- PGSandbox MCP testing guidance, including `.agents/skills/pgsandbox-testing`
  and `make test-local-postgres` for disposable local Postgres checks.
- Alpine.js skill in `.agents/skills/alpinejs-django` covering Django template patterns, safe data passing, accessibility, and HTMX coordination.
- Django Ninja skill in `.agents/skills/django-ninja` covering API endpoints,
  schemas, routers, authentication, OpenAPI docs, and API tests.
- Django Q2 skill in `.agents/skills/django-q2` covering background tasks,
  schedules, `qcluster` workers, Redis broker defaults, testing, and ORM broker
  fallback.
- Django/HTMX coding-agent skill in `.agents/skills/django-htmx` covering
  server-rendered partial updates, forms, swaps, events, response headers, and
  Alpine.js coordination.
- CapRover deployment skill in `.agents/skills/caprover-deployment` covering split server/worker setup, per-app deploy tokens, API/CLI-only provisioning, and verification.
- Cross-agent Pydantic AI skills in `.agents/skills/` when `use_ai` is enabled.
- Fly.io deployment support with `fly.toml`, web and worker process groups, migration release commands, and `DATABASE_URL` support.
- HTMX, django-htmx middleware, Alpine.js, and frontend rules for Django-native interactivity.
- `ALLOW_SIGNUPS` environment flag (default `True`) to pause new email/social registrations while keeping existing user logins available.
### Removed
- Stimulus, Webpack, `python-webpack-boilerplate`, manifest loading, and generated Webpack configuration.
- Structlog, django-structlog, and structlog-sentry dependencies.

### Fixed
- S3-compatible media storage now includes the direct `boto3` runtime dependency
  required by `django-storages`.
- Local Docker Compose now waits for the frontend watcher to finish its first asset build, and `npm run watch` now keeps browser modules in sync while editing JavaScript.
- SEO metadata now uses project-scoped social tags/schema data, keeps private auth/app pages out of indexing, and limits blog listing/sitemaps to published posts.

## 2026-11-25

- Published a tested explanation of Bendoom’s random table and linked it from the language and proof guides.

## 2026-12-02

- Published a Bend 2 map lookup guide with tested presence and fallback controls, linked from the package-import guide.

## 2026-12-07

- Published a dated rerun of 17 proof files from Bend 2 formal-verification projects, linked from the language and proof guides.

## 2026-12-08

- Link the 19 formal-verification project listings to the guide that reruns and explains their proofs.
