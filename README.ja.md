[English](README.md)

# FlintEye

Windows、macOS、LinuxでUSBカメラとIPカメラを監視できます。ライブ映像の視聴、Multiviewレイアウトの配置、録画の再生をブラウザから行えます。録画の保存先は自由に選べます。

[既知の問題](docs/KNOWN_ISSUES.ja.md) · [バグを報告する](https://github.com/noguhiro2002/FlintEye/issues) · [質問とアイデア](https://github.com/noguhiro2002/FlintEye/discussions)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/FlintEyeLogo-white.png">
    <source media="(prefers-color-scheme: light)" srcset="images/FlintEyeLogo.png">
    <img src="images/FlintEyeLogo-white.png" alt="FlintEye" width="520">
  </picture>
</p>
<p align="center"><strong>あなたのカメラ。あなたの録画。あなたのコンピュータ。</strong><br>
USBカメラやIPカメラの監視、ライブ映像の視聴、録画の検索をブラウザで行えます。</p>
<p align="center">
  <a href="https://github.com/noguhiro2002/FlintEye/releases"><img src="https://img.shields.io/github/v/release/noguhiro2002/FlintEye?include_prereleases&label=release" alt="GitHub releases"></a>
  <a href="https://github.com/noguhiro2002/FlintEye/actions/workflows/check.yml"><img src="https://github.com/noguhiro2002/FlintEye/actions/workflows/check.yml/badge.svg" alt="Checks"></a>
  <a href="docs/INSTALL.ja.md"><img src="https://img.shields.io/badge/targets-Windows_%7C_macOS_%7C_Linux-blue" alt="Platform targets"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-SUL_%2B_permission-green" alt="Sustainable Use License plus additional permission"></a>
</p>
<p align="center"><a href="README.md">English</a> · <a href="docs/README.ja.md">Documentation</a> · <a href="https://github.com/noguhiro2002/FlintEye/releases">Downloads</a></p>

![Live View、2台のMultiview、および録画再生](images/camera-workflow.gif)

*2台の実USBカメラ：**Live View → Multiview → Recordings**。2026-11-15 に 1.1.3 のソースから Linux 上で撮影しました。[MP4の視聴/ダウンロード](images/camera-workflow.mp4?raw=true)。*

<a id="quick-install"></a>
## クイックインストール

[管理者権限なしでインストールする方法](#install-without-administrator-privileges)

以下のコマンドは、[GitHub Releases](https://github.com/noguhiro2002/FlintEye/releases)から **FlintEye 1.2.0** をインストールします。実行する前に、`v1.2.0` が公開されていることを確認してください。以前のバージョンを導入する場合は、そのリリースに添付されているインストーラーを使用してください。デスクトップパッケージにはPython、FFmpeg、FFprobe、MediaMTXが同梱されています。

**Preview 13からアップグレードする場合:** **Quit FlintEye** を選び、プロファイルをバックアップしてから新しいパッケージをインストールしてください。インストーラーのファイル名は同じ数値バージョンを共有しています。**Information → System** で **FlintEye 1.2.0 · stable** とビルドコミットを確認してください。[アップグレード手順](docs/INSTALL.ja.md#update-and-remove)

**Windows — PowerShell**

```powershell
irm https://github.com/noguhiro2002/FlintEye/releases/download/v1.2.0/install.ps1 | iex
```

**macOS — ターミナル**

```sh
bash -c 'set -e; script=$(mktemp); cleanup() { rm -f -- "$script"; }; trap cleanup EXIT; curl -fsSL "$1" -o "$script"; bash "$script"' -- https://github.com/noguhiro2002/FlintEye/releases/download/v1.2.0/install.sh
```

**Linux — ターミナル**

```sh
bash -c 'set -e; script=$(mktemp); cleanup() { rm -f -- "$script"; }; trap cleanup EXIT; curl -fsSL "$1" -o "$script"; bash "$script"' -- https://github.com/noguhiro2002/FlintEye/releases/download/v1.2.0/install.sh
```

また、選択したリリースからスクリプトをダウンロードして内容を確認し、ローカルで実行することもできます。Windows パッケージには発行元の署名がありません。macOS アプリは整合性確認用のアドホック署名を使い、Developer ID による署名・公証はありません。[OS確認画面](docs/INSTALL.ja.md#unsigned-packages)をご覧ください。

<a id="macos-trust"></a>
**macOSでの初回起動:** FlintEyeを開こうとした後、要求があれば **システム設定 → プライバシーとセキュリティ → このまま開く → 開く** を使用してください。このアプリはアドホック署名されており、公証されていません。インストールしただけでは実行権限が付与されません。[macOSでファイルが見つからないと言われた場合 →](docs/INSTALL.ja.md#unsigned-packages)

<a id="install-without-administrator-privileges"></a>
### 管理者権限なしでインストール

- **Windows** — 一般ユーザーでEXEまたはPowerShellのインストーラーを実行します。インストール先は `%LOCALAPPDATA%\Programs\FlintEye` です。スタートメニューから起動できます。削除するときはFlintEyeを終了し、**設定 → アプリ → FlintEye → アンインストール**を選びます。データを保持する既定の選択を使ってください。
- **macOS** — 一般ユーザーでシェルのインストーラーを実行するか、DMG内の `FlintEye.app` を個人用の `~/Applications` フォルダにコピーします。そのコピーを開き、案内に従って必要に応じて初回起動の手順を実施してください。削除するときはメニューバーで **Disable start at login and quit** を選び、そのコピーをゴミ箱に移動します。組織管理のMacでは、起動にIT管理者の承認が必要な場合があります。[初回起動の手順](docs/INSTALL.ja.md#unsigned-packages)
- **Linux** — 次のコマンドを実行して公開済みのインストーラーを取得し、ユーザー権限でインストールします。同じビルドのActions成果物を使う場合は、ZIPを展開したフォルダで `bash ./install.sh --user --package-directory .` を実行します。[install.shをダウンロード](https://github.com/noguhiro2002/FlintEye/releases/download/v1.2.0/install.sh)

```sh
bash -c 'set -e; script=$(mktemp); cleanup() { rm -f -- "$script"; }; trap cleanup EXIT; curl -fsSL "$1" -o "$script"; bash "$script" --user' -- https://github.com/noguhiro2002/FlintEye/releases/download/v1.2.0/install.sh
```

対応するUbuntu、Debian、64ビット版Raspberry Pi OSでは `dpkg-deb`、Rocky Linux、AlmaLinux、RHELでは `rpm2cpio` と `cpio` を使います。[実行に必要なライブラリ](packaging/nfpm.yaml)はOS側に入っている必要があります。インストール先は `~/.local/opt/flinteye-user` です。`"$HOME/.local/opt/flinteye-user/FlintEye"` で起動し、案内されたアドレスを開きます。サーバーでは `--headless` を付けて起動し、Ctrl+Cで終了します。

削除するときはFlintEyeを終了し、同じリリースから `install.sh` を取得して `bash ./install.sh --user --uninstall` を実行します。設定と録画はプログラムフォルダの外に保存してください。既定のデータ保存先は `$XDG_DATA_HOME/flinteye` で、`XDG_DATA_HOME` が未設定なら `~/.local/share/flinteye` です。カスタムプロファイルでは、削除する前にそのプロファイルのログイン時起動を無効にしてください。

同じ端末で使う場合は **This computer only** を選びます。USBカメラやマイクにはOSの利用許可が必要です。別端末から接続する場合、ファイアウォールや証明書の設定に管理者の対応が必要なことがあります。[LAN・VPN接続ガイド](docs/LAN_ACCESS.ja.md)

<details>
<summary><strong>その他のインストールオプション</strong> — バイナリパッケージ、Docker、手動インストール</summary>

- **バイナリパッケージ:** Windows EXE、macOS DMG、Linux DEB/RPM。[インストールガイド →](docs/INSTALL.ja.md)
- **Docker Compose:** Linux x86-64およびARM64向けのバージョン管理されたGHCRイメージを使用します。[Dockerガイド →](docs/DOCKER.ja.md)
- **systemd:** デスクトップログインなしでLinuxサーバー上で常時実行します。[サーバーガイド →](docs/DISTRIBUTION.ja.md#systemd)
- **手動インストール:** 開発やカスタマイズのためにソースから実行します。[開発者向けセットアップ →](docs/MANUAL_INSTALL.ja.md)

Python開発環境を構築する場合は、手動インストールガイドに従ってください。

</details>

<a id="after-installing"></a>
### インストールしたら

| 方法 | 次の操作 |
| --- | --- |
| ワンコマンド | インストーラーの案内に従います。FlintEyeが開かなければ、下記の方法で起動します。 |
| Linux `--user` | `"$HOME/.local/opt/flinteye-user/FlintEye"` を実行し、案内された接続先を開きます。 |
| バイナリ | Windowsはスタートメニュー、Linuxはアプリ一覧からFlintEyeを開きます。macOSはDMGからApplicationsにコピーして開きます。 |
| Docker Compose | コンテナを起動し、ブラウザの接続先とセットアップ手順を確認します。[Dockerの初回設定 →](docs/DOCKER.ja.md#install-without-cloning) |
| Linuxサーバー | systemdサービスを起動し、起動時に表示される接続先を確認します。[サーバーの初回設定 →](docs/DISTRIBUTION.ja.md#systemd) |

起動したら[クイック使用方法](#quick-usage)に進みます。アンインストールについては[こちら](#uninstall)をご覧ください。

<a id="quick-usage"></a>
## クイック使用方法

1. **FlintEyeが表示した接続先を開きます。** インストールした端末ではローカルのアドレスを使えます。初回起動時に信頼するネットワークを選んでください。FlintEyeは準備ができた時点でHTTPSのアドレスを表示します。別端末では[証明書を信頼](docs/LAN_ACCESS.ja.md)してから開きます。
2. **管理者を作成します。** デスクトップ版では、FlintEyeが開いたブラウザでパスワードを設定します。閉じた場合はアプリのメニューから **Open FlintEye** を選ぶと再開できます。Dockerやヘッドレスサーバーでは、サーバーの `setup-token` ファイルにある使い捨てコードを入力します。作成後は `admin` でログインします。
3. **Settings → Basic → Cameras でカメラを追加します。** 入門ガイドに沿って、USBカメラやIPカメラを登録します。案内を開き直す場合は **Information → Getting started** を使います。
4. **Live Viewを開きます。** 必要に応じて録画を有効にし、**Recordings**で録画した映像を再生します。

[Preview 10 はじめかた（画像付き）](docs/PREVIEW_10_FIRST_RUN.ja.md)

Settings は **Basic** から開き、カメラ、録画、Multiview、接続の設定を表示します。詳しい設定や、イベント録画・APIキーを扱う **Integrations & API** は **Advanced** にあります。右上のテーマアイコンから **System**（システムに合わせる）、**Light**、**Dark** を選べます。

<details>
<summary>以前の5ステップツアー — 1.1.3</summary>

![FlintEyeの5ステップの英語初回実行ガイド](images/getting-started.gif)

*UIツアー：カメラのないデモプロファイルを使用した、2026-11-15のQA修正を含むFlintEye 1.1.3ソース。これはインストール、実際の録画、停止、アンインストールではなく、5ステップのガイドを示しています。[高解像度MP4をダウンロード](images/getting-started.mp4?raw=true)。*

</details>

録画データはコンピュータ上に保存されます。初期制限は **7日間** および **最大50 GB**（または利用可能なディスク容量の半分のいずれか小さい方）です。いずれかの制限に達すると、最も古い完了済みの録画が削除されます。フォルダと制限は Settings で変更できます。

ブラウザを閉じても監視は継続して実行されます。設定を開いたままカメラを一時停止するには **Stop monitoring** を使用し、完全に終了するにはデスクトップメニューの **Quit FlintEye** を使用します。[ステータスカラーと起動設定 →](docs/MONITORING.ja.md)

<details>
<summary>Linuxサーバー / SSH — パッケージインストール後</summary>

通常のサーバーユーザーとして開始します：

```sh
/opt/flinteye/FlintEye --headless
```

別のSSHセッションを使用して、起動時に表示されるデータディレクトリ内の `setup-token` を読み取ります。自身のコンピュータでトンネルを開きます：

```sh
ssh -N -L 127.0.0.1:18080:127.0.0.1:18080 your-server
```

ローカルで `http://127.0.0.1:18080` を開き、トークンを入力して管理者アカウントを作成します。そのローカルポートが使用中の場合は、左側の転送ポートとブラウザのURLを変更してください。このトンネルはHTTP管理接続を中継するものであり、WebRTC UDPビデオは転送しません。フォアグラウンドのサーバーをCtrl+Cで停止し、録画が終了するまで待機します。SSH切断後も運用するには、専用のサービスユーザーと `/var/lib/flinteye` を使用する [systemdセットアップ](docs/DISTRIBUTION.ja.md#systemd) に従ってください。手動インスタンスとサービスインスタンスを同じポートやプロファイルで実行しないでください。

</details>

<details>
<summary>LAN上の他のPCやスマートフォンを接続する</summary>

別の端末からカメラを視聴するには、**Settings → Basic → Runtime & access** でHTTPSを有効にし、FlintEyeを再起動して、各端末で証明書を信頼してください。FlintEyeが表示するアドレスを使用します。[LAN・VPN接続の手順](docs/LAN_ACCESS.ja.md)

</details>

[完全なユーザーガイド →](docs/USER_GUIDE.ja.md)

<a id="video-encoders-in-preview-12"></a>
<a id="video-encoders"></a>
### H.264ビデオエンコーダー

**Settings → Cameras** で各USBカメラのエンコーダーを選択します。**Settings → Multiview** では合成ストリーム用のエンコーダーを選択します。FlintEyeは、設定済みのFFmpegで短いテストに合格したH.264エンコーダーを一覧表示し、CPU、GPU、または専用ハードウェアとして表示します。**Auto** を選択すると、FlintEyeが互換性のあるエンコーダーを順番に試します。ストリームの準備が整うと、使用中のエンコーダーが設定画面に表示されます。ドライバーを変更した後は **Refresh encoders** を使用してください。

| ネイティブパッケージ | FFmpegに組み込まれているハードウェアエンコーダー |
| --- | --- |
| Linux x64 | VA-API, NVIDIA NVENC, AMD AMF, Intel Quick Sync |
| Linux ARM64 | VA-API, NVIDIA NVENC, V4L2 M2M |
| Windows x64 | NVIDIA NVENC, AMD AMF, Intel Quick Sync, Media Foundation |
| Windows ARM64 | NVIDIA NVENC, Media Foundation |
| macOS IntelおよびAppleシリコン | VideoToolbox |

すべてのデスクトップパッケージには、CPUエンコード用の `libx264` が含まれています。ハードウェアエンコーダーが利用できるかどうかは、ドライバーとFlintEyeを実行するアカウントに依存します。Windows x64では、Intel Iris Xeを含め、Intel Quick Sync（`h264_qsv`）がNV12フレームを直接受け付けます。[エンコーダーの選択とトラブルシューティング](docs/USER_GUIDE.ja.md#video-encoders)


<a id="linux-encoder-benchmark"></a>
#### Linuxエンコーダーベンチマーク

**すべての矢印は「CPUエンコード → GPUエンコード」として読みます。** 各行は同じUSB入力を維持し、USBとMultiviewの両方を `libx264`（CPU）から `h264_vaapi`（GPU）に切り替えた結果です。

- **Linux CPU** はテストシステム全体を対象としています。**FlintEye CPU** はアプリとその子プロセスを対象としており、次の2列に示すUSBワーカーとMultiviewワーカーを含みます。すべてのCPU使用率は、8論理CPUの合計容量を基準とした割合です。
- **GPUエンコードエンジン** は、GPUの専用ビデオエンコーダーが稼働していた時間の割合です。**実測USB出力fps** は1秒あたりに配信されたフレーム数を示し、最初の列はカメラのキャプチャ設定を示しています。

| USB入力 | Linux CPU | FlintEye CPU | USBワーカー CPU | Multiviewワーカー CPU | GPUエンコードエンジン | 実測USB出力fps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 640×480 / 15 fps (MJPEG) | 31.9% → 17.9% | 18.6% → 4.4% | 3.5% → 0.2% | 13.1% → 1.9% | 0.0% → 8.0% | 15.1 → 15.2 |
| 640×480 / 30 fps (MJPEG) | 32.2% → 17.7% | 19.2% → 4.2% | 5.0% → 0.4% | 12.2% → 2.0% | 0.0% → 7.4% | 29.6 → 30.0 |
| 1280×720 / 15 fps (MJPEG) | 32.9% → 19.1% | 19.5% → 5.1% | 6.5% → 0.5% | 11.1% → 2.3% | 0.0% → 9.4% | 15.0 → 15.0 |
| 1600×1200 / 15 fps (MJPEG) | 38.6% → 19.0% | 25.5% → 5.5% | 11.3% → 0.5% | 12.1% → 2.4% | 0.0% → 11.8% | 15.0 → 15.0 |
| 800×600 / 20 fps (YUYV422) | 30.5% → 18.4% | 17.3% → 4.9% | 4.9% → 0.5% | 10.7% → 1.9% | 0.0% → 9.1% | 20.0 → 20.1 |

1600×1200・15 fpsでは、GPUエンコードへの切り替えによりシステム全体のCPU使用率が38.6%から19.0%に低下しました。FlintEyeのCPU使用率は25.5%から5.5%へ低下し、20パーセントポイントの減少、切り替え前のCPU使用率の約78%減となりました。GPUエンコーダーの稼働時間は11.8%で、USB出力は15.0 fpsを維持しました。

5つの入力モード全体で、FlintEyeのCPU使用率は **71.8–78.5%** 低下し、Multiviewは **15.0–15.2 fps** で配信されました。VA-APIを使用した場合、2つのストリームはGPUのビデオエンコードエンジン時間の **7.4–11.8%** を使用しました。

このテストは、2026年12月10日に `install.sh --user` でインストールしたPreview 12のDEBパッケージで実施しました。Linuxゲスト環境はUbuntu 24.04ユーザー空間、Linux 7.0.0-43、8論理CPU、AMD Ryzen 7 8845HS（Radeon 780M搭載）、Mesa 25.2.8でした。物理的なVimicro Venus USB 2.0カメラ1台と、15 fpsのローカル1280×720 H.264 RTSPテストストリーム1本から、単一のFlintEyeインスタンスに映像を供給しました。IPストリームは `copy` を使用しました。FlintEyeで両方のカメラを録画し、ローカルのRTSPクライアントでUSBストリームとMultiviewストリームを受信しました。

どちらのエンコーダー設定でも、USB出力に2 Mbps、15 fpsの1920×1080 Multiview出力に4 Mbpsを使用し、Bフレーム数は0としました。`libx264` では `veryfast` プリセットを使用しました。表の数値は、各設定が安定した後に取得した12秒間のサンプル3回の中央値です。Linux CPUにはソフト割り込みなどのシステム処理が含まれており、CPU時間の12.7–12.8%を占めていました。GPUの測定値はAMDのDRMエンコードエンジン時間カウンタを使用し、各DRMクライアントを1回ずつ計測しています。[Linux DRM client usage statistics](https://docs.kernel.org/6.15/gpu/drm-usage-stats.html)

<a id="uninstall"></a>
## アンインストール

**アカウント、設定、録画はデフォルトで保持されます。** 削除する前に FlintEye を完全に終了してください。ブラウザを閉じたり **Stop monitoring** を選択してもアプリケーションは実行されたままになります。

| インストール方法 | アプリケーションの削除 |
| --- | --- |
| Windows スクリプト / EXE / Actions パッケージ | Windows 11: **設定 → アプリ → インストールされているアプリ**。Windows 10: **設定 → アプリ → アプリと機能**。**FlintEye → アンインストール**を選択し、データ保持の選択はデフォルトのままにします。 |
| macOS スクリプト | メニューバーアイコン → **Disable start at login and quit** を選択し、`~/Applications/FlintEye.app` をゴミ箱に移動します（またはカスタムインストールフォルダを使用）。ロールバック用のコピーが不要な場合は `FlintEye.previous.app` も削除してください。 |
| macOS DMG / ローカルビルド DMG | **Disable start at login and quit** を選択し、`/Applications/FlintEye.app` をゴミ箱に移動します（または選択したフォルダから削除）。 |
| Linux `--user` | ダウンロードしたスクリプトで `bash ./install.sh --user --uninstall` を実行します。 |
| Linux スクリプト / DEB | ログイン起動を無効にして終了し、`sudo apt-get remove flinteye` を実行します。 |
| Linux スクリプト / RPM | ログイン起動を無効にして終了し、`sudo dnf remove flinteye` を実行します。 |
| Docker Engine, ダウンロードした `compose.yaml` | 元のデプロイメントフォルダで `docker compose down` を実行します。 |
| Docker Desktop, ダウンロードした `compose.desktop.yaml` | 元のデプロイメントフォルダで `docker compose -f compose.desktop.yaml down` を実行します。ソースチェックアウトの場合は `-f deploy/compose.desktop.yaml` を使用してください。 |
| 開発用 Docker | チェックアウトのルートから `docker compose -f deploy/compose.dev.yaml down` を実行します。 |
| systemd | `sudo systemctl disable --now flinteye` を実行し、[手動インストールしたサービスとアプリケーションを削除](docs/STOP_AND_UNINSTALL.ja.md#systemd)します。 |
| 手動ソース / 仮想環境 | ログイン起動を無効にし、ランチャー/ターミナルプロセスやサービスを停止してから、データを保持した上で専用のチェックアウトおよび仮想環境を削除します。[ソースの削除 →](docs/STOP_AND_UNINSTALL.ja.md#manual-source-and-virtual-environment) |

ネイティブアプリの削除では、同梱されているPython/FastAPI、FFmpeg、FFprobe、MediaMTXも削除されます。Dockerは `down` 後もデータボリュームとキャッシュされたイメージを保持します。[Dockerの削除](docs/STOP_AND_UNINSTALL.ja.md#docker-compose)を参照してください。データの消去は、別途明確な選択が必要です。

[完全な削除ガイド：データの保存場所、オプションのデータ消去、起動設定の復旧、LAN証明書の削除 →](docs/STOP_AND_UNINSTALL.ja.md)

<a id="documentation"></a>
## ドキュメント

FlintEyeの使い方についての詳細は、**[ドキュメント](docs/README.ja.md)** をご覧ください。

| 入門ガイド | サーバーの運用 | 開発への参加 |
| --- | --- | --- |
| [インストール](docs/INSTALL.ja.md) | [Docker Compose](docs/DOCKER.ja.md) | [ソースのセットアップ](docs/MANUAL_INSTALL.ja.md) |
| [カメラと録画](docs/USER_GUIDE.ja.md) | [LANアクセスとsystemd](docs/DISTRIBUTION.ja.md) | [ビルドとリリース](docs/RELEASING.ja.md) |

<details>
<summary><strong>開発者デモ：Swagger API → WebRTC</strong></summary>

![SwaggerでカメラAPIを呼び出し、WebRTCビューを開く様子](images/api-webrtc.gif)

サインイン後に `/docs` を開き、`GET /api/v1/viewer/cameras` を試してから、同じFlintEyeサーバー上で返された `addresses.webrtc_url` を開きます。このデモでは、実際のUSBカメラと認証済みのローカルセッションを使用しています。[開発者用MP4の視聴/ダウンロード](images/api-webrtc.mp4?raw=true)。

</details>

<a id="license"></a>
## ライセンス

FlintEyeは、[追加の許可事項付き持続可能利用ライセンス](LICENSE)の下で**ソース利用可能（ソース・アベイルブル）**です。個人、非営利組織、大学、公的研究機関、企業を含む営利組織は、個人的または内部的な目的で利用および改変することができます。サービスプロバイダーは、顧客所有または顧客管理のインフラ（顧客の契約するクラウド環境を含む）上でのインストール、設定、改変、運用、保守に対して料金を請求することができ、FlintEye自体には料金を請求せずに必要なコピーを提供することができます。FlintEyeまたはその改変版を販売すること、あるいは有料のホステッドサービスとして提供することは、別途ライセンスが必要となります。[事例とサードパーティライセンス →](docs/LICENSING.ja.md)

<a id="acknowledgements"></a>
## 謝辞

- **[FFmpeg](https://ffmpeg.org/)** — カメラキャプチャ、映像処理、および再生変換。libx264を有効にしたFlintEyeの同梱ビルドはGPLライセンスです。リリースアセットには対応するソースとビルド手順が含まれています。
- **[MediaMTX](https://github.com/bluenviron/mediamtx)** — MITライセンスに基づくメディアトランスポートおよび録画。

サードパーティ製コンポーネントは元のライセンスを保持しており、FlintEyeの商業的制限からは除外されます。[サードパーティの権利表記](THIRD_PARTY_NOTICES.md)をご覧ください。
