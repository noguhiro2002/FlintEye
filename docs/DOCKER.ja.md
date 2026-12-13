<a id="docker-compose"></a>
# Docker Compose

[English](DOCKER.md)

[ドキュメント](README.ja.md) · [GHCR公開設定](RELEASING.ja.md#ghcr-setup)

Docker EngineとComposeプラグインがインストールされたLinuxサーバー上でこの手順を使用します。
イメージは `linux/amd64` および `linux/arm64` を対象としています。Windows/macOSでは、ネイティブのデスクトップパッケージを使用することが推奨されています。
ホストのネットワーク機能により、ONVIF検出とWebRTCが維持されます。Docker DesktopのUSB転送機能は含まれていません。

<a id="install-without-cloning"></a>
## クローンせずにインストールする

FlintEye 1.2.0 には `ghcr.io/noguhiro2002/flinteye:1.2.0` を使用してください。公開済みバージョンは [GitHub Releases](https://github.com/noguhiro2002/FlintEye/releases) で、利用可能なイメージは [GHCR](https://github.com/users/noguhiro2002/packages/container/package/flinteye) で確認してください。公開前にビルドをテストする場合は、[候補アーカイブを読み込む](DEVELOPMENT_1_2_0.ja.md#validate-the-one-command-installer-before-publication)か、[ローカルでビルド](#build-the-development-image)してください。

公開されているパブリックイメージは、GitHubアカウントやトークンなしでプルできます。Dockerに期限切れの保存済み認証情報がある場合は、匿名でプルする前に `docker logout ghcr.io` を使用してください。管理者によるプライベートテストには、引き続き認証済みのアカウントと、`read:packages` を備えたクラシックトークンが必要です。これらは `docker login ghcr.io -u YOUR_GITHUB_USERNAME` のパスワードプロンプトに入力してください。トークンを `.env` やコマンド引数に入力しないでください。

同じバージョンのGitHub Releaseから [compose.yaml](https://github.com/noguhiro2002/FlintEye/releases/download/v1.2.0/compose.yaml) を新しいディレクトリにダウンロードし、`.env` を作成します。

```dotenv
FLINTEYE_IMAGE=ghcr.io/noguhiro2002/flinteye:1.2.0
```

デプロイを再現できるよう、正確なバージョンを固定してください。`latest` イメージは安定版リリースのみを追従します。既存のプロジェクトでは、`FLINTEYE_IMAGE` が Compose のデフォルト値を上書きするため、シェルと `.env` の設定を確認してください。

そのディレクトリから以下を実行します。

```sh
docker compose pull
docker compose up -d
docker compose exec flinteye cat /data/setup-token
```

http://127.0.0.1:18080 を開き、1回限りのトークンを入力して管理者パスワードを作成します。
リモートサーバーの場合は、まずSSHトンネルを作成します。

```sh
ssh -L 18080:127.0.0.1:18080 your-server
```

セットアップトークンをIssueに投稿したり、パスワードをコマンド引数に入力したりしないでください。
その他のLANユーザー向けには、[組み込み HTTPS とクライアント証明書の信頼](LAN_ACCESS.ja.md#enable-access)を設定してください。
HTTP/API/MediaMTXリスナーはループバック上で動作し続けます。また、WebRTCにはUDP 8189も必要です。

<a id="finish-setup-over-https"></a>
### HTTPS でセットアップを完了する

ComposeはLinuxのホストネットワークを使用します。新しいデータボリュームで起動する前に、`compose.yaml` と同じディレクトリにある `.env` に以下を設定します。例のアドレスと送信元範囲は、サーバーに割り当てられたアドレスと信頼するネットワークに置き換えてください。

```dotenv
FLINTEYE_LAN_ADDRESS=192.168.1.10
FLINTEYE_LAN_SOURCES=192.168.1.0/24
```

```sh
docker compose up -d --wait
docker compose exec flinteye python /opt/flinteye/flinteye.py --headless --connection-info
```

`/data/connection-guide` から公開証明書と信頼手順のみを閲覧端末に転送します。証明書を信頼する前に、サーバー上でフィンガープリントを照合してください。表示された HTTPS URL を開き、`/data/setup-token` の使い捨てコード（所有者が `docker compose exec flinteye cat /data/setup-token` で読み取ります）を使用してセットアップを完了してください。LAN セットアップで問題が報告された場合は、ローカル HTTP 経路を使用してください。既存のインストールを含むボリュームでは、接続設定が保持されます。カメラの音声を使用する場合は、映像デバイスの権限に加えて `/dev/snd` をマッピングし、コンテナユーザーにホストの audio グループを付与してください。Compose 内のオプションエントリを参照してください。


<a id="storage-and-cameras"></a>
## ストレージとカメラ

名前付きボリューム `flinteye-data` により、コンテナの置き換え後も設定、インベントリ、録画が保持されます。
プロセスはUID/GID 10001を使用します。バインドマウントされたフォルダは、そのIDで書き込み可能である必要があります。
Web UIで選択したパスは、コンテナ内のパスを指します。追加の録画ディスクは明示的にマウントしてください。

IPカメラにはネットワークアクセスが必要です。オプショナルのUSBマッピングは `compose.yaml` に示されています。ホストの実際のデバイスとビデオグループのGIDを選択してください。
オプションのネイティブRaspberry Pi CSIヘルパーはバンドルされていません。ARM64ビルドではUSB/IP入力が機能します。

<a id="update-and-rollback"></a>
## アップデートとロールバック

リリースノートを確認し、最初に設定とインベントリのバックアップを取ります。`.env` で固定されたバージョンを変更してから、以下を実行します。

```sh
docker compose pull
docker compose up -d
docker compose logs --tail=50 flinteye
```

コンテナを置き換えると、モニタリングが一時的に中断されます。アップデートが自動的に適用されることはありません。
ロールバックするには、`.env` 内の正確な以前の `ghcr.io/noguhiro2002/flinteye:VERSION` を元に戻し、`docker compose pull` と `docker compose up -d` を実行します。リリースで必要な場合は、対応する設定のバックアップを復元してください。アップグレードが検証されるまで、古いバージョンとその設定のバックアップを保持してください。

<a id="uninstall"></a>
## アンインストール

同じデプロイメントフォルダから、起動時に使用した同じ `.env` およびプロジェクトオプションを使用して以下を実行します。

```sh
docker compose down
```

これにより、データボリュームとバインドマウントされた録画ファイルを保持したまま、コンテナとそれらに付随するAPI/メディアプロセスが停止・削除されます。ダウンロードしたファイルを使用しているDocker Desktop環境では `docker compose -f compose.desktop.yaml down` を、チェックアウトしている場合は `docker compose -f deploy/compose.desktop.yaml down` を実行してください。開発イメージを使用している場合は、チェックアウトのルートから `docker compose -f deploy/compose.dev.yaml down` を実行してください。元の起動コマンドで使用したその他の `-f`、`-p` / `--project-name`、または `--env-file` オプションはそのまま維持してください。

通常の削除で `--volumes` / `-v` は追加しないでください。キャッシュされたイメージは個別に削除するまで残ります。イメージのクリーンアップについては[完全なDocker削除](STOP_AND_UNINSTALL.ja.md#docker-compose)を、録画や設定も完全に削除したい場合は[オプションのデータ完全消去](STOP_AND_UNINSTALL.ja.md#permanently-erase-data-optional)を参照してください。

<a id="build-the-development-image"></a>
## 開発イメージのビルド

リポジトリのチェックアウトから以下を実行します。

```sh
docker compose -f deploy/compose.dev.yaml up -d --build
docker compose -f deploy/compose.dev.yaml exec flinteye cat /data/setup-token
```

これによりローカルの `flinteye:development` イメージが作成されますが、公開はされません。
同じポートで開発インスタンスとインストール済みインスタンスを同時に実行しないでください。

<a id="if-the-mediamtx-download-times-out"></a>
### MediaMTXのダウンロードがタイムアウトする場合

`packaging/vendor.py` からの `TLS handshake operation timed out` エラーは、ビルドが上流のファイルをダウンロードできなかったことを意味します。これはコンパイラのエラーではなく、ネットワーク/ダウンロードの障害です。一時的な障害に対するダウンロードは最大3回まで再試行され、検証済みファイルが再利用されるようになりました。SHA-256およびTLS証明書のチェックは引き続き有効です。Goモジュール/ビルドキャッシュも重複する作業を削減します。

ホスト上でMediaMTXダウンロードキャッシュを準備するには、Python 3.11以降および最新のDocker Composeプラグイン（[2.17.0以降](https://docs.docker.com/reference/compose-file/build/#additional_contexts)）を使用して、チェックアウトのルートから次のコマンドを実行します。

```sh
python3 packaging/vendor.py media-cache
export FLINTEYE_VENDOR_CACHE="$(pwd)/vendor/downloads"
docker compose -f deploy/compose.dev.yaml up -d --build
```

信頼できるFlintEyeビルドから対応するMediaMTXソースアーカイブをすでに持っている場合は、再度ダウンロードする代わりにその固定ファイルをインポートしてください。`MEDIA_SOURCE_ARCHIVE` を実際のアーカイブパスに置き換えてください。

```sh
python3 packaging/vendor.py media-cache --from-source-archive MEDIA_SOURCE_ARCHIVE
export FLINTEYE_VENDOR_CACHE="$(pwd)/vendor/downloads"
docker compose -f deploy/compose.dev.yaml up -d --build
```

インポーターは、選択された3つのファイルを再利用する前に固定されたMediaMTX/HLSチェックサムと照合して検証します。任意のアーカイブパスを抽出することはありません。ソースのダウンロードは、どちらのCPUアーキテクチャでも機能します。別のバージョンのソースアーカイブは、そのチェックサムが現在のチェックアウトと一致する場合にのみ使用できます。

これによりバイパスされるのは、MediaMTXソース、HLSバンドル、およびライセンスのダウンロードのみです。ベースイメージ、システムパッケージ、Goモジュール、Pythonパッケージ、フロントエンドの依存関係には引き続きネットワークアクセスが必要です。それらが失敗した場合は、検証を無効にするのではなく、Dockerデーモン/ビルドのネットワークおよびプロキシ設定を確認してください。

このキャッシュを使用して再ビルドする場合は、`FLINTEYE_VENDOR_CACHE` を設定したままにしてください。設定しない場合、Composeは空のキャッシュコンテキストを使用し、通常通りダウンロードを行います。プロジェクト名と `flinteye-data` ボリュームは変更されません。リカバリ中に `down -v` を使用しないでください。


<a id="docker-desktop"></a>
## Docker Desktop

同じリリースの [compose.desktop.yaml](https://github.com/noguhiro2002/FlintEye/releases/download/v1.2.0/compose.desktop.yaml) をダウンロードし、`docker compose -f compose.desktop.yaml up -d` を実行してください。チェックアウトから実行する場合は `docker compose -f deploy/compose.desktop.yaml up -d` を使用します。このブリッジ設定は HTTP の TCP 18080 と WebRTC の UDP 8189 をホストのループバックのみに公開します。初回起動時に `docker compose -f compose.desktop.yaml exec flinteye cat /data/setup-token` を実行し、ホストのブラウザで `http://127.0.0.1:18080` を開いて使い捨てコードを使用してください。到達可能な IP カメラは手動で設定してください。USB 転送と ONVIF マルチキャスト探索には別の構成が必要です。Linux のホストネットワーク構成にはルートの Compose ファイルを使用します。どちらのファイルも、停止時の通常の録画完了処理に最大60秒を許容します。停止記録と最後の録画のデコード結果を確認してください。[LAN サーバーの設定](LAN_ACCESS.ja.md) · [実機確認](DEVELOPMENT_1_2_0.ja.md)