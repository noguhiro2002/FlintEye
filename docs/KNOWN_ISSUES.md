# Known issues and troubleshooting

[日本語](KNOWN_ISSUES.ja.md) · [Documentation](README.md)

## Current limitations

- Windows installers have no publisher signature. macOS packages use ad-hoc signing and may need first-launch approval. See [OS confirmation](INSTALL.md#unsigned-packages).
- Hardware encoders depend on the graphics driver and camera mode. On an M1 Mac with a Logitech C615, the user observed frozen video or horizontal bands at a higher capture setting. Video worked at 1280×720 and 15 fps with VideoToolbox. The cause remains unconfirmed. [Troubleshooting](USER_GUIDE.md#video-encoders)
- The 1.2.0 Linux images contain Debian packages with [unresolved advisories](INSTALLATION_QA.md#container-advisories). Review the build reports before deployment.
- A conflicting settings edit stays on screen. Copy any edits you want to keep before discarding the draft and loading the latest settings.
- The Web UI is in English. A recording timeline and bulk export remain deferred.

For support, share the version and commit from **Information → System**, your OS and reproduction steps in [Issues](https://github.com/noguhiro2002/FlintEye/issues). Review diagnostic files before sharing. Keep credentials, camera URLs, setup tokens and private footage out of reports. Use the [private channel](../.github/SECURITY.md) for security reports.

## Validation

[Installation checks](INSTALLATION_QA.md) use synthetic media. The [device checklist](RELEASE_CHECKLIST_1_2_0.md) covers physical cameras, desktop controls, LAN clients and continuous operation. The [device QA follow-up](DEVICE_QA_FOLLOWUP.md) documents earlier findings.

The table below describes fixes from the November 2026 browser review.

## Changes from the review

| Review findings | Behavior in the updated source |
| --- | --- |
| 1, 2, 13, 25 — Settings drafts and loading | Navigation, Refresh and both Discard actions confirm before dropping unsaved form or JSON edits. Separate device/account operations require existing changes to be saved or discarded. Advanced JSON has an accessible label and its own dirty state; replacing it warns about unsaved form changes. Status no longer understates changes with an incomplete count. Failed USB discovery leaves other settings available. Missing configuration is shown as unavailable rather than populated with default status claims. |
| 19, 21, 22, 23, 24 — Camera identity and inspection | Switching cameras isolates PTZ state. Removed or edited drafts reject stale inspection responses. New camera paths are unique and duplicate/empty paths are rejected before saving. A failed inspection clears the previous success. Inspection presents an explicit **Apply recommended FPS** action instead of changing settings automatically. |
| 3 — Authentication | An unavailable authentication endpoint shows an error and **Retry connection**, rather than claiming public access. Requests have bounded waits, except for the native folder picker, which waits for the user. |
| 16, 18 — Recording player | Opening the player moves focus inside, keeps keyboard navigation inside, makes background controls inert, and restores focus on close. Play controls identify their recording. |
| 17, 20 — Recording queries | Reversed date ranges show an inline error without sending an invalid query. Recordings and stream filters load independently; a failed filter request does not hide available footage. Retained results are identified as previous results while filters change or a refresh fails. |
| 6, 7, 26 — Live View and Multiview | Polls run sequentially and outdated responses are ignored. A removed selection falls back to an available source. Loading, service failure and genuinely empty configuration have distinct messages. |
| 4, 5 — Small screens | Headers, controls, camera cards and tables wrap or shrink at narrow widths. Long names and URLs no longer force the page wider. Mobile navigation takes only the height its content needs. |
| 8 — Settings search | Encoder is included. Search describes its scope as settings categories and common keywords, rather than promising every field. |
| 9, 10 — Setup and sign-in | Setup fields use a spaced vertical layout, FlintEye branding and visible password requirements. Mandatory sign-in does not show a Back action with no destination. |
| 11, 12 — Accessible state and contrast | Navigation exposes its current page; camera and Multiview selectors expose their selected state. Camera controls are separate from the selection button. Small PTZ explanatory text has stronger contrast. |
| 14, 15 — Guidance and empty states | Opening the guide no longer decorates a different page as if it were active. Empty camera/output/recording states explain the situation; empty recording lists omit pagination. |
