<a id="installation-lifecycle-checks"></a>
# インストールライフサイクルのチェック

[English](INSTALLATION_QA.md) · [ドキュメント](README.ja.md)

選択したリリース、またはビルドの `public` フォルダーにある `QA-RESULTS.json` を使用してください。バージョンとコミットが `build-manifest.json` と一致することを確認してください。公開インストールの実行結果は個別に確認してください。`manual-required` が付いた成功ジョブには、実際に完了した段階のみが記録されます。

<a id="stable-build"></a>
## FlintEye 1.2.0

[ビルド 49064499190](https://github.com/noguhiro2002/FlintEye/actions/runs/49064499190) では、コミット `f3d1d4e4fa5f6a371b98f2d3110e7f2db0ca821e` から 8 本のインストーラーと 2 種類のコンテナアーカイブを生成しました。自動テストの 36 ケースのうち、28 ケースが全段階に合格しました。macOS インストーラーの 8 ケースでは、初回起動時に手動承認が必要でした。これら 8 ケースでは、インストールされたアプリの API とブラウザインターフェースはテストされていません。

`QA-RESULTS.json` の `physical_acceptance` フィールドには、ビルド時点の状態が反映されています。最終的な判定については、`distribution-manifest.json` の `device_acceptance` を確認してください。オーナーは、このリリースに対して 8 件すべての [Preview 13 の実機確認結果](RELEASE_CHECKLIST_1_2_0.ja.md#preview-13-device-results) を承認しました。安定版ビルドでは実機確認を再実施していません。

<a id="container-advisories"></a>
## 1.2.0 のコンテナアドバイザリ

2026年12月13日、Trivy により[ビルド 49064499190 の amd64 および arm64 イメージ](https://github.com/noguhiro2002/FlintEye/actions/runs/49064499190)に含まれる Debian 13 パッケージをスキャンしました。両レポートには重複を除いた同じ 36 件の CVE が記載されており、重要度は Critical が 3 件、High が 33 件です。複数のパッケージが同じアドバイザリを共有しているため、各レポートのパッケージ検出件数は 74 件です。レポートには修正済みのパッケージバージョンは記載されていません。[CI チェック](testing/CI_ACCEPTANCE.md)は修正が利用可能な検出項目をブロックし、それ以外の項目は確認用に保持します。

3 件の Critical 検出項目は、`libmbedcrypto16`（[CVE-2026-115490](https://security-tracker.debian.org/tracker/CVE-2026-115490)、[CVE-2026-116375](https://security-tracker.debian.org/tracker/CVE-2026-116375)）および `libxml2`（[CVE-2026-6653](https://security-tracker.debian.org/tracker/CVE-2026-6653)）に関するものです。これらはパッケージレベルの結果です。このスキャンでは、FlintEye が影響を受けるコードを呼び出しているかどうかは確定されません。デプロイ前に、`container-advisories-amd64` および `container-advisories-arm64` の各レポートを確認し、ディストリビューションの更新をチェックしてください。

<a id="previous-builds"></a>
## 過去のビルド

Preview 13 では、8本のインストーラーと2種類のコンテナアーカイブを生成しました。ビルド時の36ケースのうち28ケースが全段階を完了し、macOS の8ケースは初回起動の承認が必要でした。公開インストールのジョブは14件すべてが成功しました。オーナーから報告された実機テストと自動テストは、[実機チェックリスト](RELEASE_CHECKLIST_1_2_0.ja.md)で区別されています。[ビルド結果](https://github.com/noguhiro2002/FlintEye/actions/runs/48934944564) · [公開経路の検証結果](https://github.com/noguhiro2002/FlintEye/actions/runs/48944461872)

Preview 11 の配布ビルドでは8本のインストーラーと2種類のコンテナを作成しました。インストール検証は 36 件中 28 件で全段階に合格しました。macOS の 8 件は初回起動の手動許可が必要です。[ビルド結果](https://github.com/noguhiro2002/FlintEye/actions/runs/46340380916)・[Linux の USB カメラ2台による検証](testing/PREVIEW_11_USB.ja.md)

Preview 11 の公開配布物では、14件中12件がインストールから再インストールまでの7段階に合格しました。Windows の両アーキテクチャ、Linux 両アーキテクチャの DEB・RPM（ユーザー／システム導入）、両アーキテクチャの GHCR イメージを確認しました。macOS の2件はインストール・整合性確認・削除に合格し、初回起動は手動承認が必要です。[公開経路の検証結果](https://github.com/noguhiro2002/FlintEye/actions/runs/46352324174)

GitHub Actions で **インストール → API と画面操作 → 終了 → 削除 → データを保持した再インストール** を検証します。Preview 10 の対象は `6508296ff967bbb5505dc51936fe0c85d144a8c7` です。**ビルド時の36件中28件**が全7段階に合格しました。macOS の8件はインストール・整合性確認・削除に合格し、導入後の API・画面操作、終了、再インストールは初回起動の承認待ちです。[Preview 10 のビルド結果](https://github.com/noguhiro2002/FlintEye/actions/runs/45609459603)

**公開経路の14件中12件**が全7段階に合格しました。Windows の両スクリプト、Linux の DEB・RPM のシステム／ユーザー導入、GHCR の両アーキテクチャを含みます。macOS の2件は初回起動の承認待ちです。別端末やカメラを使う実機確認は未完了です。[Preview 10 の公開経路の結果](https://github.com/noguhiro2002/FlintEye/actions/runs/45624057667)

<a id="what-the-browser-checks"></a>
## ブラウザによるチェック内容

`frontend/tests/installed.mjs` は、API応答を置換することなく、インストールされたアプリケーションのHTTPサーバーに接続します。ブラウザ経由で管理者を作成し、組み込まれたリリース情報/コミットを確認し、2台の合成RTSPカメラを登録して設定を保存します。その後、Dashboard、Information、Settings、Live View、Multiview、Recordings の各画面を開き、WebRTC映像の進行と音声の受信をチェックします。また、実際の録画データの再生/ダウンロードと、閲覧者のログインおよび書き込み拒否の検証を行います。

音声は両方のカメラでオフの状態で開始されます。テストは1台のカメラを有効にし、標準録画音声（16-bit PCM、16 kHz、モノラル）を検証します。2台目のカメラは無音のままである必要があります。FFmpegは生成されたすべての録画を最後まで読み込み、デコードエラーがあれば失敗とみなします。物理的なカメラ、マイク、実際のパスワード、個人の映像は必要ありません。

**監視停止 (Stop monitoring)** は、APIを有効にしたままメディアプロセスを停止させる必要があります。設定の保存によってプロセスが再起動されてはなりません。通常の終了 (Quit) 要求では、削除前にAPIおよび所有しているメディアリスナーを閉じる必要があります。アンインストールでは、アカウント、設定、録画データを保持したままプログラムを削除しなければなりません。再インストールでは、管理者パスワードを再利用し、両方のカメラ、音声設定、録画インベントリを維持する必要があります。失敗後のクリーンアップによって通常の終了テストが合格状態になることはありません。

既存の合成フロントエンドテストは、これらの実際のバックエンドテストと並行して、エラー、応答速度、レスポンシブレイアウト、アクセシビリティをカバーしています。

映像を配信する仮想カメラは、アプリケーションのインストール先とは別の場所に隔離されたメディアツールのコピーを使用します。テスト実行中は、インストール済みの実行ファイルを開いたままにしたり、アンインストーラーがテスト用のカメラをアプリケーションプロセスとして誤認したりしないようにしてください。

<a id="build-time-matrix"></a>
## ビルド時のマトリックス

各ケースはビルドのソースコミットを使用します。インストーラーのケースでは既存のアーティファクトを再利用するため、手法ごとにアプリケーションを再コンパイルすることはありません。

| ホスト / ターゲット | CPU | インストール方法 |
| --- | --- | --- |
| Windows Server 2022 / Windows 11 ARM | x64 / ARM64 | EXE; ワンスクリプトインストーラー |
| macOS 15 および 26 | Intel / Apple Silicon | DMG; ワンスクリプトインストーラー |
| Ubuntu 24.04 desktop (使い捨てXvfbコンテナ内) | x64 / ARM64 | DEB、システム全体に入れるスクリプト、ユーザー用スクリプト（`--user`）; DEB 用の実際のデスクトップエントリ |
| Rocky Linux 9 desktop (使い捨てXvfbコンテナ内) | x64 / ARM64 | RPM、システム全体に入れるスクリプト、ユーザー用スクリプト（`--user`）; RPM 用の実際のデスクトップエントリ |
| Ubuntu 24.04 ホストVM | x64 / ARM64 | システム同梱のsystemdユニットと個別のQAサービス/状態ディレクトリ |
| Linux Docker Engine | x64 / ARM64 | Distribution Compose; ビルド済みイメージを使用した開発用Compose |
| Windows, macOS 15, Ubuntu 24.04 | x64 / ARM64 | 専用Python環境でのソーススナップショット |

**36の必須ケース**があります。macOSランナーは `latest` ではなく 15/26 および Intel/Apple Silicon に固定されています。[GitHubのランナーリファレンス](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)を参照してください。Windows Server CIはWindows 10の互換性を確立しません。Linuxコンテナは物理的なLinuxデスクトップではなく、Docker EngineはDocker Desktopではありません。

Linuxの `--user` は4ケースです。sudoがなく権限昇格を禁止したコンテナで実行します。APIとWeb画面の操作、起動中の削除拒否、アンインストール前後の設定と録画のハッシュ一致、再インストール後の再利用を確認します。

WindowsスクリプトのQAでは、サポートされている`-Silent -NoStart`オプションを使用し、その後インストール済みの実行ファイルを開始します。インターネット由来のメタデータは保持されます。対話型シェルの警告、SmartScreen、およびOS標準の許可ダイアログは、実機での確認項目となります。macOSスクリプトのQAでは、通常の `open` による起動要求を非同期で監視し、OSの承認ダイアログによって診断情報の収集が妨げられないようにします。

<a id="macos-installation-integrity-and-permission-are-separate"></a>
## macOSのインストール、整合性、および権限について

DMGおよびワンスクリプトの両インストール方法において、宣言された実行ファイル、有効な内部リンク、FlintEyeアイコン、および有効なアドホック整合性署名が生成される必要があります。その後、テストは `open FlintEye.app` を使用してLaunch Servicesを呼び出し、通常のダウンロード検疫を維持します。ヘッドレスサブプロセスや `codesign --verify` の成功単体では、通常の初回起動とはみなされません。

コミュニティパッケージにはDeveloper IDや公証がありません。macOSがアドホックな初回起動を明示的に拒否した場合、検証結果には `os_launch: manual-required` と記録され、API/GUI/終了/再インストールは `not-run` となりますが、削除チェックは行われます。これは**アプリケーションテスト合格ではありません**。この制限事項が開示された「開発中 (UNDER DEVELOPMENT)」プレビューに伴う場合があります。実行ファイルの欠落、破損した署名、認識されない起動失敗、または実行されたテストの失敗は、配布ファイルの集約を阻止します。このスイートは検疫の解除、Gatekeeperの無効化、または承認のシミュレーションを行うことはありません。

macOSで内部的なXProtectエラーが報告された場合、QAは同一ランナー上で、新たにコンパイルした「別の無害な検証用アプリ」を評価します。内部エラーのテキストは、アプリ名を置き換えた後に完全に一致しなければなりません。アプリ固有の追加の指摘事項や脅威判定が出た場合は、配布判定は不合格となります。この比較は、実行権限の付与やFlintEyeの動作を証明するものではありません。初回起動が拒否されたことが確認された場合でも、API/GUIテストは未実行のままとなります。

実際のMacでは、FlintEyeを開こうとした後、提示された場合は **システム設定 (System Settings) → プライバシーとセキュリティ (Privacy & Security) → このまま開く (Open Anyway) → 開く (Open)** を使用してください。管理されたMacでは管理者の支援が必要な場合があります。初回起動を記録し、承認後にAPI/GUI/削除チェックを繰り返してください。`amfid` による拒否は、実行ファイルが存在していても「The file can't be found（ファイルが見つかりません）」というエラーを引き起こす可能性があります。これに対処するためにアカウントや設定を消去しないでください。[インストールとOS確認](INSTALL.ja.md#unsigned-packages)を参照してください。

<a id="evidence-and-publication"></a>
## 証拠と公開

**Actions → Build release → Artifacts** を開いてください。各 `lifecycle-*` アーティファクトには `lifecycle.json`、ブラウザのスクリーンショット/ビデオ、Playwrightトレース、実際のAPI/ビルド情報、録画デコード/音声チェック、フィクスチャログ、および利用可能なアプリ/OSログが含まれています。ジョブが失敗した場合でも失敗の証拠はアップロードされます。すべての認証情報とメディアは合成されたものです。個人用プロファイルで自動テストの実行環境を再利用しないでください。

配布ファイルの集約には、完全なマトリックスと、コミット/リリースが一致する証拠が必要です。ケースの欠落、ステージの失敗、改ざんされたアーティファクト、または実際のブラウザでの証拠の欠落は `release-bundle` を阻止します。添付された `QA-RESULTS.json` は、CI完了ケースと、macOSの承認要件や保留中の物理環境での受け入れテストを区別します。既存のリリースやファイルは上書きされません。

`Diagnose existing installers`は、検証ツールやインストーラースクリプトを修正する間、アーカイブ済みのEXE、DMG、またはLinuxパッケージを再利用します。これは、コンパイル対象のアプリケーションとネイティブビルドの入力内容に変更がないことを検証し、診断用に差し替えたスクリプトを記録するものです。これらの検証記録は「配布判定」において明示的に拒否されます。配布前には、改めて完全な`Build release`の実行が必須となります。

承認済みの公開リリースが公開されると、**Published installation lifecycle** がさらに**14ケース**を実行します。ここでは、ローカルのパッケージ指定（package override）を使用せず、実際のリリースURLからスクリプトやパッケージを匿名でダウンロードし、チェックサム、タグ、コミットの検証を行い、スクリプトを実行します。また、GHCRのCPUイメージの両方を匿名でプルし、公開されたダイジェスト/コミットを確認した上で、Composeのライフサイクルを実行します。新しいQuick Install URLの推奨は、これらの結果を確認した後にのみ行ってください。アップロードが成功しただけでは、オンラインインストールの検証に合格したことにはなりません。本ワークフローは、選択したチェックアウトと一致する公開済みリリースに対しても手動で起動（dispatch）可能です。

<a id="earlier-preview-5-results"></a>
## Preview 5 の検証履歴

GitHub Actionsで **インストール → APIとブラウザ画面の動作 → 終了 → アンインストール → データを保持した再インストール** を検証します。**1.2.0-preview.5** は、ビルド時の必須32ケースのうち24ケースが全7段階に合格しました。macOSのインストーラー8ケースは、インストール、整合性、削除に合格しました。導入後のAPI・画面操作、終了、データを保持した再インストールの検証には、OSの初回起動承認が必要です。実機確認は未完了です。[ビルド結果](https://github.com/noguhiro2002/FlintEye/actions/runs/44712701442)

Windows ARM64のEXE版は、最初の検査で監視停止時に録画の完了を確認できませんでした。同じインストーラーを使った再検査では全7段階に合格しました。[Windows ARM64の再検査](https://github.com/noguhiro2002/FlintEye/actions/runs/44712701442/job/136250360304)

**1.2.0-preview.5** の公開スクリプトとGHCRイメージを使った再検証では、10ケース中8ケースが全工程に合格しました。macOSのIntel版・Apple Silicon版は、インストール、整合性、削除に合格しました。導入後のAPI・画面操作、終了、データを保持した再インストールの検証にはOSの初回起動承認が必要です。[公開経路の検査結果](https://github.com/noguhiro2002/FlintEye/actions/runs/44729094734)

最初の公開検査では、Linux x64のGHCRとmacOS ARM64のスクリプトが、導入前にGitHubの匿名REST APIの利用上限に達しました。公開タグの確認を匿名のGit HTTPS照会に切り替え、同じ配布ファイルとイメージで再検証しました。[最初の公開検査](https://github.com/noguhiro2002/FlintEye/actions/runs/44727482801)

<a id="run-the-harness-locally"></a>
## ローカルでのハーネス実行

ネイティブテストはインストール済み環境を削除します。必ず使い捨てのVMまたはQA専用の新規アカウントを使用してください。デフォルトのインストール環境、スタートアップ登録、および既存のデータディレクトリへの実行は拒否されます。通常のアカウントで `--disposable` を渡さないでください。ソーステストは、既存のFlintEyeインスタンスを停止させることなく、一時的なスナップショットと個別のプロファイル/ポートを作成します。

PythonとNodeを準備し、フロントエンドの依存関係をインストールし、ビルドを行い、`frontend/` から `npx playwright install chromium` を実行してください。QA環境で `python -m pip install httpx==0.28.1` を使用して自動テストの実行環境のHTTPクライアントをインストールします。一致するActionsアーティファクトを新規QA Mac上の `installer-input` に展開した状態で、以下を実行します：

```sh
python packaging/lifecycle.py --method macos-dmg --artifact-directory installer-input --output lifecycle-results/macos-dmg --disposable
```

その他の手法: `windows-exe`, `windows-script`, `macos-script`, `linux-deb`, `linux-deb-script`, `linux-rpm`, `linux-rpm-script`, `linux-deb-user-script`, `linux-rpm-user-script`, `linux-systemd`。LinuxパッケージのケースはDocker Engineを必要とします。ソースでは、検証済みのネイティブメディアバイナリを指定する `--method source --media-directory vendor/bin` を使用します。Composeでは `--method compose` または `--method compose-development` を使用し、`--image YOUR_ALREADY_BUILT_IMAGE` を指定します。それぞれがイメージを再構築することなく独自のプロジェクト/ボリュームを作成します。テスト対象と一致する公開ビルドをテストする場合を除き、デフォルトのリリース設定は変更しないでください。

<a id="checks-still-required-on-real-machines"></a>
## 実機でのチェック項目

安定版への昇格前には、[8つのデバイスゲート](RELEASE_CHECKLIST_1_2_0.ja.md)が必須となります：ネイティブメニュー/ウィンドウとアクセシビリティ、macOSの初回起動/カメラ/マイク権限、最初に問題が発生したWindows PCでの削除テスト、USBカメラ/再接続、スリープ、個別のLANクライアント/証明書の信頼、実際のDocker Desktopホストのビデオ、最小サポートOSバージョン、および24時間の動作確認。CIはユーザーのコンピューター上でこれらを承認することはできません。ビルドやブラウザのみのテストから合格と推測するのではなく、証拠を添えて合格、失敗、または未テストを記録してください。
