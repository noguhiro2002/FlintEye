<a id="advanced-reference-api"></a>

# 詳細リファレンス: API

[English](API.md)

[ドキュメント](../README.ja.md) · [手動インストール](../MANUAL_INSTALL.ja.md)

> これらはリポジトリルートから実行する低レベルのソース／開発向けコマンドです。
> パッケージ版アプリケーションについては、[ユーザーガイド](../USER_GUIDE.ja.md)を参照してください。
> 単体 MediaMTX の保持設定およびサービス設定は、FlintEye が管理するストレージには適用されません。
> リスナーはループバックに維持してください。LAN アクセスには、[配布ガイド](../DISTRIBUTION.ja.md)で説明されている認証付き HTTPS プロキシを使用します。

<a id="rest-api-keys"></a>
## REST API キー

ローカル認証の管理者でサインインし、**Settings → Advanced → Integrations & API → API access** を開きます。連携先の名前と権限を指定し、キーを発行します。発行時に表示されるキーをコピーして、連携先で保管してください。キーが非表示になった後も、Settings で名前、権限、失効状態を確認できます。紛失したキーや未使用のキーは失効させ、必要に応じて新しいキーを発行します。

どちらの権限でも、`/api/v1` 以下の次のパスに GET でアクセスできます。

- `/status/monitoring`, `/viewer/cameras`, `/multiview/views`, `/multiview/status`, `/recordings/streams`, `/recordings`

