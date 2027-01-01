# ClearWall Browser

A lightweight, local Manifest V3 extension for desktop Chromium browsers. ClearWall combines third-party ad and tracker network filtering with reversible page cleanup and optional YouTube skip controls. No account, API key or paid service is required.

**Version 0.3.0 · Native blocked-request counter · 60,182 listed domains · 7,132 browser rules · 1.5 MB ZIP**

> This is best-effort ad filtering, not a guarantee of an ad-free internet. YouTube non-skippable and server-inserted ads can remain.

## Download & install

**[Source preview v0.3.0 (ZIP)](./ClearWall-Chromium-v0.3.0.zip)** — unpacked extension and complete editable source. Native verification pending; on the creator's PC v0.3.0 showed ads and a zero counter. Not a verified release.

1. Download the ZIP and right-click → **Extract All**. Keep the extracted folder in a permanent location.
2. Open one of the following pages in the browser address bar:
   - Chrome: `chrome://extensions`
   - Edge: `edge://extensions`
   - Brave: `brave://extensions`
3. Enable **Developer mode** and click **Load unpacked**.
4. Select the extracted folder containing `manifest.json` (not the ZIP or a parent folder). If upgrading, disable the older copy first.
5. Review the extension's website-access permission and pin it from the browser's Extensions menu.

![Illustrated Chrome installation steps](./install-guide.png)

*Illustrated Windows installation guide from v0.2.0. The same steps apply to v0.3.0: use the newer ZIP above.*

## What it can do

| Feature | How it works |
|---|---|
| Network filtering | 60,182 unique listed domain entries from AdAway and a conservative EasyList subset, grouped into 7,132 browser-native rules. |
| Live blocked-request counter | Browser-native block count on the current page, starts at zero and increments only after actual network blocks. Toolbar badge uses the same count. |
| Page cleanup | Reversible CSS hides explicitly marked advertising containers. |
| YouTube sponsored cards | Hides recognized ad renderer elements outside the player. |
| Optional YouTube auto-skip | Clicks only the player's own visible, enabled Skip button when available. No seeking or spoofed ad completion. |
| Site exceptions | Allow a website and its subdomains if it needs unfiltered resources. |
| Per-feature controls | Pause all protection or toggle page cleanup, YouTube cleanup and auto-skip separately. |

## Interface

<img src="./ui-preview.png" alt="Version 0.3.0 popup showing zero blocked requests" width="340"> <img src="./counter-preview.png" alt="Version 0.3.0 popup showing three simulated blocked requests" width="340">

*Actual v0.3.0 popup HTML rendered in Chromium against mocked extension API responses of zero and three. Not live browser measurements.*

## Before / after

| Synthetic ad fixture | Same page with cleanup enabled |
|---|---|
| ![Synthetic fixture before cleanup](./fixture-before.png) | ![Synthetic fixture after cleanup](./fixture-after.png) |

*Real DOM/CSS test of a synthetic page; normal content remains visible. This is not a live YouTube or native network-filtering test.*

## Usage and troubleshooting

- Open the ClearWall toolbar popup to pause/resume. Use the site exception button if a page breaks, then reload it.
- For a missing manifest error, select the actual extracted folder that contains `manifest.json`.
- If your browser does not support unpacked Manifest V3 extensions, installation may be unavailable. Standard Chrome for Android cannot install this desktop package.
- The top counter shows browser-native blocked **network requests**, not unique ads. The count resets with navigation, and CSS cleanup, allowed requests and Skip clicks are excluded. Listed domains and rule count are shown separately.
- YouTube may restrict playback when ad blockers are enabled. Its [ad-blocking policy](https://support.google.com/youtube/answer/14129599) explains the service's position. Non-skippable and same-stream ads, cached or new requests, first-party ads and unsupported pages may still show.

## Privacy

The extension does not send browsing data, collect analytics, read passwords, or require an account. Network rules run in the browser and the top-page content script uses clearly marked ad elements. Website access is needed for cosmetic filtering and visible Skip controls. Preferences and user-entered exceptions stay in local browser storage. The feedback permission reads the numeric browser badge for the active tab only; ClearWall does not collect or store matched request URLs or history.

## Source and verification

The ZIP contains `manifest.json`, `background.js`, `content.js`, `content.css`, `popup.*`, bundled rules, source-list provenance, build tool, tests and installation notes. Extract it, then run:

```bash
python tools/build_rules.py
python tests/static_qa.py
node tests/background_qa.js
```

39 checks passed: 15 static checks, 9 background API mock checks and 15 actual Chromium DOM/popup fixture checks (including zero, simulated count increments, reset and unavailable state). The original native browser extension test could not run in the build environment because the browser's internal socket was blocked. The creator reported v0.2 was running, but v0.3 showed ads and a zero counter across the websites tried; independent live-site coverage is unverified. Native Chromium CI is pending and runs controlled HTTPS fixtures, including actual DNR requests and native badge increment/reset. No live YouTube ad guarantee. Test harness notes in `QA.md`.

ZIP SHA-256: `da0d8d6a1e3e8c940b69381f8f2cb852e7d40f9bf82a009ce685f68571c24ece`

## Credits & licensing

- [AdAway contributors](https://github.com/AdAway/adaway.github.io) — [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
- [EasyList contributors](https://github.com/easylist/easylist) — the adapted literal-host subset is distributed under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), with upstream source and attribution in the ZIP. See the [upstream license](https://easylist.to/pages/licence.html).
- No affiliation with the upstream projects, Chrome, or YouTube.

This project is a free, inspectable source preview. Third-party licensing terms remain in effect.
