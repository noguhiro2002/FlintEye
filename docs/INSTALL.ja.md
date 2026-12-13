<a id="install-flinteye"></a>
# FlintEye のインストール

[English](INSTALL.md)

[Documentation](README.ja.md)

**1.2.0** 向けの [Quick Install コマンド](../README.ja.md#quick-install)を使用するか、[GitHub Releases](https://github.com/noguhiro2002/FlintEye/releases) から該当するパッケージをダウンロードしてください。公開済みのタグを選び、ダウンロードしたファイルを対応する `SHA256SUMS` と照合してください。インストール後、**Information → System** で完全なリリースバージョン、チャネル、およびソースコミットを確認してください。[ソースからのセットアップ](MANUAL_INSTALL.ja.md) · [ローカル M1 DMG ビルド](LOCAL_MACOS_BUILD.ja.md) · [Docker イメージのビルド](DOCKER.ja.md#build-the-development-image)

<a id="choose-a-package"></a>
## パッケージの選択

| システム | パッケージ | 最小ターゲット |
| --- | --- | --- |
| Windows x64 / ARM64 | `FlintEye-VERSION-windows-ARCH-setup.exe` | Windows 10 22H2; Windows 11 |
| macOS Intel / Apple Silicon | `FlintEye-VERSION-macos-ARCH.dmg` | macOS 14 |
| Ubuntu x64 / ARM64 | `FlintEye-VERSION-linux-ARCH.deb` | Ubuntu 24.04 |
| Rocky Linux x64 / ARM64 | `FlintEye-VERSION-linux-ARCH.rpm` | Rocky Linux 9 / 10 |
| Raspberry Pi 4 / 5 | ARM64 DEB | 64-bit Raspberry Pi OS Bookworm またはそれ以降のテスト済みリリース |

ARCH は `amd64` または `arm64` です。これらは受け入れターゲットであり、すべてがテスト済みであることを主張するものではありません。
32 ビットシステムはサポートされていません。カメラの台数とパフォーマンスはハードウェアとストリームに依存します。

<a id="desktop-installation"></a>
## デスクトップへのインストール

- **Windows:** EXEを開き、セットアップに従います。現在のビルドでは、管理者パスワードの入力にブラウザが開きます。インストールはユーザーごとに行われ、スタートメニューのエントリが作成されます。
- **macOS:** DMGを開き、FlintEyeをアプリケーションフォルダにドラッグして開きます。ワンコマンドインストーラーは、個人の `~/Applications` フォルダを使用します。
- **Linux:** パッケージマネージャーで DEB/RPM を開き、アプリケーションメニューから FlintEye を起動します。システム全体へのパッケージインストールには管理者権限が必要です。ホームディレクトリにインストールする場合は、[Linux の `--user` 手順](../README.ja.md#install-without-administrator-privileges)に従ってください。

コマンドインストーラーは CPU を選択し、固定された1つのリリースのパッケージをダウンロードして、その SHA-256 を検証します。
コンピューター上でソフトウェアをコンパイルすることはありません。アップグレードする前に、実行中の FlintEye インスタンスを終了してください。
無人 Linux サーバーの場合は、デスクトップ UI を起動せずにインストールし、[systemd ガイド](DISTRIBUTION.ja.md#systemd)に従ってください。

ワンコマンドスクリプトのダウンロード中に `curl (23)` が報告された場合は、一時保存先の空き容量、ユーザーのクォータ、および最大ファイルサイズを確認してください。十分な空き容量があり書き込み可能な既存のディレクトリを `TMPDIR` に指定して再実行してください。`TMPDIR="/path/to/writable-directory" bash ./install.sh --user` は現在の Linux ユーザー向けにインストールします。システム全体の Linux インストールおよび macOS インストールでは `--user` を省略してください。

<a id="included-media-tools-and-macos-recovery"></a>
## 付属のメディアツールと macOS のリカバリ

<a id="screen-recording-requests-in-older-previews"></a>
### 以前のプレビュー版における画面収録リクエスト

FlintEye はデスクトップを録画しません。以前のカメラ検出では FFmpeg の `Capture screen` 入力が含まれており、カメラモードの照会中にこれらを開いていたため、繰り返しの **Screen Recording** 許可ダイアログが発生していました。**1.2.0-preview.3** 以降、画面入力は撮影モードの調査前に除外されます。また、保存されたカメラインデックスはキャプチャ前に確認されるため、削除されたカメラが古いインデックスを使って画面を選択することはありません。OBS 仮想カメラは引き続きカメラ入力としてサポートされます。FlintEye に画面収録の許可を与える必要はありません。マイクアクセスは別個のものであり、カメラの音声が有効な場合にのみ使用されます。実機での品質保証の一環として、Mac 上で繰り返しプロンプトが表示されないことを確認してください。

デスクトップパッケージには **MediaMTX、FFmpeg、FFprobe** が含まれています。個別の Homebrew や MediaMTX のインストールは不要です。macOS アプリでは、実行ファイルは `FlintEye.app/Contents/Frameworks/bin/` にあります。以前のプライベート ARM64 ビルドは検査され、3つすべてが含まれていました。

以前のプライベートな 1.1.0/1.1.1 macOS インストーラー（パブリックダウンロードではありません）は、保存された設定に一時的な `AppTranslocation` パスを保持する場合があります。そのディレクトリが消滅すると、MediaMTX はバンドルされているにもかかわらず起動できなくなります。UI に **Media server is unavailable** が表示され、カメラパブリッシャーが繰り返し再起動して、USB カメラのオンとオフが切り替わる場合があります。これは、`failed to start mediamtx:direct`、`FileNotFoundError`、および古い `AppTranslocation` パスを含む `orchestrator.log` エントリと一致します。プロセスが一度も起動しなかったため、`mediamtx.log` が存在しない可能性もあります。

これらの既存のインストーラーの場合:

1. メニューバーアイコンから **Quit FlintEye** を選択します。完全な `FlintEye.app` を `/Applications` に配置し、DMGを取り出し、インストールされたアプリを開きます。ブラウザを閉じただけでは FlintEye は停止しません。
2. 管理者としてサインインし、**Settings → Advanced → Runtime JSON** を開きます。ランタイム JSON で、`mediamtx.direct.command` の最初のアイテムのみを `/Applications/FlintEye.app/Contents/Frameworks/bin/mediamtx` に変更します。2番目のアイテム（お客様の `mediamtx.yml` パス）およびその他の設定はすべて変更しないでください。個人の Applications フォルダの場合は、`~` ではなく、フルパスの `/Users/YOUR_NAME/Applications/...` を使用してください。
3. **Replace Runtime & Restart** をクリックします。MediaMTX のステータスを確認し、Live View、録画、および再生を再試行します。このワークアラウンドを使用している間は、アプリをその場所に維持してください。

復旧のために `runtime.json` やデータディレクトリを削除しないでください。これらにはアカウントと設定が含まれています。別のデータディレクトリを選択していない場合、ログは `~/Library/Application Support/FlintEye/logs/` の下にあります。それでも起動に失敗する場合は、`orchestrator.log` および（存在する場合は）新しいエラーに関する `mediamtx.log` を確認してください。

FlintEye は起動するたびに現在のアプリの場所からバンドルされた実行ファイルを解決し、ユーザー設定を保持します。また、ログイン自動起動のための一時的な実行ファイルパスの保存も行いません。これらの修正は 1.1.3 プレビューインストーラーに含まれています。ネイティブの自動パッケージチェックは合格しましたが、実機カメラでの確認および隔離された状態での初回起動受け入れチェックは別の確認項目として残ります。古いプライベートインストーラーファイルは変更されません。

GitHub Actions を使用せずに独自の M1 Mac で更新されたソースをテストするには、[ローカル DMG ビルドガイド](LOCAL_MACOS_BUILD.ja.md)に従ってください。これには起動修復と統合された Settings インターフェイスが含まれており、既存のリリースダウンロードは変更されません。

<a id="unsigned-packages"></a>
<a id="publisher-trust-and-first-launch-approval"></a>
## 発行元の信頼と初回起動の承認

Windows パッケージにはパブリッシャー署名がありません。このリポジトリから想定通りのパッケージをダウンロードしたことを確認してください。
Windows で許可されている場合は、SmartScreenによって表示されるアプリケーションごとの確認を使用してください。

macOS パッケージは、Developer ID による公証なしのアドホック整合性署名を使用しています。現在のビルドでは、古いライセンスバンドルに誤ってコピーされたテスト/デバッグ用バイナリを含め、無効なバンドル署名が拒否されます。有効なアドホック署名であっても、信頼できるパブリッシャーが確立されるわけではなく、クリーンなマシンでは Gatekeeper による拒否が予想されます。ダウンロードしたアプリの初回起動は、引き続き明示的な受け入れチェックとなります。[アプリチェックに関する Apple の説明](https://support.apple.com/102445)および[署名検証](https://developer.apple.com/library/archive/technotes/tn2206/)を参照してください。
アプリを開こうとした後、macOS で **System Settings → Privacy & Security → Open Anyway** が要求される場合があります。
Gatekeeper をグローバルに無効にしたり、インストーラースクリプトで隔離属性を削除したりしないでください。
管理対象コンピューターでは、管理者の支援が必要になる場合があります。

Finder が **The file can't be found** と報告しても `Contents/MacOS/FlintEye` が存在する場合は、OS の信頼拒否も考えられます。報告された M1 のケースでは、実行ファイルとバンドル署名は有効でしたが、`amfid` がアドホック署名を拒否し、直接実行が終了コード 137 で終了しました。アプリごとの承認を試してください。公証の欠如は、MediaMTX の再インストールやアカウント/設定の削除では修復されません。インストーラーのメッセージは、ファイルのインストール、起動リクエスト、および初回起動の許可を区別します。ビルド時のテストでは、macOSのCI上で同様のOSによる拒否が確認されており、インストール後のAPI/GUIチェックは承認されるまで未実行のままとなります。[インストールライフサイクルチェック](INSTALLATION_QA.ja.md)を参照してください。

<a id="install-a-specific-version"></a>
## 特定のバージョンのインストール

特定のバージョンをインストールするには、GitHub Releases で該当するタグを選択してください。Latest リンクは安定版リリースを選択します。

そのリリースから `install.sh` または `install.ps1` をダウンロードして、ローカルで実行します。
各スクリプトは自身のリリースを固定します。バージョンを明示的に指定するには `--version 1.2.0`（シェル）または `-Version 1.2.0`（PowerShell）を使用してください。プレビュー版の場合は、バージョン引数に完全なサフィックスを含めてください。いずれの場合も、インストーラーのファイル名には数値のアプリケーションバージョンが使用されます。起動せずにインストールするには、`--no-start` または `-NoStart` を使用してください。

パッケージには、アプリケーションランタイムとメディアツールが含まれています。Linux デスクトップパッケージでは、必要なデスクトップライブラリをインストールするようにシステムのパッケージマネージャーに要求することもあります。

<a id="update-and-remove"></a>
## 更新とアンインストール

まずは [README の削除一覧表](../README.ja.md#uninstall)を確認し、完全な手順については[インストール方法に合った手順](STOP_AND_UNINSTALL.ja.md#remove-by-installation-method)に従ってください。macOS のスクリプトインストールは既定で `~/Applications` に配置されます。DMG からコピーした場合は、ドラッグして配置したフォルダから削除してください。

このガイドは、Windows 10/11、Linux DEB/RPM、Docker、systemd、およびソース環境をカバーしています。通常の削除ではアカウント、設定、録画が保持されます。[恒久的なデータ消去](STOP_AND_UNINSTALL.ja.md#permanently-erase-data-optional)は個別の選択肢です。

完全な停止、Windows のアンインストール動作、プログラム/データの場所、およびプロセスを実行し続ける古いインストーラーからの回復については、[FlintEye の停止とアンインストール](STOP_AND_UNINSTALL.ja.md)を参照してください。

更新する前に **Quit FlintEye** を選択してください。プロファイル、インベントリ、録画をバックアップし、ロールバック用に以前のインストーラーを保持してください。同じインストール方法、配置先、およびプロファイルを使用してください。Windows では、新しい EXE または PowerShell スクリプトを実行します。macOS では、実際に起動しているコピー（スクリプト版では既定で `~/Applications`）を置き換えてください。
再起動後、**Information → System** に **FlintEye 1.2.0 · stable** と表示されることを確認してください。ビルドコミットをリリースマニフェストと照合してから、カメラを確認し、以前の録画を再生してください。パッケージのファイル名だけでは Preview 13 と 1.2.0 を区別できません。
Linux で 1.2.0 のプレビュー版から 1.2.0 へアップグレードする場合は、新しいリリースのコマンドインストーラーを実行してください。ダウンロードしたアーカイブから再インストールするようパッケージマネージャーに要求します。
Linux の `--user` インストールの場合は、再度 `--user` を指定してください。macOS コマンドインストーラーは、以前のアプリを `FlintEye.previous.app` として保持します。次回のアップグレードの前に、そのバックアップを別の場所へ移動してください。

通常の削除では、録画と設定が保持されます。Windows のアンインストーラーには、デフォルトで「いいえ」とするデータ削除のプロンプトが個別に用意されています。
手動でデータを削除する前に、[データの場所](DISTRIBUTION.ja.md#recording-lifecycle)を参照してください。


<a id="first-launch-and-setup"></a>
## 初回起動とセットアップ

初回起動時に信頼するネットワークを選択してください。デスクトップアプリがローカルブラウザにセットアップ認証を渡すため、直接管理者パスワードを設定できます。セットアップを再開するには **Open FlintEye** を使用してください。**Address and setup assistance** には、手動入力用トークン、ローカルアドレス、および利用可能な場合は有効な HTTPS アドレスと証明書ガイドが表示されます。保持されたプロファイルがある場合は、既存のアカウントでサインインしてください。[1.2.0 受け入れチェックリスト](RELEASE_CHECKLIST_1_2_0.ja.md) · [LAN セットアップ](LAN_ACCESS.ja.md)
