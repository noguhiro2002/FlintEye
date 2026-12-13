# Required device checks before stable distribution of 1.2.0

[日本語](RELEASE_CHECKLIST_1_2_0.ja.md) · [Development QA](DEVELOPMENT_1_2_0.md) · [LAN trust guide](LAN_ACCESS.md)

**Stable distribution requires eight accepted device results and a passing build for every supported OS and CPU.** Normally the results must cover the same commit. The owner approved one exception for the 1.2.0 build below. A failed or pending gate still blocks publication. A development preview may disclose pending results and must not become Latest.

## 1.2.0 device test build

Use [build 49064499190](https://github.com/noguhiro2002/FlintEye/actions/runs/49064499190) at commit `f3d1d4e4fa5f6a371b98f2d3110e7f2db0ca821e`. Sign in to GitHub to download `release-bundle` under **Artifacts**. See [local installation](DEVELOPMENT_1_2_0.md#validate-the-one-command-installer-before-publication) for the native package and container commands.

On December 13, 2026, the owner accepted all eight [Preview 13 results](#preview-13-device-results) for this build only. The device tests, including the 24-hour run, were not repeated on the stable build. The [changes since Preview 13](https://github.com/noguhiro2002/FlintEye/compare/b102795cf4b4502188de9d4e3ffbd66c9c3a6e53...f3d1d4e4fa5f6a371b98f2d3110e7f2db0ca821e) cover the release identity and update channel, help links, UI and installer messages, Compose tags, documentation, packaging checks and tests. Camera capture, encoding and recording logic are unchanged.

The original build's `QA-RESULTS.json` reports the automated checks at build time. The documentation inside the Actions artifact includes the preceding Preview 13 record. For the current device results, use the [acceptance record on main](https://github.com/noguhiro2002/FlintEye/blob/main/packaging/acceptance-1.2.0.json) and verify its commit before interpreting any result.

## Preview 13 device results

On December 13, 2026, the owner reported that all eight device checks passed on [Preview 13](https://github.com/noguhiro2002/FlintEye/releases/tag/v1.2.0-preview.13), commit `b102795cf4b4502188de9d4e3ffbd66c9c3a6e53`. This report covers Windows startup and removal, native controls and accessibility, PC and mobile LAN, cameras and the 24-hour run, Linux and Docker Engine, and Docker Desktop. [Build results](https://github.com/noguhiro2002/FlintEye/actions/runs/48934944564) · [Public installation checks](https://github.com/noguhiro2002/FlintEye/actions/runs/48944461872)

The [acceptance record](../packaging/acceptance-1.2.0.json) identifies the distribution commit and the actual device-test commit separately. The worksheets below are blank templates for direct testing.

## Use the exact QA build

| Field | Required value or record |
| --- | --- |
| Release / application | `v1.2.0` / `1.2.0`, channel `stable` |
| Tested application commit | Copy the full SHA from `build-manifest.json` and compare with **Information → System** |
| Build | Record the [Build release](https://github.com/noguhiro2002/FlintEye/actions/workflows/build-release.yml) run ID and the SHA-256 of the exact artifact used |
| Package identity | Record the package filename and its matching `SHA256SUMS` value; confirm `build-manifest.json` and Information agree |
| Environment | Date, tester, device, OS/build, CPU, browser/version, install method, install/data paths, actual API address/port, camera model/resolution/fps |
| Results | For each operation, record expected behavior, observed behavior, Pass / Fail / Not tested, and an evidence reference |

Use dedicated test profiles, recording folders and container volumes. Retained-profile tests use a backed-up test profile. Do not attach passwords, setup tokens, private keys, private configuration backups or personal footage to public evidence. Disk-full, deletion, abrupt-stop and power-loss tests use disposable data; simulate power loss in a VM rather than switching off a computer containing user data.

The required desktop device coverage includes Windows x64, an M1 Mac and Linux x64. Run the listed PC/mobile browser combinations below as well. Record other OS/CPU targets separately; a successful ARM64/Intel build alone does not establish device acceptance for that target. Follow the documented OS approval for these community packages; Developer ID signing/notarization remains deferred.

Test both the standalone package and the one-command installer using these same files. Before GHCR publication, load the matching verified `containers/container-amd64.tar.gz` or `containers/container-arm64.tar.gz` and use the local image tag described in the [development guide](DEVELOPMENT_1_2_0.md).

## Windows and M1 Mac

Verify `SHA256SUMS` and install the package from `release-bundle/public`. Verify **FlintEye 1.2.0 · stable** and the build commit in **Information → System**. From the extracted bundle directory, compare these commands with a standalone installation.

- Windows PowerShell · `.\public\install.ps1 -Version 1.2.0 -PackageDirectory .\public`
- macOS Terminal · `bash public/install.sh --version 1.2.0 --package-directory public`

- [ ] Upgrade from Preview 13 using a backed-up test profile. Check that existing recordings play and that the saved cameras, accounts and monitoring preference survive.
- [ ] On Windows x64 with Intel Iris Xe, use **Refresh encoders**. Verify `h264_qsv` in **Active encoder** for USB and Multiview. Check advancing timestamps and new recordings. Repeat with `libx264`.

- [ ] On a fresh desktop profile, choose the administrator password directly in the browser. Close that tab before setup completes and resume with **Open FlintEye** or by launching the app again. Confirm manual guidance on a Docker/systemd setup. Confirm that a retained profile still signs in.
- [ ] From a separate LAN or VPN device, use the active HTTPS address and verify the connection after trusting the CA. Verify the restart message and the displayed source IP when a client is outside the allowed ranges. Check error `10048` with a disposable port conflict and remove that conflict before continuing.
- [ ] Add a real USB camera using 1080p/30 fps MJPEG when supported. Confirm its video and that USB audio options appear by its own settings. From the LAN administrator session, add a separate IP camera, reload Settings, and confirm it is saved. At a narrow window width, reach all IP-camera controls.
- [ ] Open each camera in Live View and confirm both appear together in Multiview. Remove and re-add each camera while observing the other stream. Play and download a recording, including one with audio enabled.
- [ ] Send a test equipment event while a camera is recording. Confirm the saved clip covers the requested interval, plays in **Recordings → Event recordings**, and remains in the configured event folder after loop retention runs.
- [ ] Inspect a device with ONVIF PTZ and enable the detected controls. Check movement and release on a test camera. Change the USB and IP camera display names using Japanese text, then confirm the same streams and existing recordings still play.
- [ ] Compare the desktop menu and Dashboard during Stop and Retry Stop. With test data, interrupt recording storage and recover it, then verify Start resumes monitoring. Confirm Force quit stops FlintEye and its child processes while completion is pending.
- [ ] Quit and verify that the API, child processes and camera indicator stop. Uninstall and confirm a retained-profile reinstall can still use the account, settings and recordings. Check for macOS Screen Recording prompts and verify the FlintEye icon in Finder and the Dock.

## Gate summary worksheet

Fill in Pass / Fail / Not tested and evidence only after performing the checks. A checked subitem does not pass the whole gate if another required subitem remains untested.

| Gate in the acceptance record | Coverage | Result | Evidence |
| --- | --- | --- | --- |
| `windows-owner-startup` | Original Windows startup failure and both install routes | Not tested | |
| `windows-owner-removal` | Original Windows removal failure and cleanup | Not tested | |
| `native-menus-and-accessibility` | Physical Windows/M1/Linux controls and accessibility | Not tested | |
| `lan-pc` | Separate Windows/macOS/Linux PCs over HTTPS | Not tested | |
| `lan-mobile` | iPhone, iPad and Android | Not tested | |
| `physical-cameras-and-long-run` | Two USB cameras, recovery and 24 hours | Not tested | |
| `linux-native-and-docker` | Linux packages, SSH/systemd and Docker Engine | Not tested | |
| `docker-desktop-host-video` | Actual Windows/macOS host browsers | Not tested | |

## 1. Windows startup — `windows-owner-startup`

- [ ] On the Windows computer that reported WinError 2, compare the EXE installer and local-artifact one-command installation from the exact same build. No separate Python, Node.js, Git, FFmpeg or MediaMTX installation is required.
- [ ] Repeat with a fresh profile, retained configured profile, and interrupted initial setup. Initial setup versus normal login is correct, and existing passwords/settings/recordings survive the retained-profile case.
- [ ] Check a changed installation directory, paths with spaces/non-ASCII characters, and launch from a different working directory. Duplicate launch does not create a second server.
- [ ] Select a real USB camera. Bundled MediaMTX starts, Live View shows video, a completed recording plays/downloads, and Quit closes the owned API/media processes. No repeating blank console windows appear.
- [ ] Reproduce the original operation and record the outcome: no WinError 2. A different capture error, including 4294967291, is recorded and investigated separately; a page loading without camera video does not pass this gate.

## 2. Windows removal — `windows-owner-removal`

- [ ] Use Windows Settings → Apps to remove FlintEye while running, while recording, and after monitoring has stopped. Recheck the original Error 32 on the reporting computer.
- [ ] Normal removal finalizes the last recording, stops all running profiles and their owned processes/listeners, and removes the bundled application, FastAPI runtime, FFmpeg/FFprobe and MediaMTX. Another application's processes remain untouched.
- [ ] Login startup entries and this installation's LAN firewall rules are removed, including rules for stopped/custom profiles. Another installation's rules remain intact. Rejecting required firewall approval cancels removal and permits retry.
- [ ] Settings and recordings remain by default and are usable after reinstalling. Explicit data deletion applies only when deliberately selected. No duplicate or broken Apps removal entry remains after successful removal.
- [ ] In a disposable environment, test simultaneous/duplicate removal, a held uninstall-data handle, and denied permissions. Failure identifies the blocker, preserves data and allows retry after the blocker is removed; it does not silently force unrelated processes to stop.

## 3. Desktop controls and accessibility — `native-menus-and-accessibility`

- [ ] On Windows x64, M1 Mac and Linux x64, physically click Open, Start, Stop, Restart and Quit in the available tray/menu/control window. On macOS test Dock Quit as well; on Linux test the tray and the compact fallback window.
- [ ] While recording, Stop pauses cameras/thumbnails/players and completes the last recording while leaving API/settings available. Saving settings and reopening the application preserve the stopped preference unless Always resume was explicitly enabled.
- [ ] Quit, including Quit after Stop, exits the app and its owned media processes; camera indicators turn off in a test environment where no other app uses them. Reopening uses the retained configuration. Browser-window close alone keeps monitoring running.
- [ ] Login startup and monitoring resume work as separate preferences. Icons, visible state/progress, high-DPI and light/dark appearance remain understandable. Native and Web status agree; an intentional Stop is distinct from no cameras or an unhealthy stream.
- [ ] Keyboard operation and Narrator/VoiceOver reach initial password fields, validation feedback and actions in the browser. English onboarding can be skipped/reopened; storage and viewer-password controls can be found and used.

## 4. LAN PCs — `lan-pc`

- [ ] From separate physical clients, test Windows Edge/Chrome, macOS Safari/Chrome and Linux Firefox/Chrome. Install/trust the exported CA using the guide, compare its fingerprint and use the selected HTTPS URL.
- [ ] Initial setup requires the owner token; expired/reused tokens and excess attempts are rejected. Sign in as admin and viewer. Viewer cannot change settings; anonymous clients cannot bypass authentication through the API or internal media endpoints.
- [ ] Live View, Multiview, recording listing/playback/download work through HTTPS with real camera video. A successful login or reachable page alone is insufficient. Repeat after app/server/client restart; the URL stays usable when the server IP is unchanged.
- [ ] Check certificate renewal/expiry recovery, an IP change and multiple network interfaces. Only the selected interface is exposed. With a changed IP, recover through local settings and the updated connection guide; do not expect the old IP URL to remain valid.
- [ ] Check firewall refusal/retry and rejected source networks. Windows permission is limited to the intended Private-network sources; local recovery still works when approval is refused. Remove/reinstall the client CA trust and confirm the expected trust state.

## 5. Mobile LAN — `lan-mobile`

- [ ] Test actual iPhone Safari, iPad Safari and Android Chrome separately; record each device/OS/browser version. Linux WebKit or a mobile-sized desktop window does not pass this gate.
- [ ] Follow the certificate guide, including full trust on iPhone/iPad. HTTPS works after deliberate trust and shows the expected failure when that FlintEye trust is removed.
- [ ] Admin/viewer login and restrictions, Live View, Multiview, recording listing/playback/download work with real camera video and usable touch controls. Recheck after app/device restart at the same unchanged-IP URL; sign in again if the session has expired.

## 6. Cameras, storage and long run — `physical-cameras-and-long-run`

- [ ] Use both real USB cameras concurrently for live view, Multiview and recording. Record camera models/resolution/fps. Compare thumbnail timestamps with real video and distinguish stale images from camera health. Also check long-GOP input with concurrent Live View/Multiview.
- [ ] Unplug/replug cameras and test sleep/resume. Record interruption and recovery times, useful errors and any unintended camera on/off loop. After Quit, the owned capture processes and camera indicators stop.
- [ ] Run a separate 24-hour two-camera test. Record start/end times, intended stops, unexpected gaps/restarts, recording counts, CPU/memory and storage behavior. A short test does not pass this item.
- [ ] Play/download completed clips near the beginning, middle and end, including the complete final segment after Stop/Quit. Check displayed duration/end time/time zone. Abrupt-stop tests must not mark incomplete files as successfully finalized.
- [ ] Confirm the initial 7-day retention and free-space-based capacity suggestion. On disposable test recordings, exercise age and capacity limits separately: the first limit triggers deletion of eligible old completed recordings, not unrelated or active files.
- [ ] Change the recording folder: old recordings remain visible/playable by default and can be hidden with the option; existing files are not silently moved. Hiding a previous location does not disable its scheduled cleanup. Check full, disconnected and unwritable storage with test data.

## 7. Linux packages and Docker Engine — `linux-native-and-docker`

- [ ] On dedicated Linux OS environments, test DEB/APT and RPM/DNF install, update and removal, including preserved data and normal shutdown. Record host versus VM; a container-only package smoke does not establish OS/service integration.
- [ ] Over SSH, complete private-token setup, find the correct address and stop normally. Verify systemd start/stop/reboot without desktop login. Record WebRTC routing separately: an HTTP-only SSH tunnel is not proof of video connectivity.
- [ ] On Linux Docker Engine, use the matching loaded image and versioned Compose configuration, UID/GID 10001 and a dedicated persistent volume. Initial setup, real input/live/record/playback and container recreation retain accounts/certificates/settings/recordings/stopped preference.
- [ ] Normal Compose stop/SIGTERM completes and indexes the final recording, closes owned processes and permits restart. Decode the final clip; exit 143 or an internal health check alone is insufficient. Check pinned-version update/rollback with the documented compatible backup; keep desktop/server data directories and ports separate.

## 8. Docker Desktop — `docker-desktop-host-video`

- [ ] On actual Windows and macOS hosts, use the matching loaded image and `compose.desktop.yaml`. Open `http://127.0.0.1:18080` in the host browser and complete setup/login.
- [ ] Manually register reachable IP/RTSP cameras and confirm real WebRTC video, Multiview, recording/playback/download in the host browser. A curl/health check inside the VM is insufficient. This configuration does not provide USB forwarding, ONVIF multicast discovery or LAN-server access.
- [ ] Stop/recreate/restart using the same project and volume. Confirm final recording completion, retained accounts/settings/recordings and the stopped preference; the container starts without a desktop GUI/tray requirement.

## Record the result and authorize distribution

For every gate, attach the environment record, operation/expected/observed result and an evidence reference. Keep Fail and Not tested visible. Do not mark a whole gate passed using only a build log, an older release, generated footage or an incomplete device matrix.

| Gate / subitem | Environment / date / tester | Operation | Expected | Observed | Result | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | Not tested | |

Record each result and the matching tested application commit in the [acceptance record](../packaging/acceptance-1.2.0.json). Only after all eight gates pass may the [release procedure](RELEASING.md) promote the software to stable distribution. Keep pending cases unchanged when publishing a development preview for these tests. App-code or package changes require a matching new build and appropriate rechecks. Documentation/evidence-only updates do not turn an untested application into a tested one. This checklist does not publish anything or promote a stable/latest tag.

## Verify distribution after approved publication

These checks happen after the selected preview or stable publication; they are not prerequisites requiring an already-public 1.2.0 image during the device tests above.

- [ ] From clean computers, the real public one-command URLs download/install the intended OS/CPU/version without Git clone or separate runtimes, and their package hashes match the tested files.
- [ ] GitHub Release downloads, sources/licenses, guides, Compose and checksums are accessible. The exact GHCR version pulls on amd64/arm64 and matches the recorded image identities; repeat the documented update/rollback route.
- [ ] For stable releases, verify GitHub Latest and compare the GHCR `latest` digest with the versioned image. For previews, verify Pre-release status and unchanged Latest tags. Confirm earlier assets are unchanged.

## Additional installation and camera checks

Use the build commit and package checksums recorded above. Record each physical-device result separately from the automated build and installation checks.

- [ ] Start from a clean profile using the one-command installer, native package, Docker Compose and systemd. Confirm that the printed address works after certificate trust on another device and that the browser setup accepts the owner’s one-use code. Confirm local recovery when there is no eligible LAN or firewall permission is refused.
- [ ] Use a separate physical client and an RTSPS-capable player. Confirm a verified certificate and authenticated read for the intended camera. Try a wrong password, an unapproved source and publish access. Confirm the relay closes when disabled.
- [ ] On Windows, macOS and Linux, compare reported 720p/1080p capture formats and rates with the actual video. Include 29.97 fps where supported and verify that refreshing devices keeps existing settings.
- [ ] On each OS, test a USB camera with a microphone, a video-only USB camera and an IP camera with an audio track. Verify the audio-off default, unavailable-input feedback, audio-only failure with video continuing, initially muted Live View and audible, synchronized recording playback. Use ffprobe to confirm the actual PCM format and verify playback of a previous video-only recording.
- [ ] Open a freshly built DMG in Finder and verify the icon there and after running from Applications. Check Windows installer, executable, shortcuts and Linux launcher icons.
- [ ] Open and refresh camera discovery repeatedly with Screen Recording permission disabled. `Capture screen` must not be offered or opened, no Screen Recording prompt should recur, and the physical camera must still work. Disconnect/reconnect a camera saved by index and confirm the old index never opens a display. Test an OBS virtual camera separately.
- [ ] Check the running Dock icon as well as the DMG/Finder icon and native setup/connection/folder dialogs. Test removal of the script's `~/Applications/FlintEye.app` separately from `/Applications/FlintEye.app`; retained accounts and recordings survive reinstallation. Confirm camera-table RTSPS addresses use the selected server address, never an internal loopback publishing URL.

## Archived automated and hardware results

Preview 11 built eight installers and both container architectures. 28 of 36 installation lifecycle cases passed every stage. 8 macOS cases await first-launch approval. [Build results](https://github.com/noguhiro2002/FlintEye/actions/runs/46340380916) · [Two-camera Linux user-install results](testing/PREVIEW_11_USB.ja.md)

On Preview 11, 12 of 14 public installation cases passed all seven stages. Both Windows architectures, user and system installs of DEB and RPM on both Linux architectures, and both GHCR images passed. The 2 macOS cases passed installation, integrity checks and removal. First launch requires manual approval. [Public installation results](https://github.com/noguhiro2002/FlintEye/actions/runs/46352324174)

Preview 10 built eight installers and both container architectures. 28 of 36 lifecycle cases passed all seven stages. 8 macOS cases require first-launch approval before the installed app can be exercised. A Linux user-install test of an earlier Preview 10 candidate recorded and decoded footage from two USB cameras and one IP camera. [Preview 10 build results](https://github.com/noguhiro2002/FlintEye/actions/runs/45609459603)

For preview.9, 28 of 36 lifecycle cases passed all seven stages. Tests decoded both recorded Multiview layouts and verified playback and API key metadata after reinstalling. 8 macOS package cases passed installation, integrity and removal and await first-launch approval. Physical-device acceptance is pending. [Preview 9 build results](https://github.com/noguhiro2002/FlintEye/actions/runs/45229712775)

For preview.8, 28 of 36 lifecycle cases passed all seven stages. The tests included the API, the browser UI and event recording playback and download after reinstalling. The 8 macOS package cases awaiting first-launch approval passed install, integrity and removal. See QA-RESULTS.json for individual results. Physical-device acceptance is pending.

12 of 14 Preview 10 public installation cases passed all seven stages, including Windows ARM64 event playback after reinstall, Linux DEB/RPM in system and user modes, and both GHCR architectures. 2 macOS script cases passed install, integrity and removal and await first-launch approval. [Preview 10 public installation results](https://github.com/noguhiro2002/FlintEye/actions/runs/45624057667)

12 of the 14 preview.9 public download cases passed all seven stages. They covered the Windows script, Linux DEB and RPM with and without administrator privileges, and both GHCR architectures. 2 macOS script cases passed install, integrity and removal and await first-launch approval. [Public installation results](https://github.com/noguhiro2002/FlintEye/actions/runs/45249760004)

12 of the 14 preview.8 public download cases passed all seven stages. They covered the Windows script, Linux DEB and RPM with and without administrator privileges, and both GHCR architectures. 2 macOS script cases passed install, integrity and removal and await first-launch approval. [Public installation results](https://github.com/noguhiro2002/FlintEye/actions/runs/45034872890)

During preview.7, a Linux source test received two physical USB cameras and one IP camera in the same session. Live View and Multiview showed advancing video, 44 recordings decoded, and Quit released the listeners and USB devices. The test preserved the existing profile and recordings. Physical PTZ operation, packaged camera tests and the 24-hour run are pending.
