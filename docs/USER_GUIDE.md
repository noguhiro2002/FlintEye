# Using FlintEye

[日本語](USER_GUIDE.ja.md)

[Documentation](README.md)

## Start and sign in

Open FlintEye from the Start menu (Windows), Applications (macOS), or application launcher (Linux). On first launch the app opens your browser and authorizes setup. Choose an administrator password of 12–1024 characters and enter it twice. If you close the setup tab, choose **Open FlintEye** in the desktop menu to resume. The local address is normally `http://127.0.0.1:18080`. Use `admin` to sign in after setup. [Server setup for Docker and systemd](LAN_ACCESS.md#initial-ownership-and-everyday-use)

The English getting-started tour introduces cameras and storage. You can skip it and reopen it from **Information → Getting started**. The [illustrated Preview 10 guide (Japanese)](PREVIEW_10_FIRST_RUN.ja.md) shows an earlier version of the setup screens.

Settings opens in **Basic** for cameras, recording, Multiview and access. **Advanced** adds detailed options, MediaMTX, logging, **Integrations & API**, and Runtime JSON. Switching between Basic and Advanced keeps unsaved edits. On a phone, use **Category** to select a settings section. The top-bar theme icon offers **System**, **Light** and **Dark**, saved for each browser.

## Add cameras

In **Settings → Basic → Cameras**, discover a connected USB camera or add an IP camera.
For an IP camera, enter its address and credentials on this screen; avoid placing credentials in terminal commands.
Apply the settings and check **Live View**. For a supported ONVIF camera, discovery and PTZ controls are available.

On Linux, if a saved USB camera is detected but Live View is blank, choose **Scan USB cameras**, select the camera, review its capture mode, and choose **Apply Device**. FlintEye can retry the same camera with a mode reported by its driver when the saved mode fails. Applying the device saves the reviewed settings and its stable device path when available. If the saved camera appears disconnected, use **Reconnect camera** to keep its stream and recordings linked.

The operating system may ask for camera access. Grant it to FlintEye.
Only the administrator can change camera and system settings.

<a id="video-encoders"></a>
## Choose a video encoder

Use **Settings → Cameras** for each USB camera and **Settings → Multiview** for the composite. Start with **Auto**. FlintEye tries compatible H.264 encoders in order. **Active encoder** shows what the running stream uses. Select **Refresh encoders** after changing a driver or device. The list reflects short FFmpeg test encodes on this computer. [Encoders by platform](../README.md#video-encoders)

On Windows x64 with Intel Iris Xe, look for `h264_qsv`. On Apple silicon, look for `h264_videotoolbox`. To compare against CPU encoding, select `libx264` and check Live View and a new recording. Verify the moving image and timestamp on each stream.

If a USB camera freezes or shows horizontal bands, try 1280×720 at 15 fps, then increase one setting at a time. Compare a direct USB connection with the same camera on a hub. A lower capture rate can reduce USB traffic and processing load. Improvement alone does not identify the bottleneck. See [camera troubleshooting](advanced/CAMERA_TOOLS.md).

## Arrange cameras in Multiview

Choose sources and set the number of slots per view in **Settings → Basic → Multiview**. The automatic layout places a pair side by side. To choose positions, open **Camera layout → Arrange cameras**, then drag each camera or select a camera and its destination. **Save changes** saves the positions and any empty slots. New Multiview recordings use the saved layout when composite recording is enabled.

## Recording and storage

Enable recording for the camera in Settings. Open **Recordings**, select a stream and a recording, and play it.

The initial retention limit is **7 days**. The initial capacity suggestion is **50 GB or half the free space in the selected folder**, whichever is smaller.
It is saved as a fixed setting; it does not grow automatically with free space.
Whichever limit comes first removes the oldest completed recordings. Seven days is a maximum, not a guaranteed history length.

Choose another folder or adjust the limits in **Settings → Basic → Recording**, then click **Save changes**. The folder picker is available when using the desktop app on the installation computer; remote browsers enter a path on the server. **Suggest from free space** fills in a proposed capacity without saving it. Basic contains storage and retention controls. Advanced adds the recording format, segment duration and playback cache options.
Changing folders does not move existing files. **Show recordings from previous locations** is on by default.
Turning it off hides those recordings from lists and playback; it does not delete them or disable their existing retention rules.
An unavailable disk makes recordings inaccessible until it is reconnected.

FlintEye pauses recording if it cannot maintain its free-space reserve.
A banner explains the condition. See the [storage details](DISTRIBUTION.md#recording-lifecycle) for cleanup timing and imported files.

<a id="event-recordings"></a>
## Keep the video leading up to an equipment event

1. As an administrator, open **Settings → Advanced → Integrations & API → Event recordings**. Enable the feature and enter an existing, writable folder on the FlintEye server outside the current and previous loop recording folders. For Docker, use a path inside a persistent mount.
2. Save the settings and copy the event token. Set the maximum lookback if the default of 600 seconds is insufficient. Camera recording must already be enabled for the relevant cameras.
3. Send the camera IDs and lookback from the equipment. If you omit the event timestamp, FlintEye uses the time it receives the request. [Equipment API example](advanced/API.md#equipment-recording-events)

Open **Recordings → Event recordings** to see what was saved. If the requested interval overlaps an open segment, FlintEye waits for it to close normally. With 10-minute segments, this can take several minutes. If footage is missing, the list shows the available portions. Loop retention leaves the saved event clips in the event folder.

## Viewer access and other devices

Set the `viewer` password in **Settings → Basic → Runtime & access** before sharing access. Save or discard other pending changes first. Updating the password signs everyone out; sign in again as administrator afterward. Viewers can watch but cannot change configuration.
For access from another device, enable **Allow access from other devices on LAN or VPN (HTTPS)** in **Settings → Basic → Runtime & access**. Save the settings, restart FlintEye and establish trust for the FlintEye CA on each viewing device. [LAN and VPN setup](LAN_ACCESS.md#enable-access)
Keep the local HTTP and MediaMTX listeners on loopback. Do not expose them directly to the Internet.

## Stop, update, or uninstall

Closing a browser tab keeps recording running.
Choose **Stop monitoring** to pause cameras and recording while keeping settings available. Choose **Quit FlintEye** in the Windows/macOS tray menu or Linux control window to exit completely. The stopped state is remembered by default. See [monitoring indicators and startup preferences](MONITORING.md).
Desktop startup runs after login; use systemd or Docker for unattended server operation.
Manual sleep, logout, or shutdown interrupts monitoring.

As an administrator, use **Information → Check for updates**. Updates are installed manually. **Information → Getting started** reopens the introductory tour.
Quit FlintEye, back up configuration and recording inventory, install the replacement package, and restart.
Uninstalling normally keeps settings and recordings. Data deletion requires a separate explicit choice.

<a id="camera-audio-next-development-build"></a>
## Camera audio

In **Settings → Basic → Cameras**, open **Camera audio** for a saved USB or IP camera and select **Check audio input**. Audio starts off for each camera. If the camera has no detected microphone or audio stream, the checkbox stays disabled. On Linux, USB microphones use ALSA device permissions. On macOS and Windows, allow microphone access for the application if prompted.

Switch to **Settings → Advanced → Cameras** to choose **Standard** (16 kHz, 16-bit mono PCM), **High** (48 kHz, 24-bit), **Middle** (12 kHz, 16-bit), **Low** (8 kHz, 16-bit), or **Custom**. Custom can change the sample rate and channel count and use PCM depth or AAC target bitrate. Higher rates may increase file size without improving a source that captures at a lower rate. Save the setting. Use the player volume control in **Live View**, and open a new completed recording in **Recordings** to play its audio. The volume control starts muted in Live View.