**Read and control monitoring** では、`/control/start`, `/control/stop`, `/control/restart` に POST して監視を操作できます。設備イベントの受信には[イベント録画の専用トークン](../USER_GUIDE.ja.md#event-recordings)を使います。カメラ設定、PTZ、キー管理、録画ファイルへのアクセスは、それぞれの操作に必要なユーザーでサインインしてください。

```bash
curl --fail-with-body \
  -H "Authorization: Bearer $FLINTEYE_API_KEY" \
  http://127.0.0.1:18080/api/v1/status/monitoring
```

別の端末から接続するときは、サーバーの稼働中の HTTPS アドレスを使い、接続元で CA を信頼します。無効・失効済みのキーは HTTP 401、キーの権限で許可されていない操作は HTTP 403 が返ります。[LAN 接続と証明書の手順](../LAN_ACCESS.ja.md)

<a id="11-unified-camera-orchestrator-api-uvc--multiview--mediamtx"></a>

## 11. FlintEye API（UVC / MultiView / MediaMTX）

`flinteye_app/orchestrator_api.py` は、以下を制御するための単一の REST API を提供します。

- カメラごとの UVC インジェストプロセス（`flinteye_app/workers/uvc_to_rtsp.py`）
- カメラごとの IP カメラインジェストプロセス
- マルチビュー合成プロセス（`flinteye_app/workers/multiview_to_rtsp.py`）
- MediaMTX サービス（Windows サービス / systemd / launchd / direct / external モード）
- ランタイム設定の永続化（`runtime.json`）
- スナップショットのキャプチャおよびストリームアドレスの取得

<a id="equipment-recording-events"></a>
### 設備のイベント録画

[Settings → Advanced → Integrations & API → Event recordings](../USER_GUIDE.ja.md#event-recordings) でイベント録画を有効にし、専用トークンを取得します。FlintEye を動かしている端末からはローカルの HTTP、別端末からは証明書を信頼済みの LAN HTTPS アドレスを使います。

```bash
curl --fail-with-body http://127.0.0.1:18080/api/v1/recording-events \
  -H "Authorization: Bearer ${FLINTEYE_EVENT_TOKEN}" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: press-03-alarm-42' \
  --data '{"camera_ids":["press-03","workbench"],"occurred_at":"2026-11-22T10:35:23+09:00","lookback_sec":45,"label":"Press 03 alarm"}'
```

`camera_ids` には、管理者として `GET /api/v1/cameras` で確認した ID を 1 件以上指定します。`occurred_at` にはオフセットまたは `Z` 付きの ISO 8601 時刻を指定します。省略時は受信時刻が使われます。この例では 10:34:38 から 10:35:23 までが対象区間です。通信を再試行するときに同じ `Idempotency-Key` と同じ内容を送ると、最初に受け付けたイベントが返ります。キーが同じで内容が異なる場合は HTTP 409 が返ります。

`202 Accepted` でイベント ID が返ります。イベントトークンを使って `GET /api/v1/recording-events/{event_id}` をポーリングするか、閲覧者または管理者セッションで **Recordings → Event recordings** を開いて状態を確認できます。`ready` は指定区間を保存したことを、`partial` は一部の映像が欠けていたことを、`unavailable` は該当する完了済み映像がなかったことを意味します。`waiting_recording` は現在のセグメントが閉じるまで続く場合があります。`waiting_storage` は元の保存先が再接続されるか空き容量が確保されると再開します。待機中のイベントは管理者が取り消せます。

イベントトークンではイベントの送信と状態の参照ができます。メディアの再生やダウンロードにはサインインが必要です。アーカイブには映像のフレーム境界で切り出された独立したクリップが含まれます。キューとアーカイブのインデックスは FlintEye のプロファイルに保持されます。一覧からの再生を維持するため、プロファイルとイベントフォルダーを一緒にバックアップしてください。

<a id="111-install-dependencies"></a>

### 11.1 依存関係のインストール

```bash
python3 -m pip install -c packaging/constraints.txt -r requirements.txt
```

<a id="112-required-env-keys"></a>

### 11.2 必須の `.env` キー

完全な一覧については、OS ごとのテンプレートを参照してください。

- `config/examples/.env.example.mac`
- `config/examples/.env.example.windows`
- `config/examples/.env.example.linux`

推奨される最小限のキー:

- `API_HOST=127.0.0.1`
- `API_PORT=18080`
- `AUTH_PROVIDER=local`
- `AUTH_VIEWER_AUTH_REQUIRED=true`
- `AUTH_SESSION_COOKIE_NAME=orch_session`
- `AUTH_SESSION_TTL_SEC=43200`
- `AUTH_LOCAL_ADMIN_USERNAME=admin`
- `AUTH_LOCAL_VIEWER_USERNAME=viewer`
- `AUTH_SESSION_SECRET=`（推奨: 手動ではなく `tools/manage_auth.py` で初期化）
- `AUTH_LOCAL_ADMIN_PASSWORD_HASH=`（推奨: 手動ではなく `tools/manage_auth.py` で初期化）
- `AUTH_LOCAL_VIEWER_PASSWORD_HASH=`（推奨: 手動ではなく `tools/manage_auth.py` で初期化）
- `API_ADMIN_TOKEN=` / `API_VIEWER_TOKEN=` / `API_BEARER_TOKEN=`（`AUTH_PROVIDER=legacy_token` を使用する場合のみ）
- `SNAPSHOT_TIMEOUT_SEC=3.0`（`/snapshot` がタイムアウトを返す場合は増やしてください）
- `LOG_DIR=./logs`
- `LOG_LEVEL=ERROR`
- `LOG_RETENTION=`（空欄 = `MTX_RECORD_DELETE_AFTER` に従う）
- `WEBAPP_TITLE=FlintEye`
- `WEBAPP_SIDEBAR_TITLE=FlintEye`
- `WEBAPP_FOOTER_TEXT=© 2026 Noguhiro. Sustainable Use License + additional permission.`
- `MTX_CONTROL_MODE=windows_service|systemd|launchd|direct|external`
- `MTX_SERVICE_NAME=mediamtx`
- `MTX_AUTOSTART_ON_API_START=true`（デフォルト）
- `MTX_RTSP_BASE_URL=rtsp://127.0.0.1:8554`
- `MTX_INTERNAL_RTSP_BASE_URL=rtsp://127.0.0.1:8554` 同一ホスト上のローカルパブリッシャープロセス用（任意、デフォルトは `MTX_RTSP_BASE_URL`）
- `MTX_WEBRTC_BASE_URL=http://127.0.0.1:8889`
- `MTX_MANAGED_ENABLED=false`（REST 経由で mediamtx.yml のグローバル/パスを編集する場合は `true` に設定）
- `MTX_CONFIG_PATH=<path-to-mediamtx.yml>`
- `MTX_RECORD_AUTO_APPLY=true`（デフォルト）

設定の優先順位:

- `runtime.json`（API で更新された値） > `.env` > 組み込みのデフォルト値

MediaMTX を（この API の外部で）手動起動する場合は、以下を設定してください。

- `MTX_CONTROL_MODE=external`
- `MTX_AUTOSTART_ON_API_START=false`（推奨）

`external` モードでは、`/control/start|stop|restart` はプロセスを管理せず、手動操作の案内を返します。

<a id="113-start-api-server"></a>

### 11.3 API サーバーの起動

```bash
python3 -m flinteye_app.orchestrator_api --env-file .env --runtime-file runtime.json
```

<a id="114-authentication"></a>

### 11.4 認証

推奨されるローカル認証のブートストラップ:

```bash
python3 -m tools.manage_auth init-local --runtime-file runtime.json
```

このコマンドは以下を実行します。

- パスワードハッシュを生成する
- セッションシークレットがない場合は生成する
- 認証ブロックを `runtime.json` に書き込む

ローカル認証のキー:

- `AUTH_PROVIDER=local`
- `AUTH_VIEWER_AUTH_REQUIRED=true|false`
- `AUTH_SESSION_COOKIE_NAME`
- `AUTH_SESSION_TTL_SEC`
- `AUTH_SESSION_SECRET`
- `AUTH_LOCAL_ADMIN_USERNAME`
- `AUTH_LOCAL_ADMIN_PASSWORD_HASH`
- `AUTH_LOCAL_VIEWER_USERNAME`
- `AUTH_LOCAL_VIEWER_PASSWORD_HASH`

レガシートークンモードも引き続きサポートされています。

- `AUTH_PROVIDER=legacy_token`
- `API_ADMIN_TOKEN`
- `API_VIEWER_TOKEN`
- `API_VIEWER_AUTH_REQUIRED=true|false`
- `API_BEARER_TOKEN`（レガシーフォールバック）

認証なしで利用できるエンドポイントには `GET /api/v1/health` と `GET /api/v1/status` があります。

既定の `AUTH_PROVIDER=local` では、サインイン済みのセッションで保護された操作を利用します。匿名の閲覧を許可するかは `AUTH_VIEWER_AUTH_REQUIRED` で指定します。設定変更および制限のない管理操作には管理者セッションが必要です。

[REST API キー](#rest-api-keys)は、上記の監視操作と情報取得の範囲で使います。機器のイベントには専用トークンを使います。`legacy_token` モードでは `API_ADMIN_TOKEN` と `API_VIEWER_TOKEN` を Bearer 認証に使い、閲覧の認証は `API_VIEWER_AUTH_REQUIRED` で指定します。

<a id="115-logging"></a>

### 11.5 ロギング

現在の実装では以下が出力されます。

- `logs/orchestrator.log`: オーケストレーター／API ランタイムログ
- `logs/uvc_cam1.log`, `logs/uvc_cam2.log`, ...: カメラごとのワーカーログ
- `logs/multiview.log`: マルチビューワーカーログ
- `logs/mediamtx.log`: MediaMTX direct モードのログ

ローテーションは日次で有効になっています。ローテーションされた古いログは保持期間に従って削除されます。

主なロギングキー:

- `LOG_DIR=./logs`
- `LOG_LEVEL=ERROR`
- `LOG_RETENTION=`: 空欄は `recording.record_delete_after` / `MTX_RECORD_DELETE_AFTER` を使用することを意味します
- `UVC_LOGLEVEL=error`
- `MV_LOGLEVEL=error`

<a id="115-api-documents-swagger--redoc"></a>

<a id="115-api-ドキュメントswagger--redoc"></a>
### 11.6 API ドキュメント（Swagger / ReDoc）

API サーバーが稼働している場合:

- Swagger UI: `http://127.0.0.1:18080/docs`
- ReDoc: `http://127.0.0.1:18080/redoc`
- OpenAPI JSON: `http://127.0.0.1:18080/openapi.json`

ローカル認証では、同じブラウザーで FlintEye にサインインしてから Swagger UI を開きます。セッション Cookie を使って操作できます。発行した REST API キーは、その権限で許された操作に使えます。`legacy_token` モードでは **Authorize** に設定済みの管理者または閲覧者の Bearer トークンを入力します。

<a id="116-main-endpoints"></a>

<a id="116-主なエンドポイント"></a>
### 11.7 主なエンドポイント

この一覧では主な操作を抜粋して紹介しています。完全なスキーマは、稼働中サーバーの `/docs` または `/openapi.json` を参照してください。

- `GET /api/v1/build` は、サインイン済みの閲覧者および管理者に対し、`version`、`release`、`channel`、`commit`、`dirty` を返します。完全なリリース表記により、プレビュー版と安定版ビルドを区別できます。
- `GET /api/v1/updates` は、管理者向けに選択中のチャンネルを確認します。成功した応答は 6 時間キャッシュされます。`GET /api/v1/diagnostics` は、管理者向けの診断アーカイブをダウンロードします。
- `GET /api/v1/status/monitoring` は、現在の監視状態を返します。管理者は起動時の設定に `GET /api/v1/monitoring/preferences` および `PATCH /api/v1/monitoring/preferences` を使用できます。
- `GET /api/v1/encoders` には管理者権限が必要です。保存済みの USB カメラには `target=uvc&camera_id=uvc_cam1`、合成映像には `target=multiview` を指定します。任意の `width` と `height` でテストサイズを選択できます。再テストするには `refresh=true` を指定します。`items` には使用可能なエンコーダー一覧が、`active` には準備完了したストリームパスと報告されたエンコーダーの対応が含まれます。ストリームの起動中は `active` マップが空になる場合があります。
- `GET /api/v1/recording-events/settings` と `PUT /api/v1/recording-events/settings` は管理者向けの操作です。イベントトークンでは `POST /api/v1/recording-events` と個別のイベント状態取得が認可されます。サインイン済みの閲覧者は `GET /api/v1/recording-events` を使用できます。[イベント API](#equipment-recording-events)

- `camera_id` には `GET /api/v1/cameras` の保存済み `id` を使います。設定変更後は MediaMTX の `path` と異なる場合があります。
- `GET /api/v1/health`
- `GET /api/v1/status`
- `GET /api/v1/status/processes`
- `GET /api/v1/status/mediamtx`
- `POST /api/v1/control/start`
- `POST /api/v1/control/stop`
- `POST /api/v1/control/restart`
- `GET /api/v1/config/effective`
- `GET /api/v1/config/runtime`
- `PUT /api/v1/config/runtime`
- `PATCH /api/v1/config/runtime`
- `POST /api/v1/config/apply`
- `GET /api/v1/uvc/devices`
- `GET /api/v1/uvc/devices/{device_id}`
- `POST /api/v1/uvc/devices/{device_id}/suggest`
- `POST /api/v1/uvc/devices/{device_id}/apply`
- `GET /api/v1/mediamtx/config`
- `PATCH /api/v1/mediamtx/config`
- `POST /api/v1/mediamtx/config/apply`
- `GET /api/v1/cameras`
- `POST /api/v1/cameras`
- `GET /api/v1/cameras/{camera_id}`
- `PATCH /api/v1/cameras/{camera_id}`
- `DELETE /api/v1/cameras/{camera_id}`
- `POST /api/v1/cameras/{camera_id}/enable`
- `POST /api/v1/cameras/{camera_id}/disable`
- `GET /api/v1/viewer/cameras`
- `GET /api/v1/viewer/info`
- `GET /api/v1/cameras/{camera_id}/addresses`
- `GET /api/v1/cameras/{camera_id}/snapshot`
- `GET /api/v1/multiview`
- `PATCH /api/v1/multiview`
- `POST /api/v1/multiview/enable`
- `POST /api/v1/multiview/disable`
- `GET /api/v1/multiview/views`
- `GET /api/v1/multiview/views/{view_id}/addresses`
- `GET /api/v1/multiview/views/{view_id}/snapshot`
- `GET /api/v1/streams/{stream_id}/addresses`
- `GET /api/v1/recordings/streams`
- `GET /api/v1/recordings`
- `GET /api/v1/recordings/files/{file_id}`

<a id="117-quick-api-examples"></a>

<a id="117-クイック-api-例"></a>
### 11.8 クイック API 例

既定のローカル認証を使う例です。プロンプトで管理者パスワードを入力します。Cookie は非公開の一時ファイルに保存し、シェル終了時に削除します。閲覧者の操作を確認する場合は、`admin` を設定済みの閲覧者名に置き換えます。`uvc_cam1` などの ID は、カメラ一覧で確認した値に置き換えてください。

```bash
BASE="http://127.0.0.1:18080"
COOKIE_JAR="$(mktemp)"
trap 'rm -f -- "$COOKIE_JAR"' EXIT
python3 -c 'import getpass, json; print(json.dumps({"username": "admin", "password": getpass.getpass("FlintEye password: ")}))' |
  curl --fail-with-body --cookie-jar "$COOKIE_JAR" \
    -H "Content-Type: application/json" --data-binary @- "$BASE/api/v1/auth/login"
```

ヘルス／ステータス:

```bash
curl "$BASE/api/v1/health"
curl "$BASE/api/v1/status"
```

検出された UVC カメラの一覧取得:

```bash
curl --cookie "$COOKIE_JAR" "$BASE/api/v1/uvc/devices"
```

1 台の UVC デバイスに対する推奨設定の取得:

```bash
curl -X POST "$BASE/api/v1/uvc/devices/<device_id>/suggest" \
  --cookie "$COOKIE_JAR" \
  -H "Content-Type: application/json" \
  -d '{"profile":"cam3","path":"uvc_cam3","camera_name":"UVC-CAM-03","use_device_index":false}'
```

検出された UVC デバイスをランタイムとプロセスに直接適用:

```bash
curl -X POST "$BASE/api/v1/uvc/devices/<device_id>/apply" \
  --cookie "$COOKIE_JAR" \
  -H "Content-Type: application/json" \
  -d '{"profile":"cam3","path":"uvc_cam3","camera_name":"UVC-CAM-03"}'
```

1 台のカメラの無効化／有効化:

```bash
curl -X POST --cookie "$COOKIE_JAR" "$BASE/api/v1/cameras/uvc_cam1/disable"
curl -X POST --cookie "$COOKIE_JAR" "$BASE/api/v1/cameras/uvc_cam1/enable"
```

マルチビューの無効化／有効化:

```bash
curl -X POST --cookie "$COOKIE_JAR" "$BASE/api/v1/multiview/disable"
curl -X POST --cookie "$COOKIE_JAR" "$BASE/api/v1/multiview/enable"
```

ランタイム設定のパッチ適用（例: マルチビューのビットレート変更）:

```bash
curl -X PATCH "$BASE/api/v1/config/runtime" \
  --cookie "$COOKIE_JAR" \
  -H "Content-Type: application/json" \
  -d '{"multiview":{"quality":{"bitrate":"2M","maxrate":"2M","bufsize":"2M"}}}'
```

MediaMTX 管理設定のパッチ適用（例: API リスナーを有効化し、パスごとのソースを設定）:

```bash
curl -X PATCH "$BASE/api/v1/mediamtx/config" \
  --cookie "$COOKIE_JAR" \
  -H "Content-Type: application/json" \
  -d '{
    "managed": {
      "enabled": true,
      "global": {
        "api": true,
        "apiAddress": "127.0.0.1:9997"
      },
      "paths": {
        "ipcam1": {
          "source": "rtsp://username:password@192.168.1.101:554/stream1",
          "sourceOnDemand": true
        }
      }
    },
    "recording": {
      "record_segment_duration": "1m",
      "record_delete_after": "5m",
      "playback_cache_delete_after": "24h"
    }
  }'
```

現在の MediaMTX 設定状態の取得／適用:

```bash
curl --cookie "$COOKIE_JAR" "$BASE/api/v1/mediamtx/config"
curl -X POST --cookie "$COOKIE_JAR" "$BASE/api/v1/mediamtx/config/apply"
```

スナップショットの取得:

```bash
curl --cookie "$COOKIE_JAR" "$BASE/api/v1/cameras/uvc_cam1/snapshot" --output cam1.jpg
curl --cookie "$COOKIE_JAR" "$BASE/api/v1/multiview/views/multiview_1/snapshot" --output mv1.jpg
```

実行時にスナップショットのタイムアウトを延長（例: 8 秒）:

```bash
curl -X PATCH "$BASE/api/v1/config/runtime" \
  --cookie "$COOKIE_JAR" \
  -H "Content-Type: application/json" \
  -d '{"snapshot":{"timeout_sec":8.0}}'
```

RTSP/WebRTC アドレスの取得:

```bash
curl --cookie "$COOKIE_JAR" "$BASE/api/v1/cameras/uvc_cam1/addresses"
curl --cookie "$COOKIE_JAR" "$BASE/api/v1/streams/multiview_1/addresses"
```

録画の一覧取得／再生:

```bash
curl --cookie "$COOKIE_JAR" "$BASE/api/v1/recordings/streams"
curl --cookie "$COOKIE_JAR" "$BASE/api/v1/recordings?stream_id=uvc_cam1&limit=20"
```
