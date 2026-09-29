# Linux サーバー構築／Zabbix 構築・設定・運用 手順書一式

2026-09-22 作成。成果物は本フォルダ直下の Word ファイル 2 本。

## 成果物

| ファイル | 文書番号 | 内容 | 分量 |
|---|---|---|---|
| `Linuxサーバー構築とZabbix構築・設定・運用手順書.docx` | ZBX-OPS-2026-001 | 業務環境向け。Linux サーバーの設計・構築から Zabbix の構築・監視設計・通知設計・運用・バージョンアップまで。全22章＋付録4編 | A4 約104ページ |
| `【学習用】WSL構築とWSL上のZabbix構築・設定・運用手順書.docx` | ZBX-LAB-2026-001 | この端末の WSL 上に学習環境を作り、監視設定から通知までを手を動かして学ぶ。全14章＋付録3編、ハンズオン14シナリオ | A4 約69ページ |

両文書とも表紙・改訂履歴・目次（TOC フィールド）・ヘッダー／フッター（ページ番号）付き。

## 前提バージョン（2026-09-22 時点で確認）

- Zabbix **7.0 LTS**（最新マイナー 7.0.30 / 2026-08-25）。7.4 の最新は 7.4.14。
  8.0 LTS は公式ライフサイクル表で「2026 年 Q3 リリース予定」だが、
  リリースノート上の最新成果物は **8.0.0beta2（2026-07-09）** で GA 未確認のため採用しない。
- OS: RHEL 9 系（AlmaLinux 9）を主、Ubuntu 24.04 LTS を従。
- DB: PostgreSQL 16（Zabbix 7.0 の対応範囲は 13.0〜18.X）。

## この端末の実測値（学習編 第3章に収録）

- WSL **2.4.11.0** / カーネル 5.15.167.4 / Windows 11 Pro 10.0.26300.9457
  → 2026-09-22 時点の WSL 最新安定版は **2.7.14**（更新を推奨）
- 導入済みディストロ: OracleLinux_9_1（既定）、**AlmaLinux-9（9.5、systemd 有効、root のみ）**、docker-desktop
- 論理プロセッサ 4 / 物理メモリ 15.8GB / WSL 割当メモリ 7,834MB / ルート FS 1,007GB
  （いずれも `.wslconfig` の既定値と整合）

## WSL 上の学習環境（2026-09-22 構築済み）

この端末の WSL（AlmaLinux-9）に、学習編 第9章の手順どおり Zabbix を実際に構築して検証済み。

| 項目 | 値 |
|---|---|
| ディストリビューション | AlmaLinux 9.8（構築時の `dnf update` で 9.5 → 9.8） |
| Zabbix | 7.0.30（サーバー／エージェント2／フロントエンド） |
| データベース | PostgreSQL 16.15（DB名 `zabbix` / ロール `zabbix`） |
| Web | nginx + php-fpm 8.0.30、`http://localhost:8080/` |
| DB パスワード | `ZbxLab2026`（学習用。`/etc/zabbix/zabbix_server.conf` と `/etc/zabbix/web/zabbix.conf.php` に平文で保持） |
| 画面ログイン | `Admin` / `zabbix`（**初回ログイン後に必ず変更すること**） |
| 構築前スナップショット | `%LOCALAPPDATA%\WSLBackup\AlmaLinux-9_before-zabbix_20260922-150737.tar`（0.92GB） |

### デスクトップショートカット

| 名前 | 動作 |
|---|---|
| `WSL学習環境 (AlmaLinux-9).lnk` | `wsl.exe -d AlmaLinux-9 --cd ~` でシェルを開く |
| `Zabbix 管理コンソール (WSL).lnk` | `%LOCALAPPDATA%\WSLShortcuts\start-zabbix-web.ps1` を実行。WSL起動→サービス起動→8080応答待ち→ブラウザ起動（コールドスタート実測 15 秒） |

### 元に戻す場合

```
wsl --shutdown
wsl --unregister AlmaLinux-9
wsl --import AlmaLinux-9 <配置先フォルダ> %LOCALAPPDATA%\WSLBackup\AlmaLinux-9_before-zabbix_20260922-150737.tar
```

