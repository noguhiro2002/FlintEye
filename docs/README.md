# FlintEye documentation

[日本語](README.ja.md)

[Project home](../README.md)

For version 1.2.0, start with [installation and upgrades](INSTALL.md), then [connect a camera](USER_GUIDE.md#add-cameras). See [GitHub Releases](https://github.com/noguhiro2002/FlintEye/releases) for downloads and version-specific release notes.

- [Known issues and verification limits](KNOWN_ISSUES.md)
- [Contributing](../.github/CONTRIBUTING.md)
- [Report a security issue privately](../.github/SECURITY.md)

## Use FlintEye

- [Install on Windows, macOS, or Linux](INSTALL.md)
- [Uninstall by OS and installation method; keep or erase data](STOP_AND_UNINSTALL.md)
- [Add cameras, watch live video, and manage recordings](USER_GUIDE.md)
- [Preview 10 illustrated first-run guide (Japanese)](PREVIEW_10_FIRST_RUN.ja.md)
- [Hardware encoding and troubleshooting](USER_GUIDE.md#video-encoders)
- [Monitoring indicators, pause/resume and desktop startup](MONITORING.md)
- [Docker Compose](DOCKER.md)
- [Server deployment, HTTPS/LAN access, storage, and systemd](DISTRIBUTION.md)

## Develop and distribute

- [Run from source](MANUAL_INSTALL.md)
- [Build packages and publish releases / GHCR](RELEASING.md)
- [Build and verify a local DMG on an M1 / Apple Silicon Mac](LOCAL_MACOS_BUILD.md)
- [Final checks on your own computers](ACCEPTANCE.md)
- [Automated install, real API/GUI, uninstall and reinstall checks](INSTALLATION_QA.md)
- [GitHub Actions and pre-push test inventory](testing/CI_ACCEPTANCE.md)
- [Device checks for 1.2.0](RELEASE_CHECKLIST_1_2_0.md)
- [License and permitted uses](LICENSING.md)
- [Environment reference](advanced/ENV_OPTIONS.md)

## Advanced reference

Commands in these guides are for source installations and standalone tools.
Packaged FlintEye manages its own MediaMTX configuration and recording retention.

- [Camera tools and troubleshooting](advanced/CAMERA_TOOLS.md)
- [Multiview, standalone MediaMTX recording, NTP and latency](advanced/MEDIA_OPERATIONS.md)
- [API, authentication and logging](advanced/API.md)
- [Frontend development](advanced/DEVELOPMENT.md)

## Historical test reports

- [Preview 11 Linux USB tests (Japanese)](testing/PREVIEW_11_USB.ja.md)
- [Preview 10 documentation audit (Japanese)](testing/PREVIEW_10_DOCUMENTATION_AUDIT.ja.md)
- [Preview 10 test plan (Japanese)](testing/PREVIEW_10_PLAN.ja.md)
- [Preview 8 findings (Japanese)](testing/PREVIEW_8_FINDINGS.ja.md)
