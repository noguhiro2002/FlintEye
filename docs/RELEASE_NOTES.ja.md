# FlintEye v1.2.0

[English](RELEASE_NOTES.md)

<!-- build-metadata -->

<a id="changes-in-this-version"></a>
## FlintEye 1.2.0 の主な内容

- **ブラウザーからカメラを監視できます。** USB カメラや IP カメラを追加し、Multiview のタイルを配置して、完了した録画を再生またはダウンロードできます。カメラ音声は任意で使用でき、Live View では初期状態でミュートになっています。[ユーザーガイド](USER_GUIDE.ja.md)
- **H.264 エンコーダーを個別に選択できます。** USB 入力と Multiview のそれぞれで設定できます。Auto では利用可能なハードウェアをテストします。CPU エンコードを使う場合は `libx264` を選んでください。Windows x64 では NV12 フレームを Intel Quick Sync（`h264_qsv`）へ直接渡すようになり、Intel Iris Xe で確認されていた Direct3D テクスチャ確保エラーを修正しました。[エンコーダーガイド](USER_GUIDE.ja.md#video-encoders)
- **設備イベントまでの映像を保持できます。** **Settings → Advanced → Integrations & API → Event recordings** で専用のイベントトークンを作成してください。通常の監視用 API キーとは別に管理されます。[イベント録画](USER_GUIDE.ja.md#event-recordings)
- **LAN や VPN 経由で接続できます。** HTTPS を有効にし、各閲覧端末でそのインストール環境の証明書を信頼してください。[接続ガイド](LAN_ACCESS.ja.md)
- **録画とストレージを管理できます。** デスクトップから監視の停止、再開、アプリの終了を行えます。保持制限を設定でき、以前の録画保存先も引き続き利用可能な状態に保てます。[監視の操作](MONITORING.ja.md)

<a id="upgrade-from-a-preview"></a>
## プレビュー版からのアップグレード

**Quit FlintEye** を選んで終了し、プロファイル、録画台帳、録画データをバックアップしてください。`v1.2.0` 用のアセットをダウンロードしてください。1.2.0 のプレビュー版も同じ数値のパッケージファイル名を使用しています。Linux で同一バージョンを再インストールする場合は、対応するインストーラースクリプトを使用してください。完全なリリース情報とソースコミットは **Information → System** で確認できます。[インストールとアップグレード](INSTALL.ja.md#update-and-remove)

サーバーを更新するときは、同じ Compose プロジェクトとデータボリュームを使用してください。[Docker のアップグレードとロールバック](DOCKER.ja.md#update-and-rollback)

<a id="downloads"></a>
## ダウンロード

このリリースの「アセット」から、お使いのシステム用のインストーラーをダウンロードしてください：

| コンピューター | インストーラー |
| --- | --- |
| Windows x64 / ARM64 | `FlintEye-1.2.0-windows-amd64-setup.exe` / `FlintEye-1.2.0-windows-arm64-setup.exe` |
| macOS Intel / Apple Silicon | `FlintEye-1.2.0-macos-amd64.dmg` / `FlintEye-1.2.0-macos-arm64.dmg` |
| Ubuntu / Raspberry Pi OS (64-bit) | `FlintEye-1.2.0-linux-amd64.deb` / `FlintEye-1.2.0-linux-arm64.deb` |
| Rocky Linux | `FlintEye-1.2.0-linux-amd64.rpm` / `FlintEye-1.2.0-linux-arm64.rpm` |

Windows パッケージには発行元の署名がありません。macOS アプリは整合性確認用のアドホック署名を使い、Developer ID による署名・公証はありません。初回起動時に macOS の確認画面が表示された場合は、アプリを許可してください。[OS 確認手順](INSTALL.ja.md#unsigned-packages)

実機確認の 8 項目はすべて [Preview 13](https://github.com/noguhiro2002/FlintEye/releases/tag/v1.2.0-preview.13) で合格しました。オーナーはその結果をこのリリースに対して承認しました。これらの確認は安定版ビルドでは再実施していません。[実機確認の結果と変更点](RELEASE_CHECKLIST_1_2_0.ja.md#120-device-test-build)

`QA-RESULTS.json` は安定版ビルドに対する自動チェックを対象としています。また、手動の承認が必要な macOS のケースを明示しています。`distribution-manifest.json` の `device_acceptance` セクションには、実機確認に関する個別の判断が記録されています。[既知の問題](KNOWN_ISSUES.ja.md)

添付ファイルの検証には `SHA256SUMS` を使用してください。`build-manifest.json` には元のビルドが記録されています。`distribution-manifest.json` は、公開されたファイル、ソースおよびドキュメントのリビジョン、コンテナダイジェストを識別します。リリースには、対応するソース、ライセンス通知、英語および日本語のガイドが含まれています。

`documentation.zip` には、[Windows と macOS のランタイム通知](licenses/README.md)が含まれています。

<a id="container"></a>
## コンテナ

`linux/amd64` または `linux/arm64` には `ghcr.io/noguhiro2002/flinteye:1.2.0` を使用してください。Linux Docker Engine には `compose.yaml` を、Docker Desktop には `compose.desktop.yaml` を使用してください。[Docker ガイド](DOCKER.ja.md)

デプロイ前に[コンテナパッケージのアドバイザリ](INSTALLATION_QA.ja.md#container-advisories)を確認してください。ビルドスキャンでは、修正済みバージョンが記載されていない Critical 3 件および High 33 件の CVE が報告されました。

<a id="license"></a>
## ライセンス

個人、ならびに大学、公的研究機関、企業を含む非営利または営利組織は、個人用または内部目的でFlintEyeを使用および変更できます。プロバイダーは、顧客所有または顧客制御のインフラストラクチャ（顧客の契約クラウド環境を含む）上で、インストール、設定、変更、運用、保守に対する料金を請求し、FlintEye自体の料金を請求することなく必要なコピーを提供できます。FlintEyeまたはその改変版の販売、バンドル内でのソフトウェア料金の請求、または有料ホステッドサービスの提供には、別途ライセンスが必要です。英語版LICENSEが効力を持ち、旧バージョンのサードパーティの権利および付与内容は変更されません。
