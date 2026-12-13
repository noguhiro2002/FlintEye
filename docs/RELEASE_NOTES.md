# FlintEye v1.2.0

[日本語](RELEASE_NOTES.ja.md)

<!-- build-metadata -->

<a id="changes-in-this-version"></a>
## What's in FlintEye 1.2.0

- **Monitor cameras from your browser.** Add USB and IP cameras, arrange Multiview tiles and play or download completed recordings. Camera audio is optional and starts muted in Live View. [User guide](USER_GUIDE.md)
- **Choose H.264 encoders independently** for USB inputs and Multiview. Auto tests available hardware. Choose `libx264` for CPU encoding. Windows x64 now passes NV12 frames directly to Intel Quick Sync (`h264_qsv`), fixing the Direct3D texture allocation error observed on Intel Iris Xe. [Encoder guide](USER_GUIDE.md#video-encoders)
- **Keep footage leading up to equipment events.** Create a dedicated event token in **Settings → Advanced → Integrations & API → Event recordings**. Ordinary monitoring API keys are managed separately. [Event recordings](USER_GUIDE.md#event-recordings)
- **Connect over a LAN or VPN.** Enable HTTPS and trust the installation's certificate on each viewing device. [Connection guide](LAN_ACCESS.md)
- **Control recording and storage.** Stop monitoring, resume it or quit from the desktop. Choose retention limits and keep previous recording locations available. [Monitoring controls](MONITORING.md)

## Upgrade from a preview

Choose **Quit FlintEye** and back up your profile, inventory and recordings. Download the assets for `v1.2.0`. The 1.2.0 previews share the same numeric package filenames. Use the matching installer script for a same-version Linux reinstall. Check the full release and source commit in **Information → System**. [Installation and upgrades](INSTALL.md#update-and-remove)

Use the same Compose project and data volume when updating a server. [Docker upgrade and rollback](DOCKER.md#update-and-rollback)

## Downloads

Download the installer for your system from this release's Assets:

| Computer | Installer |
| --- | --- |
| Windows x64 / ARM64 | `FlintEye-1.2.0-windows-amd64-setup.exe` / `FlintEye-1.2.0-windows-arm64-setup.exe` |
| macOS Intel / Apple Silicon | `FlintEye-1.2.0-macos-amd64.dmg` / `FlintEye-1.2.0-macos-arm64.dmg` |
| Ubuntu / Raspberry Pi OS (64-bit) | `FlintEye-1.2.0-linux-amd64.deb` / `FlintEye-1.2.0-linux-arm64.deb` |
| Rocky Linux | `FlintEye-1.2.0-linux-amd64.rpm` / `FlintEye-1.2.0-linux-arm64.rpm` |

Windows packages have no publisher signature. macOS uses an ad-hoc integrity signature without Developer ID signing or notarization. Allow the app on first launch if macOS prompts you. [OS confirmation instructions](INSTALL.md#unsigned-packages)

All eight physical-device checks passed on [Preview 13](https://github.com/noguhiro2002/FlintEye/releases/tag/v1.2.0-preview.13). The owner accepted those results for this release. These checks were not repeated on the stable build. [Device results and changes](RELEASE_CHECKLIST_1_2_0.md#120-device-test-build)

`QA-RESULTS.json` covers automated checks on the stable build. It identifies macOS cases requiring manual approval. The `device_acceptance` section in `distribution-manifest.json` records the separate device decision. [Known issues](KNOWN_ISSUES.md)

Use `SHA256SUMS` to verify the attached files. `build-manifest.json` records the original build. `distribution-manifest.json` identifies the published files, source and documentation revisions, and container digests. The release includes corresponding sources, license notices and English and Japanese guides.

`documentation.zip` includes the [Windows and macOS runtime notices](licenses/README.md).

## Container

Use `ghcr.io/noguhiro2002/flinteye:1.2.0` for `linux/amd64` or `linux/arm64`. Use `compose.yaml` for Linux Docker Engine or `compose.desktop.yaml` for Docker Desktop. [Docker guide](DOCKER.md)

Review the [container package advisories](INSTALLATION_QA.md#container-advisories) before deploying. The build scan reported 3 Critical and 33 High CVEs with no fixed versions listed.

## License

Individuals and nonprofit or for-profit organizations, including universities, public research institutes and companies, may use and modify FlintEye for personal or internal purposes. Providers may charge for installation, configuration, modification, operation and maintenance on customer-owned or customer-controlled infrastructure, including the customer's contracted cloud environment, and provide necessary copies without charging for FlintEye itself. Selling FlintEye or a modified version, including a software fee in a bundle, or providing a paid hosted service requires a separate license. The English LICENSE is authoritative; third-party rights and grants for earlier versions remain unchanged.
