# ClearWall Browser

A lightweight, local Manifest V3 extension for desktop Chromium browsers. ClearWall combines third-party ad and tracker network filtering with reversible page cleanup and optional YouTube skip controls. No account, API key or paid service is required.

**Version 0.3.1 · native Chromium fixture verified · Native blocked-request counter · 60,182 listed domains · 7,132 browser rules · 1.5 MB ZIP**

> This is best-effort ad filtering, not a guarantee of an ad-free internet. YouTube non-skippable and server-inserted ads can remain.

## Download & install

**[Download v0.3.1 (ZIP)](./ClearWall-Chromium-v0.3.1.zip)** — unpacked extension and complete editable source. v0.3.1 fixes the popup hostname fallback without requesting additional permissions. Native controlled Chromium regression passed; live-site coverage and in-place upgrade on the creator's PC are not verified. The previous v0.3.0 showed ads and a zero counter on the creator's PC.

1. Download the ZIP and right-click → **Extract All**. Keep the extracted folder in a permanent location.
2. Open one of the following pages in the browser address bar:
   - Chrome: `chrome://extensions`
   - Edge: `edge://extensions`
   - Brave: `brave://extensions`
3. Enable **Developer mode** and click **Load unpacked**.
4. Select the extracted folder containing `manifest.json` (not the ZIP or a parent folder). If upgrading, disable the older copy first.
5. Review the extension's website-access permission and pin it from the browser's Extensions menu.

![Illustrated Chrome installation steps](./install-guide.png)

*Illustrated Windows installation guide from v0.2.0. The same steps apply to v0.3.1: use the newer ZIP above.*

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

The extension does not send browsing data, collect analytics, read passwords, or require an account. Network rules run in the browser and the top-page content script uses clearly marked ad elements. Website access is needed for cosmetic filtering and visible Skip controls. Preferences and user-entered exceptions stay in local browser storage. The feedback permission reads the numeric browser badge for the active tab only; if the popup cannot read the active tab URL, an extension-owned top-frame content script returns just the hostname to the popup, with no additional permissions; ClearWall does not collect or store matched request URLs or history.

## Source and verification

The ZIP contains `manifest.json`, `background.js`, `content.js`, `content.css`, `popup.*`, bundled rules, source-list provenance, build tool, tests and installation notes. Extract it, then run:

```bash
python tools/build_rules.py
python tests/static_qa.py
node tests/background_qa.js
```

39 checks passed: 15 static checks, 9 background API mock checks and 15 actual Chromium DOM/popup fixture checks (including zero, simulated count increments, reset and unavailable state). The original native browser extension test could not run in the build environment because the browser's internal socket was blocked. The creator reported v0.2 was running, but v0.3 showed ads and a zero counter across the websites tried; independent live-site coverage is unverified. [Native v0.3.0 CI](https://github.com/satyamk86480-bit/clearwall-browser/actions/runs/53121980741) proved two shipped-domain requests blocked before reaching the controlled HTTPS server, native badge 0→1→2/reset, pause and exception behavior. The popup failed because the site URL was unavailable without an active-tab grant in the automated test. v0.3.1 adds a private same-extension top-frame hostname fallback. [Native v0.3.1 CI passed](https://github.com/satyamk86480-bit/clearwall-browser/actions/runs/53122265696): real server receipts for allowed controls and no receipts for covered blocked requests, native badge 0→1→2/reset, reopened popup reading the original site tab 0→2→0→1 despite the missing tab URL, pause/allowlist, and a synthetic YouTube enabled Skip control. Clean profile; no live YouTube ads or physical Windows PC tested. No live YouTube ad guarantee. Test harness notes in `QA.md`.

v0.3.1 ZIP SHA-256: `67c504ad9238bd1276630ab9e30aeab61fc244d6dbfd34edfe3c58dd9b80afd8`

## Credits & licensing

- [AdAway contributors](https://github.com/AdAway/adaway.github.io) — [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
- [EasyList contributors](https://github.com/easylist/easylist) — the adapted literal-host subset is distributed under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), with upstream source and attribution in the ZIP. See the [upstream license](https://easylist.to/pages/licence.html).
- No affiliation with the upstream projects, Chrome, or YouTube.

This project is a free, inspectable source preview. Third-party licensing terms remain in effect.