## 記載の確からしさ

- 出典番号 `［n］` 付きの記述は公式ドキュメント（付録の出典一覧に URL）に基づく。
- 学習編は **【実測】/【文献】/【一般】** を本文中に明記。
  WSL 環境の確認（第3章）、**Zabbix の構築（第9章）**、**学習シナリオ1〜5・7〜11（第11章）**、
  デスクトップショートカット（第13.4節）は実測。
  未実施はシナリオ6（Windows エージェント導入を伴う）とシナリオ12〜14。
- 実機検証で判明した学習編の誤り・不足は修正済み。
  - **pg_hba.conf の変更手順が抜けていた**（RHEL 既定の `ident` のままでは `DBHost=localhost` で接続できない）→ §9.6(1) を追加
  - **`zabbix_get -k 'zabbix[...]'` は動かない**（内部アイテムはサーバー側が算出。`Invalid item key format` になる）→ シナリオ13 を修正し `zabbix_server -R diaginfo` に
  - **`php_value[date.timezone]` は既定の `zabbix.conf` に存在しない**（編集ではなく追記）→ §9.8 を修正
- シナリオ1〜11 の実行でさらに 5 件の誤り・不足を発見し修正（結果は学習編 §11.15）。
  - **シナリオ2 のキーが既定テンプレートと重複**して作成できない（`An item with key ... already exists`）→ 空きキーに差し替え
  - **`system.cpu.util` は従属アイテム**で更新間隔を持たない → 確認ポイントを訂正
  - **アクションは作成後の新規イベントにしか発火しない** → 注意書きを追加
  - **`Mounted filesystem discovery` は従属ルールで更新間隔を変更できない**、かつ **既定フィルタに tmpfs が無い**ため tmpfs は永久に検出されない → マクロ上書き手順に差し替え
  - **ログ監視の `skip` は監視開始前の行を読み飛ばす** → 待ち時間の注意を追加
- Zabbix の設定パラメータ表（既定値・設定可能範囲）は、配布元の
  `conf/zabbix_server.conf` `zabbix_proxy.conf` `zabbix_agentd.conf` を
  スクリプトで解析して転記しているため、手入力による転記ミスは起きない。
- アイテムキーは公式テンプレート定義（`templates/os/linux/template_os_linux.yaml` 他）で実在を確認済み。
  `vm.memory.utilization` は実在しない（正しくは `vm.memory.size[pavailable]` 等）点を本文で注記。

## ビルド方法

```
cd build
python doc1.py    # 業務編
python doc2.py    # 学習編
```

### build/ の構成

| ファイル | 役割 |
|---|---|
| `docxlib.py` | 共通ライブラリ。OOXML 子要素順序を守る `insert_ordered()`、和文フォント（eastAsia）指定、表・コード枠・注記枠、TOC フィールド、表紙、ヘッダー／フッター |
| `doc1.py` / `doc1_p1〜p3.py` | 業務編の本文 |
| `doc2.py` / `doc2_p1〜p2.py` | 学習編の本文 |
| `zabbix_*_opts.json` | 配布元 conf を解析した設定パラメータ一覧（既定値・範囲・説明） |

### この環境固有の注意（作り直す場合）

- ヘッダー／フッターの右寄せは**右タブストップが効かない**（本文幅ちょうどの位置に置いても
  右端に寄らず、直後のテキストが見出しに密着する）。罫線なしの 1 行テーブルで組むこと。
- python-docx 既定テンプレートの `<w:zoom w:val="bestFit"/>` は必須属性 `w:percent` を欠き
  XSD 検査に落ちる → `fix_settings()` で補う。
- `table.autofit = False` が生成する `tblLook` と自作の `tblLook` が重複するとスキーマ違反。
- Word COM は不安定。失敗したら `WINWORD` を全て落とし、`HKCU:\Software\Microsoft\Office\16.0\Word\Resiliency`
  を削除し、20 秒ほど待ってから再試行する。
