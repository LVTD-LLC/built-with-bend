# Built with Bend design system

A warm, editorial project catalog inspired by shipwithjev.com, using original
branding and copy. Clean cards, source badges, compact filters, and a useful honest
empty state. No fabricated entries, audience counts, or sponsorship prices.

## Tokens

- Background #fbf8f4, ink #3d3935, muted #706860, terracotta accent #ba442b.
- Card #fffdf9, soft surface #f1ece4, border #e5ddd4.
- Dark equivalents are defined under html[data-theme=dark] in site.css.
- System sans-serif for UI. The folded-b signature pairs a terracotta mark with an outlined Instrument Serif wordmark. Use the cream signature on dark surfaces.
- Container 1440px; desktop side padding 40px, mobile 16px.
- Small 5–7px corners, simple borders, no shadows or decorative gradients.

Reusable styles live in frontend/src/styles/site.css. No external font or tracker
requests. JavaScript is optional; search, filters, pagination, and submission all
work through server-rendered forms. The theme toggle persists locally when storage
is available. Keep focus rings, skip link, visible labels, reduced-motion handling,
and equivalent light/dark readability. Test at 390px and 1440px and with long content.


## Catalog layout

Source pills sit above the results, with project-type links in the left sidebar
and the team sponsor block directly underneath. Keep source/type/search/count
filters combinable and URL-addressable. Use compact bordered cards, subdued
source footers, and restrained category colors. No decorative eyebrows. On narrow
screens the type and sponsor sections share a compact two-column area above the
source tabs. Counts come from published records; unknown popularity stays blank.

## Blog

The unfiltered first directory page introduces the existing Bend 2 project guide
with an underlined, theme-aware link below the hero description. Keep the official
language link and leave filtered/search/paginated views focused on the catalog.

Expose Blog in the main navigation on desktop and mobile. Guides are not linked
from the public footer; existing documentation URLs remain available.

The blog index is titled "Bend 2 tutorials and guides" and groups posts by reader
task, in the order set by `GUIDE_GROUPS` in `apps/pages/services.py`. Posts without
a group show first, under Latest.

Keep long-form posts in a centered reading column. Blog prose, metadata and
listing hover states use the directory color variables in both themes. The
article template supplies the H1; Markdown bodies start below it.
Keep in-article links underlined and accent-colored, including the table of
contents, with a visible keyboard-focus outline in both themes. Tables scroll
sideways when a phone is too narrow for them; words in cells are never split.

## Project thumbnails

Project cards and detail pages are text-first: do not render project screenshots
or thumbnail previews. Keep stored images and social-sharing metadata available
for sharing, and retain existing owner avatars.

## Header utilities

Keep project search in the shared header, with an accessible label, submit button
and Cmd/Ctrl-K focus shortcut. On small screens the traffic label and search wrap
below the brand/navigation without horizontal overflow. Traffic is a real cached
24-hour pageview aggregate, hidden when unavailable; no simulated live audience.

## Related project browsing

Detail pages offer up to three published builds of the same type below the sources.
Use a compact text list with a title and short description, shared theme tokens,
and visible keyboard focus. Do not imply a quality ranking or add nested cards.
For source-reviewed Bend 2 identities, prefer two reviewed Bend 2 peers while
retaining the next entry in the full category browse ring. Classic and
unclassified builds remain reachable; other listings keep their original order.
The evidence and identity contract live in [related project discovery](docs/seo/related-projects.md).

## Newsletter

The first, unfiltered directory page has a compact weekly Bend newsletter signup
between the hero and catalog. Keep it secondary to browsing, with a visible email
label, native form, consent copy and privacy link. Stack input/button on phones;
use the same light/dark tokens. Hide it until the double-opt-in list is configured.

Project detail pages reuse the newsletter signup below related builds. Stack the
copy above the form in the narrower reading column, preserving the same configured
list gate, consent copy, and native submission flow as the homepage.

Blog posts reuse the same optional signup after the complete article, outside the
prose block. Keep reading and project links primary; never gate the guide.

The dedicated `/newsletter/` page puts signup above a quiet, date-led issue list.
Use the directory reading width, native links, visible keyboard focus and shared
light/dark tokens. Preserve useful empty/error states and paginated archives.

## Compatibility results

`/compatibility/` groups our dated test results by status for one Bend release, in
plain tables with quiet rules between rows. Tables scroll inside their own box on
phones. Listings with a result show one line under the author that links to its
group. State what was run and on which day; "works" never means the whole project.
Results live in `apps/directory/compatibility.py`; rerun the projects before
changing the Bend version there.

## Contextual guides

Project listings covered by an editorial guide may link to it below the original
sources and above related builds. Use a short task-oriented heading, explanatory
copy, and an underlined theme-aware link. Keep this curated rather than assigning
a guide to an entire category; project/source actions stay primary.

The JendHub and Bend Packages listings link to the checked package-import walkthrough
after their original sources. Bind that connection to each listing’s repository,
not its category, and retain the worked example’s compiler/compatibility limits.

The exact-repository HTTP Server listing offers a separately checked official local
demo after the original sources. Keep its local-only scope and failed proof-check
boundary visible; original project actions and compatibility warning stay primary.

The exact-repository Bend, Explained listing offers a short no-install exercise
after its original sources. Keep the demo link and guide link underlined, preserve
the ordinary-checker/version limits, and leave the optional LLM feature separate.

The exact-repository Bend 2 for Neovim listing offers a source-reviewed first-use
section after its original sources. Separate editing-only use from compiler-backed
commands, and distinguish Neovim 0.11 installation choices from experimental
0.12+ vim.pack. Keep the untested-install and compiler-matrix limits visible.

## Reviewed browser workshop profile

The pocket-workshop listing keeps standard catalog actions and typography. Its focused description and app/breadcrumb metadata apply only to the reviewed slug, repository and website identity; other listings retain their metadata. Do not label the compiler pin as the application version or add invented ratings.

## Checked Bendo first use

The exact-repository Bendo listing offers a compact, source-linked native hello
path after original sources. Use the existing project-guide typography and focus
styles. Keep checkout-only scaffolding, the pinned compiler and smoke-test limits
visible; do not imply production or proof certification.

Contextual guide command blocks use the soft surface and ink tokens, a compact
monospace size, horizontal scrolling within the block, and visible keyboard focus.
Long commands must not widen the page on mobile.

The exact-repository ezmcp listing adds a checked stdio demo after original sources.
Reuse project-guide command blocks and public source-link analytics; keep the native
compiler pin, expected JSON response and untested-client boundary visible.

## MyLSM source progression

The exact-repository MyLSM listing offers a source-reviewed release and example
path after original sources. Reuse project-guide typography and native ordered
links with numbered markers and spacing; keep text, binary and snapshot tasks distinct. Preserve the older dated
catalog overview and make upstream-versus-independent validation explicit.
