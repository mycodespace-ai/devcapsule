# Intake: The Files Page Should Let The User View An HTML File

Delivered 2026-12-07 by `maintenance`, at the product owner's direction,
given in the maintenance session while verifying `v0.3.1-rc6`: "put it as a
backlog entry. It is very important though that the user sometimes wants to
view an html file, this is a trivial expectation from a file browsing
interface, for example: github".

## What Is Being Handed Over

One proposed backlog entry: the web console's Files page lets the user view
an HTML file of the project as a rendered page, not only as its source.

Proposed priority: `wanted`. The owner called it very important and gave no
release; the priority and the release placement are `project-management`'s
and the owner's to set. Proposed owner for implementation:
`capsule-webconsole`, whose goal covers the console's pages.

## Observation

The owner opened a built page of the website from the Files page, with the
`v0.3.1-rc6` executable:

```text
http://127.0.0.1:33151/api/project/raw?path=website%2F_site%2Fdocs%2Findex.html
```

The browser shows the file's HTML source as plain text.

## Why It Is A Backlog Entry And Not A Bug

The behavior is deliberate and no promise is broken, so *Bug Or Feature*
gives a backlog entry.

- `raw_content_type` in `devcapsule-webconsole/devcapsule_webconsole/app.py`
  states "HTML is served as plain text".
- `RAW_SECURITY_HEADERS` in the same file puts
  `Content-Security-Policy: sandbox; default-src 'none'; style-src 'unsafe-inline'`
  and `X-Content-Type-Options: nosniff` on every raw response.
- `docs/sessions/web-console.md`, the **Files** bullet, promises "Videos,
  audio, PDFs, images, and plain-text source or configuration files open in
  the browser". HTML is not in the list.

The reason for the present behavior is isolation: a project's HTML rendered
on the console's origin could run script with the console's token cookie.

## What The Design Has To Answer

Serving the file as `text/html` from the raw route is not enough. Under the
raw route's policy the page would have no scripts, no external style sheets,
no images and no fonts, and its relative links would lead to raw addresses
with a query string, which do not resolve to the neighboring files.

1. What "view" means: one file rendered alone, or a directory browsed as a
   site with its assets and links working. The owner's example was a built
   site under `website/_site/`.
2. How the rendered content is kept away from the console's token: a
   sandboxed frame in the Files page, or a separate origin or port for
   served content.
3. Whether the source view stays reachable beside the rendered view, as on
   GitHub.
4. Whether scripts in the viewed file run.

Three shapes were named in the session and none was chosen: a static preview
route that serves a chosen directory as a site on its own origin; a sandboxed
frame viewer for single files; no change, with `scripts/website.sh preview`
for the website.

## Related

- [The Files-page video bug](../../bugs/devcapsule/2026-11-10-console-video-opened-from-files-does-not-play.md),
  closed 2026-12-07, is the same route and the same policy. Its fix kept the
  raw route unchanged and gave the Files page a player of its own; an HTML
  view may follow the same arrangement.
- That record lists PDF under *Not verified*: whether Chrome's PDF viewer
  loads under the raw route's `sandbox` was never checked.
