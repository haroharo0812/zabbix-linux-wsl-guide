# -*- coding: utf-8 -*-
"""本編 第9章〜第14章"""
import json
import os
import docxlib as D

HERE = os.path.dirname(os.path.abspath(__file__))


def _opts(fn):
    with open(os.path.join(HERE, fn), encoding="utf-8") as f:
        return {o["name"]: o for o in json.load(f)}


SRV = _opts("zabbix_server_opts.json")
AGT = _opts("zabbix_agentd_opts.json")
PRX = _opts("zabbix_proxy_opts.json")


def _row(src, name, jp, note=""):
    """設定ファイル原本から既定値・範囲を取り出して行を作る（値の転記ミスを防ぐ）。"""
    o = src.get(name, {})
    dflt = o.get("default", "")
    if dflt.startswith(name + "="):
        dflt = dflt[len(name) + 1:]
    return [name, jp, dflt if dflt else "（未設定）", o.get("range", "") or "－", note]


def build(doc):
    # ============================================================ 第9章
    D.h(doc, 1, "第9章　Zabbix サーバー／フロントエンドの導入", page_break=True)

    D.h(doc, 2, "9.1　導入方式")
    D.add_table(doc,
        ["方式", "内容", "採否の判断"],
        [
            ["公式リポジトリのパッケージ", "repo.zabbix.com から rpm / deb を導入", "本書の推奨。更新も dnf / apt で行える"],
            ["ディストリビューション標準リポジトリ", "OS 付属の zabbix パッケージ", "バージョンが古く選べない。原則採用しない"],
            ["ソースビルド", "tarball を configure / make", "特殊なコンパイルオプションが必要な場合のみ"],
            ["公式コンテナイメージ", "Docker / Podman で各コンポーネントを起動", "コンテナ基盤が既にある場合。\n本書の対象外"],
            ["仮想アプライアンス", "Zabbix 社提供の仮想マシンイメージ", "評価目的。本番での採用は\nOS 管理方針と合わない場合が多い"],
        ], [2.2, 2.8, 3.4], size=8.5)

    D.h(doc, 2, "9.2　RHEL 9 系での導入手順")
    D.body(doc, "以下は Zabbix 公式ダウンロードページが提示する手順である（AlmaLinux 9 / PostgreSQL / nginx）［10］。"
                "RHEL 9 本体の場合はリポジトリ URL の alma が rhel に変わるだけで、以降は同一である。")

    D.h(doc, 3, "(a) EPEL の除外設定とリポジトリ導入")
    D.add_code(doc, """# EPEL を導入済みの場合は Zabbix パッケージを除外する
# vi /etc/yum.repos.d/epel.repo
----------------------------------------
[epel]
...
excludepkgs=zabbix*
----------------------------------------

# Zabbix 公式リポジトリの導入（AlmaLinux 9）
# rpm -Uvh https://repo.zabbix.com/zabbix/7.0/alma/9/x86_64/\\
zabbix-release-latest-7.0.el9.noarch.rpm
# dnf clean all

# ※ RHEL 9 の場合
# rpm -Uvh https://repo.zabbix.com/zabbix/7.0/rhel/9/x86_64/\\
zabbix-release-latest-7.0.el9.noarch.rpm""", caption="a. リポジトリの導入［10］")

    D.h(doc, 3, "(b) パッケージの導入")
    D.add_code(doc, """# サーバー・フロントエンド・エージェント（PostgreSQL ＋ nginx 構成）
# dnf install zabbix-server-pgsql zabbix-web-pgsql zabbix-nginx-conf \\
              zabbix-sql-scripts zabbix-selinux-policy zabbix-agent

# エージェント 2 を使う場合は zabbix-agent を置き換える
# dnf install zabbix-agent2 zabbix-agent2-plugin-*

# ※ MySQL 構成の場合
# dnf install zabbix-server-mysql zabbix-web-mysql zabbix-nginx-conf \\
              zabbix-sql-scripts zabbix-selinux-policy zabbix-agent2""",
        caption="b. パッケージの導入［10］")
    D.add_table(doc,
        ["パッケージ", "内容"],
        [
            ["zabbix-server-pgsql", "Zabbix サーバー本体（PostgreSQL 版）"],
            ["zabbix-web-pgsql", "フロントエンドの PHP ファイルと PostgreSQL 用設定"],
            ["zabbix-nginx-conf", "nginx 用の設定ファイル（/etc/nginx/conf.d/zabbix.conf）"],
            ["zabbix-sql-scripts", "初期スキーマ（/usr/share/zabbix-sql-scripts/）"],
            ["zabbix-selinux-policy", "SELinux ポリシーモジュール"],
            ["zabbix-agent / zabbix-agent2", "自ホストを監視するためのエージェント"],
            ["zabbix-get / zabbix-sender", "動作確認・値送信用のコマンド（別途導入）"],
        ], [2.6, 5.4], size=8.5)

    D.h(doc, 3, "(c) データベースの作成とスキーマ投入")
    D.add_code(doc, """# データベースホスト側で実行
# sudo -u postgres createuser --pwprompt zabbix
# sudo -u postgres createdb -O zabbix zabbix

# Zabbix サーバー側で初期スキーマとデータを投入（作成したパスワードを入力）
# zcat /usr/share/zabbix-sql-scripts/postgresql/server.sql.gz | sudo -u zabbix psql zabbix""",
        caption="c. データベースの作成［10］")

    D.h(doc, 3, "(d) データベース接続情報の設定")
    D.add_code(doc, """# vi /etc/zabbix/zabbix_server.conf
----------------------------------------
DBHost=localhost          # 同一ホストなら localhost（空欄ならソケット接続）
DBName=zabbix
DBUser=zabbix
DBPassword=<パスワード>
# DBPort=5432
----------------------------------------

# 設定ファイルのパーミッション（パスワードが平文で入るため）
# chown root:zabbix /etc/zabbix/zabbix_server.conf
# chmod 640 /etc/zabbix/zabbix_server.conf""", caption="d. DB 接続設定［10］")
    D.add_note(doc, "パスワードを設定ファイルに平文で置きたくない場合は、Vault（HashiCorp Vault / "
                    "CyberArk）連携、または DBPassword の代わりに外部ファイルを参照する方法がある"
                    "（第19章参照）。", "tip")

    D.h(doc, 3, "(e) nginx と PHP の設定")
    D.add_code(doc, """# vi /etc/nginx/conf.d/zabbix.conf
----------------------------------------
server {
        listen          8080;                    # コメントを外して有効化
        server_name     zbx-srv01.example.local; # コメントを外して設定
        ...
}
----------------------------------------

# PHP のタイムゾーン（zabbix-web パッケージが php-fpm の設定を配置する）
# vi /etc/php-fpm.d/zabbix.conf
----------------------------------------
php_value[date.timezone] = Asia/Tokyo
php_value[max_execution_time] = 300
php_value[memory_limit] = 128M
php_value[post_max_size] = 16M
php_value[upload_max_filesize] = 2M
php_value[max_input_time] = 300
----------------------------------------""", caption="e. nginx / PHP 設定［10］")
    D.add_note(doc, "公式手順では listen 8080 が例示されている。80/443 で公開する場合は"
                    "その値に変更し、既定の nginx サイト設定（default_server）と競合しないよう"
                    "確認すること。", "note")

    D.h(doc, 3, "(f) サービスの起動と自動起動")
    D.add_code(doc, """# systemctl restart zabbix-server zabbix-agent nginx php-fpm
# systemctl enable  zabbix-server zabbix-agent nginx php-fpm

# 状態確認
# systemctl status zabbix-server --no-pager
# ss -ltnp | grep -E '10050|10051|8080'""", caption="f. サービス起動［10］")

    D.h(doc, 3, "(g) 起動確認")
    D.add_code(doc, """# サーバーログ（起動完了を示す行が出るまで確認）
# tail -f /var/log/zabbix/zabbix_server.log

# 正常時の例
#   Starting Zabbix Server. Zabbix 7.0.x (revision ...).
#   server #0 started [main process]
#   server #1 started [configuration syncer #1]
#   ...

# よくある失敗
#   "Cannot connect to database" → DBPassword / pg_hba.conf を確認
#   "database is not upgraded"   → スキーマ未投入
#   "cannot bind to [...]:10051" → ポート競合""", caption="g. ログ確認")

    D.h(doc, 2, "9.3　Ubuntu 24.04 LTS での導入手順")
    D.body(doc, "以下は公式ダウンロードページが提示する Ubuntu 24.04 / MySQL / nginx の手順である［12］。"
                "PostgreSQL を使う場合はパッケージ名の mysql を pgsql に読み替える。")
    D.add_code(doc, """# a. root シェルへ
$ sudo -s

# b. リポジトリの導入
# wget https://repo.zabbix.com/zabbix/7.0/ubuntu/pool/main/z/zabbix-release/\\
zabbix-release_latest_7.0+ubuntu24.04_all.deb
# dpkg -i zabbix-release_latest_7.0+ubuntu24.04_all.deb
# apt update

# c. パッケージの導入
# apt install zabbix-server-mysql zabbix-frontend-php zabbix-nginx-conf \\
              zabbix-sql-scripts zabbix-agent

# d. データベースの作成
# mysql -uroot -p
mysql> create database zabbix character set utf8mb4 collate utf8mb4_bin;
mysql> create user zabbix@localhost identified by '<パスワード>';
mysql> grant all privileges on zabbix.* to zabbix@localhost;
mysql> set global log_bin_trust_function_creators = 1;
mysql> quit;

# zcat /usr/share/zabbix-sql-scripts/mysql/server.sql.gz | \\
    mysql --default-character-set=utf8mb4 -uzabbix -p zabbix

# mysql -uroot -p
mysql> set global log_bin_trust_function_creators = 0;
mysql> quit;

# e. DB 接続設定
# vi /etc/zabbix/zabbix_server.conf
DBPassword=<パスワード>

# f. nginx 設定（Ubuntu ではパスが異なる）
# vi /etc/zabbix/nginx.conf
#   listen 8080;
#   server_name example.com;

# g. サービス起動
# systemctl restart zabbix-server zabbix-agent nginx php8.3-fpm
# systemctl enable  zabbix-server zabbix-agent nginx php8.3-fpm""",
        caption="Ubuntu 24.04 での導入［12］")
    D.add_table(doc,
        ["項目", "RHEL 9 系", "Ubuntu 24.04"],
        [
            ["リポジトリ導入", "rpm -Uvh <URL>", "wget ＋ dpkg -i ＋ apt update"],
            ["フロントエンド PHP", "zabbix-web-pgsql / zabbix-web-mysql", "zabbix-frontend-php"],
            ["nginx 設定ファイル", "/etc/nginx/conf.d/zabbix.conf", "/etc/zabbix/nginx.conf"],
            ["PHP-FPM サービス名", "php-fpm", "php8.3-fpm"],
            ["強制アクセス制御", "SELinux（zabbix-selinux-policy）", "AppArmor（専用パッケージなし）"],
            ["ファイアウォール", "firewalld", "ufw"],
        ], [1.8, 3.2, 3.0], size=8.5, caption="表9-1　RHEL 系と Ubuntu の差分")

    D.h(doc, 2, "9.4　OS 側の追加設定")
    D.add_code(doc, """# ファイアウォール（フロントエンドを 8080 で公開する場合）
# firewall-cmd --permanent --add-port=8080/tcp
# firewall-cmd --permanent --add-port=10051/tcp
# firewall-cmd --permanent --add-port=10050/tcp
# firewall-cmd --reload

# SELinux：非標準ポートで nginx を動かす場合
# semanage port -l | grep http_port_t
# semanage port -a -t http_port_t -p tcp 8080

# SELinux：Zabbix 関連のブール値を確認
# getsebool -a | grep zabbix""", caption="firewalld / SELinux")

    D.h(doc, 2, "9.5　導入後チェックリスト")
    D.add_table(doc,
        ["No", "確認項目", "確認方法", "判定"],
        [
            ["1", "zabbix-server が起動している", "systemctl status zabbix-server", "□"],
            ["2", "起動ログにエラーが無い", "tail -50 /var/log/zabbix/zabbix_server.log", "□"],
            ["3", "10051 で待ち受けている", "ss -ltnp | grep 10051", "□"],
            ["4", "DB に接続できている", "ログに DB エラーが無いこと", "□"],
            ["5", "nginx / php-fpm が起動している", "systemctl status nginx php-fpm", "□"],
            ["6", "フロントエンドに HTTP でアクセスできる", "curl -I http://localhost:8080/", "□"],
            ["7", "エージェントが起動している", "systemctl status zabbix-agent2", "□"],
            ["8", "自ホストの値が取得できる", "zabbix_get -s 127.0.0.1 -k agent.ping", "□"],
            ["9", "再起動後も全サービスが自動起動する", "reboot 後に再確認", "□"],
        ], [0.6, 3.6, 3.4, 0.7], size=8.5, align_center_cols=(0, 3))

    # ============================================================ 第10章
    D.h(doc, 1, "第10章　フロントエンド初期設定", page_break=True)

    D.h(doc, 2, "10.1　セットアップウィザード")
    D.body(doc, "ブラウザで http://<サーバー>:8080/ にアクセスすると、初回のみセットアップウィザードが表示される。"
                "以下の順に進める。")
    D.add_table(doc,
        ["手順", "画面", "入力・確認内容"],
        [
            ["1", "Welcome", "表示言語を選択（日本語を選べる）"],
            ["2", "前提条件の確認", "PHP のバージョンと拡張、php.ini の各値が OK であることを確認。\nNG があれば php-fpm 設定を修正して再読込"],
            ["3", "データベース接続設定", "DB 種別、ホスト、ポート、DB 名、ユーザー、パスワードを入力"],
            ["4", "設定のサマリ", "Zabbix サーバーのホスト（localhost）、ポート（10051）、\nインストール名を入力"],
            ["5", "設定ファイルの書き込み", "/etc/zabbix/web/zabbix.conf.php が生成される。\n書き込み失敗時は画面からダウンロードして手動配置"],
            ["6", "完了", "ログイン画面へ遷移"],
        ], [0.7, 2.3, 5.0], size=8.5, align_center_cols=(0,))
    D.add_note(doc, "HA 構成にする場合、zabbix.conf.php に Zabbix サーバーのアドレスを固定で"
                    "書いてはならない。フロントエンドは DB 経由でアクティブノードを自動判別する［13］。", "warn")

    D.h(doc, 2, "10.2　初回ログインと管理者パスワード")
    D.add_table(doc,
        ["項目", "初期値", "対応"],
        [
            ["ユーザー名", "Admin（大文字の A）", "そのまま使うか、別名の管理者を作成して無効化"],
            ["パスワード", "zabbix", "初回ログイン直後に必ず変更する"],
        ], [1.8, 2.0, 4.2], size=9)
    D.add_note(doc, "初期パスワードは公知である。インターネットから到達可能な場所に構築した場合、"
                    "変更前にアクセスされる可能性がある。構築時はファイアウォールで接続元を限定し、"
                    "ログイン後ただちに変更すること。", "warn")

    D.h(doc, 2, "10.3　表示設定の初期調整")
    D.add_table(doc,
        ["設定箇所", "項目", "推奨値", "理由"],
        [
            ["ユーザープロファイル\n（右上のユーザー名）", "言語", "日本語 (ja_JP)", "運用者が読みやすい"],
            ["同上", "タイムゾーン", "Asia/Tokyo", "OS と PHP の設定とは別に\nユーザーごとに持つ"],
            ["同上", "自動更新（Refresh）", "30 秒", "既定 30 秒。短くすると DB 負荷が上がる"],
            ["同上", "行数", "50〜100", "一覧の表示行数"],
            ["［管理］→［一般設定］→\n［GUI］", "既定の言語", "日本語 (ja_JP)", "新規ユーザーの既定値"],
            ["同上", "既定のタイムゾーン", "Asia/Tokyo", "同上"],
            ["同上", "障害表示", "未解決のみ／最新の値", "運用方針に合わせる"],
            ["［管理］→［一般設定］→\n［トリガー表示オプション］", "重大度の名称と色", "社内の障害レベル定義に合わせる", "通知文面と画面表示の用語を揃える"],
        ], [2.4, 1.8, 2.0, 2.8], size=8)
    D.add_note(doc, "日本語表示を選べない場合、OS に日本語ロケールが導入されていない可能性がある。"
                    "RHEL 系では glibc-langpack-ja、Ubuntu では language-pack-ja を導入し、"
                    "locale -a に ja_JP.utf8 が現れることを確認してから php-fpm と nginx を再起動する。", "tip")

    D.h(doc, 2, "10.4　HTTPS 化")
    D.body(doc, "監視画面には障害情報とホスト構成情報が集約されるため、HTTP のまま運用しない。"
                "自己署名証明書ではなく、社内 CA または公的 CA が発行した証明書を用いる。")
    D.add_code(doc, """# vi /etc/nginx/conf.d/zabbix.conf
----------------------------------------
server {
    listen 80;
    server_name zbx-srv01.example.local;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    http2 on;
    server_name zbx-srv01.example.local;

    ssl_certificate     /etc/pki/tls/certs/zbx-srv01.crt;
    ssl_certificate_key /etc/pki/tls/private/zbx-srv01.key;
    ssl_protocols       TLSv1.2 TLSv1.3;
    ssl_ciphers         HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers off;

    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Content-Type-Options nosniff always;
    add_header X-Frame-Options SAMEORIGIN always;

    root /usr/share/zabbix;
    # 以降は既定の location ブロックをそのまま使用
    ...
}
----------------------------------------

# nginx -t && systemctl reload nginx""", caption="nginx の HTTPS 設定例")

    D.h(doc, 2, "10.5　ユーザー・ユーザーグループ・ロール設計")
    D.add_table(doc,
        ["概念", "役割", "設計の考え方"],
        [
            ["ユーザーロール\n（User role）", "画面・機能・API の利用可否を定義", "「参照のみ」「運用」「管理」の 3 種程度に\n絞ると管理しやすい"],
            ["ユーザーグループ\n（User group）", "ホストグループに対する読取／書込権限、\n有効・無効、フロントエンドアクセス方式を定義",
             "組織や担当システム単位で作る。\n権限はグループにのみ付与し、個人には付けない"],
            ["ユーザー\n（User）", "個人アカウント。ロール 1 つと\nグループ 1 つ以上に所属", "共有アカウントを作らない。\n監査ログで個人を追跡できるようにする"],
        ], [1.8, 3.2, 3.4], size=8)
    D.add_table(doc,
        ["ロール例", "ユーザータイプ", "できること", "想定利用者"],
        [
            ["監視参照", "ユーザー", "ダッシュボード・障害一覧の閲覧のみ。\n設定変更不可", "利用部門、システム担当者"],
            ["運用", "管理者", "障害の確認・コメント登録、メンテナンス期間の登録、\n担当ホストの監視設定変更", "運用担当"],
            ["システム管理", "スーパー管理者", "全設定、ユーザー管理、一般設定、API 全権", "監視基盤管理者（最小人数）"],
            ["API 連携", "ユーザー／管理者", "API のみ許可、フロントエンドログイン不可", "自動化スクリプト、CMDB 連携"],
        ], [1.4, 1.4, 4.0, 1.8], size=8.5)
    D.add_note(doc, "Zabbix のユーザータイプは「ユーザー」「管理者」「スーパー管理者」の 3 種で、"
                    "スーパー管理者は全ホストへの完全な権限を持ち、ホストグループ権限による制限を受けない。"
                    "スーパー管理者の付与は最小限にする。", "warn")

    D.h(doc, 2, "10.6　認証方式")
    D.add_table(doc,
        ["方式", "内容", "設定箇所", "留意点"],
        [
            ["内部認証", "Zabbix の DB でパスワードを管理", "既定", "パスワードポリシーを\n［管理］→［認証］で設定できる"],
            ["LDAP", "Active Directory 等で認証", "［管理］→［認証］→［LDAP 設定］",
             "php の ldap 拡張が必要。\nJIT プロビジョニングに対応（7.0）［4］"],
            ["SAML", "IdP による SSO", "［管理］→［認証］→［SAML 設定］", "php の openssl 拡張が必要"],
            ["HTTP 認証", "Web サーバー側で認証", "［管理］→［認証］→［HTTP 設定］", "リバースプロキシとの併用時"],
            ["多要素認証（MFA）", "TOTP または Duo", "［管理］→［MFA］", "Zabbix 7.0 の新機能。\ncURL 拡張が必要［4］"],
        ], [1.4, 2.0, 2.4, 2.8], size=8)

    # ============================================================ 第11章
    D.h(doc, 1, "第11章　zabbix_server.conf の設定", page_break=True)

    D.h(doc, 2, "11.1　設定ファイルの位置と反映方法")
    D.add_table(doc,
        ["項目", "内容"],
        [
            ["設定ファイル", "/etc/zabbix/zabbix_server.conf"],
            ["追加読み込み", "Include=/etc/zabbix/zabbix_server.conf.d/*.conf"],
            ["ログ", "/var/log/zabbix/zabbix_server.log"],
            ["PID ファイル", "/run/zabbix/zabbix_server.pid"],
            ["反映方法", "systemctl restart zabbix-server（ほぼ全てのパラメータで再起動が必要）"],
            ["設定キャッシュのみ再読込", "zabbix_server -R config_cache_reload"],
            ["実行時ログレベル変更", "zabbix_server -R log_level_increase\nzabbix_server -R log_level_decrease"],
        ], [2.2, 6.0], size=8.5)
    D.add_note(doc, "運用中の調査でログレベルを上げるときは、log_level_increase を使えば"
                    "再起動せずに DebugLevel を一段上げられる。調査後は必ず元に戻すこと"
                    "（DebugLevel=4 以上はログ量が非常に多い）。", "tip")

    D.h(doc, 2, "11.2　主要パラメータ一覧")
    D.body(doc, "以下の既定値・設定可能範囲は、Zabbix 7.0 系の配布元設定ファイル（conf/zabbix_server.conf）"
                "の記載をそのまま転記したものである［14］。")

    D.add_table(doc,
        ["パラメータ", "説明", "既定値", "範囲", "備考"],
        [
            _row(SRV, "ListenPort", "トラッパーの待ち受けポート", "エージェント（アクティブ）と\nプロキシからの接続を受ける"),
            _row(SRV, "ListenIP", "待ち受けアドレス", "既定は全アドレス"),
            _row(SRV, "SourceIP", "送信元 IP アドレス", "複数 NIC 環境で固定したい場合"),
            _row(SRV, "LogType", "ログの出力先", "file / system / console"),
            _row(SRV, "LogFile", "ログファイルのパス", ""),
            _row(SRV, "LogFileSize", "ログローテートの閾値（MB）", "0 で自動ローテート無効"),
            _row(SRV, "DebugLevel", "ログの詳細度", "3 が標準。4 以上は調査時のみ"),
            _row(SRV, "Timeout", "収集処理のタイムアウト（秒）", "7.0 ではアイテム単位でも指定可"),
        ], [1.9, 2.3, 1.3, 1.2, 2.0], size=7.5, mono_cols=(0,),
        caption="表11-1　基本設定")

    D.add_table(doc,
        ["パラメータ", "説明", "既定値", "範囲", "備考"],
        [
            _row(SRV, "DBHost", "DB ホスト", "空欄でソケット接続"),
            _row(SRV, "DBName", "DB 名", ""),
            _row(SRV, "DBSchema", "スキーマ名", "PostgreSQL 等"),
            _row(SRV, "DBUser", "DB ユーザー", ""),
            _row(SRV, "DBPassword", "DB パスワード", "平文で保持されるため\nファイル権限を 640 にする"),
            _row(SRV, "DBPort", "DB ポート", "既定ポート以外を使う場合"),
            _row(SRV, "AllowUnsupportedDBVersions", "非対応 DB バージョンでの起動可否", "1 にすると警告のみで起動する。\n常用しない"),
        ], [2.6, 2.3, 1.1, 1.0, 1.9], size=7.5, mono_cols=(0,),
        caption="表11-2　データベース接続")

    D.add_table(doc,
        ["パラメータ", "説明", "既定値", "範囲", "チューニングの目安"],
        [
            _row(SRV, "StartPollers", "ポーラー（同期収集）プロセス数", "ポーラーのビジー率が 75% を超えたら増やす"),
            _row(SRV, "StartAgentPollers", "エージェント用非同期ポーラー数", "7.0 の新機能。大量のエージェント監視で増やす"),
            _row(SRV, "StartHTTPAgentPollers", "HTTP エージェント用非同期ポーラー数", "7.0 の新機能"),
            _row(SRV, "StartSNMPPollers", "SNMP 用非同期ポーラー数", "7.0 の新機能"),
            _row(SRV, "MaxConcurrentChecksPerPoller", "非同期ポーラー 1 つあたりの同時実行数", "7.0 の新機能"),
            _row(SRV, "StartPollersUnreachable", "到達不能ホスト用ポーラー数", "応答しない機器が多い環境で増やす"),
            _row(SRV, "StartPreprocessors", "前処理ワーカー数", "前処理キューが滞留するなら増やす"),
            _row(SRV, "StartTrappers", "トラッパー数", "アクティブチェック・プロキシ接続が多いなら増やす"),
            _row(SRV, "StartPingers", "ICMP 用プロセス数", "死活監視対象が多いなら増やす"),
            _row(SRV, "StartDiscoverers", "ディスカバリ用プロセス数", "ネットワークディスカバリ利用時"),
            _row(SRV, "StartHistoryPollers", "計算・内部アイテム用ポーラー数", ""),
            _row(SRV, "StartDBSyncers", "ヒストリシンカー数", "DB 書き込みが追いつかない場合に増やす"),
            _row(SRV, "StartAlerters", "通知送信プロセス数", "通知が滞留する場合に増やす"),
            _row(SRV, "StartEscalators", "エスカレーション処理プロセス数", ""),
            _row(SRV, "StartLLDProcessors", "LLD 処理プロセス数", "ディスカバリルールが多い場合"),
            _row(SRV, "StartTimers", "メンテナンス・時間関数処理プロセス数", ""),
            _row(SRV, "StartReportWriters", "レポート生成プロセス数", "定期レポート利用時は 1 以上にする"),
        ], [2.7, 2.2, 1.0, 1.0, 2.0], size=7.5, mono_cols=(0,),
        caption="表11-3　プロセス数")

    D.add_table(doc,
        ["パラメータ", "説明", "既定値", "範囲", "チューニングの目安"],
        [
            _row(SRV, "CacheSize", "設定キャッシュ", "ホスト・アイテム数に比例。使用率が 75% を\n超えたら倍にする"),
            _row(SRV, "CacheUpdateFrequency", "設定キャッシュ更新間隔（秒）", "短くすると設定反映が速いが DB 負荷が増える"),
            _row(SRV, "HistoryCacheSize", "ヒストリキャッシュ", "DB 書き込みが詰まると溢れる"),
            _row(SRV, "HistoryIndexCacheSize", "ヒストリ索引キャッシュ", "アイテム数に比例"),
            _row(SRV, "TrendCacheSize", "トレンドキャッシュ", "数値アイテム数に比例"),
            _row(SRV, "TrendFunctionCacheSize", "トレンド関数の計算結果キャッシュ", ""),
            _row(SRV, "ValueCacheSize", "バリューキャッシュ", "トリガー評価時の DB 参照を減らす。\n0 で無効（非推奨）"),
        ], [2.6, 2.3, 1.1, 1.2, 2.3], size=7.5, mono_cols=(0,),
        caption="表11-4　キャッシュ")

    D.add_table(doc,
        ["パラメータ", "説明", "既定値", "範囲", "備考"],
        [
            _row(SRV, "HousekeepingFrequency", "ハウスキーピング実行間隔（時間）", "0 で無効（TimescaleDB 利用時など）"),
            _row(SRV, "MaxHousekeeperDelete", "1 回の削除上限行数", "0 で無制限。大きくすると DB 負荷が跳ねる"),
            _row(SRV, "UnreachablePeriod", "到達不能と判定するまでの秒数", ""),
            _row(SRV, "UnreachableDelay", "到達不能ホストへの再試行間隔（秒）", ""),
            _row(SRV, "UnavailableDelay", "利用不可ホストへの再試行間隔（秒）", ""),
            _row(SRV, "HANodeName", "HA クラスタのノード名", "未設定ならスタンドアロン動作［13］"),
            _row(SRV, "NodeAddress", "フロントエンドが接続するアドレス:ポート", "HA 構成時に必須［13］"),
            _row(SRV, "WebServiceURL", "Web サービスの URL", "定期レポート利用時"),
            _row(SRV, "StatsAllowedIP", "内部統計の取得を許可する IP", "Zabbix 自身の監視に使う"),
            _row(SRV, "VMwareCacheSize", "VMware 用キャッシュ", "VMware 監視時"),
            _row(SRV, "StartVMwareCollectors", "VMware コレクタ数", "VMware 監視時"),
        ], [2.5, 2.4, 1.1, 1.1, 2.3], size=7.5, mono_cols=(0,),
        caption="表11-5　運用・冗長化")

    D.h(doc, 2, "11.3　規模別の設定例")
    D.add_table(doc,
        ["パラメータ", "既定", "小規模\n(〜500 NVPS)", "中規模\n(〜3,000 NVPS)", "大規模\n(〜10,000 NVPS)"],
        [
            ["StartPollers", "5", "10", "40", "100"],
            ["StartPollersUnreachable", "1", "2", "10", "20"],
            ["StartPreprocessors", "16", "16", "32", "64"],
            ["StartTrappers", "5", "10", "20", "40"],
            ["StartDBSyncers", "4", "4", "8", "16"],
            ["StartPingers", "1", "2", "10", "20"],
            ["CacheSize", "32M", "128M", "512M", "2G"],
            ["HistoryCacheSize", "16M", "64M", "256M", "1G"],
            ["HistoryIndexCacheSize", "4M", "32M", "128M", "512M"],
            ["TrendCacheSize", "4M", "32M", "128M", "512M"],
            ["ValueCacheSize", "8M", "128M", "512M", "2G"],
        ], [2.6, 1.0, 1.5, 1.5, 1.5], size=8, mono_cols=(0,), align_center_cols=(1, 2, 3, 4),
        caption="表11-6　規模別の設定値（目安）")
    D.add_note(doc, "表11-6 の値は一般的な出発点であり、公式に提示された推奨値ではない。"
                    "実際には内部アイテムでプロセスのビジー率とキャッシュ使用率を継続測定し、"
                    "「ビジー率 75% 超のプロセスを増やす」「キャッシュ空き 25% 未満なら倍にする」"
                    "という方針で段階的に調整するのが確実である（第20章）。", "warn")

    # ============================================================ 第12章
    D.h(doc, 1, "第12章　エージェントの導入", page_break=True)

    D.h(doc, 2, "12.1　エージェントとエージェント 2")
    D.add_table(doc,
        ["観点", "Zabbix エージェント", "Zabbix エージェント 2"],
        [
            ["実装言語", "C", "Go（一部 C を再利用）［15］"],
            ["拡張方式", "ローダブルモジュール、UserParameter", "プラグイン方式、UserParameter。\nローダブルモジュールは非対応［15］"],
            ["同時実行", "StartAgents でパッシブチェックの並列度を指定", "プラグインごとの Capacity で制御［15］"],
            ["接続数", "チェックごとに接続", "常時接続を活用し TCP 接続数を削減［15］"],
            ["アクティブチェック", "対応", "対応。加えて柔軟な間隔・スケジューリング間隔、\n1 サーバー内での並列実行に対応［15］"],
            ["固有パラメータ", "AllowRoot、User、LoadModule、StartAgents", "ControlSocket、Plugins.*、\nEnablePersistentBuffer、StatusPort［15］"],
            ["主なプラグイン", "－", "PostgreSQL、MySQL、Oracle、MSSQL、Redis、\nMemcached、Docker、Ceph、MongoDB など"],
            ["採否の目安", "軽量・実績重視、古い OS", "新規構築。DB やミドルウェアの監視を\nエージェント側で行いたい場合"],
        ], [1.4, 3.2, 3.8], size=8)

    D.h(doc, 2, "12.2　Linux への導入")
    D.add_code(doc, """# リポジトリを導入（第9章 (a) と同じ）
# rpm -Uvh https://repo.zabbix.com/zabbix/7.0/alma/9/x86_64/\\
zabbix-release-latest-7.0.el9.noarch.rpm
# dnf clean all

# エージェント 2 とプラグイン
# dnf install -y zabbix-agent2 zabbix-agent2-plugin-*

# 設定
# vi /etc/zabbix/zabbix_agent2.conf
----------------------------------------
Server=192.168.10.11                 # パッシブチェックを許可する送信元
ServerActive=192.168.10.11           # アクティブチェックの送信先
Hostname=web01.example.local         # Zabbix 上のホスト名と一致させる
# HostMetadata=linux:prod            # 自動登録に使う場合
----------------------------------------

# 起動
# systemctl enable --now zabbix-agent2

# ファイアウォール（パッシブ利用時）
# firewall-cmd --permanent --add-port=10050/tcp
# firewall-cmd --reload""", caption="Linux へのエージェント 2 導入")

    D.h(doc, 2, "12.3　Windows への導入")
    D.add_code(doc, """rem 公式 MSI（zabbix.com/download_agents）をサイレントインストールする例
msiexec /i zabbix_agent2-7.0.30-windows-amd64-openssl.msi /qn ^
  SERVER=192.168.10.11 ^
  SERVERACTIVE=192.168.10.11 ^
  HOSTNAME=win-ap01.example.local ^
  ENABLEPATH=1

rem 状態確認
sc query "Zabbix Agent 2"
powershell -c "Get-Content 'C:\\Program Files\\Zabbix Agent 2\\zabbix_agent2.log' -Tail 20"

rem Windows ファイアウォール
netsh advfirewall firewall add rule name="Zabbix Agent" ^
  dir=in action=allow protocol=TCP localport=10050 ^
  remoteip=192.168.10.11""", caption="Windows へのエージェント導入")
    D.add_note(doc, "MSI のファイル名とプロパティ名はバージョンにより異なる。導入前に"
                    "公式のエージェントダウンロードページで実際のファイル名を確認すること。", "note")

    D.h(doc, 2, "12.4　エージェント設定ファイルの主要パラメータ")
    D.add_table(doc,
        ["パラメータ", "説明", "既定値", "範囲", "備考"],
        [
            _row(AGT, "Server", "パッシブチェックを許可する送信元", "カンマ区切り。HA 構成では全ノードを列挙［13］"),
            _row(AGT, "ServerActive", "アクティブチェックの送信先", "HA 構成ではセミコロン区切り［13］"),
            _row(AGT, "Hostname", "自ホスト名", "Zabbix 上のホスト名と一致させる。\n不一致だとアクティブチェックが動かない"),
            _row(AGT, "HostnameItem", "Hostname を動的に決めるアイテムキー", ""),
            _row(AGT, "HostMetadata", "自動登録時に渡すメタデータ", "自動登録アクションの条件に使う"),
            _row(AGT, "HostInterface", "自動登録時に通知するインタフェース", ""),
            _row(AGT, "ListenPort", "待ち受けポート", ""),
            _row(AGT, "ListenIP", "待ち受けアドレス", ""),
            _row(AGT, "StartAgents", "パッシブチェックの同時処理数", "エージェント 2 には無い［15］"),
            _row(AGT, "RefreshActiveChecks", "アクティブチェック設定の更新間隔（秒）", ""),
            _row(AGT, "BufferSend", "バッファ送信間隔（秒）", ""),
            _row(AGT, "BufferSize", "送信バッファの値数", ""),
            _row(AGT, "MaxLinesPerSecond", "ログ監視の 1 秒あたり最大行数", "ログ量が多い場合に調整"),
            _row(AGT, "Timeout", "処理タイムアウト（秒）", ""),
            _row(AGT, "EnableRemoteCommands", "リモートコマンド実行の許可", "有効化は影響が大きいので原則 0"),
            _row(AGT, "AllowKey", "許可するアイテムキー", "system.run[*] を使う場合に限定指定する"),
            _row(AGT, "DenyKey", "拒否するアイテムキー", ""),
            _row(AGT, "UnsafeUserParameters", "UserParameter の危険文字を許可", "原則 0"),
            _row(AGT, "UserParameter", "独自アイテムの定義", "第12.7 節"),
            _row(AGT, "TLSConnect", "自分から接続する際の暗号化方式", "unencrypted / psk / cert"),
            _row(AGT, "TLSAccept", "受け付ける接続の暗号化方式", "同上（複数指定可）"),
            _row(AGT, "TLSPSKIdentity", "PSK の識別子", ""),
            _row(AGT, "TLSPSKFile", "PSK ファイルのパス", "zabbix ユーザーのみ読取可とする［16］"),
        ], [2.3, 2.6, 1.1, 0.9, 2.3], size=7.5, mono_cols=(0,),
        caption="表12-1　zabbix_agentd.conf / zabbix_agent2.conf の主要パラメータ［14］")

    D.h(doc, 2, "12.5　パッシブとアクティブの使い分け")
    D.add_table(doc,
        ["観点", "パッシブチェック", "アクティブチェック"],
        [
            ["通信方向", "サーバー → エージェント（10050）", "エージェント → サーバー（10051）"],
            ["必要な FW 設定", "監視対象側で 10050 を開放", "サーバー側で 10051 を開放"],
            ["NAT 越え", "不可（対象へ直接到達が必要）", "可能"],
            ["サーバー負荷", "ポーラーが同期的に待つため高い", "低い（エージェント側がまとめて送る）"],
            ["ログ監視", "不可", "可能（log / logrt / eventlog はアクティブ専用）"],
            ["設定反映", "設定キャッシュ更新後\n（CacheUpdateFrequency、既定 10 秒）", "上記に加えて RefreshActiveChecks\n（既定 5 秒）の間隔でエージェントが取りに来る"],
            ["ホスト名一致", "不要", "必須（Hostname と Zabbix ホスト名）"],
        ], [1.4, 3.2, 3.8], size=8.5)
    D.add_note(doc, "規模が大きい環境ではアクティブチェックを基本とし、"
                    "ICMP 死活監視と一部のパッシブ専用項目のみパッシブにする構成が扱いやすい。", "tip")

    D.h(doc, 2, "12.6　PSK による通信暗号化")
    D.body(doc, "Zabbix サーバーとエージェント間の通信は既定では暗号化されない。"
                "共有鍵（PSK）方式は証明書方式より導入が容易で、まず適用すべき対策である［16］。")
    D.add_code(doc, """# 1. PSK の生成（256 ビット）
# openssl rand -hex 32
af8ced32dfe8714e548694e2d29e1a14ba6fa13f216cb35c19d0feb1084b0429

# 2. エージェント側に PSK ファイルを配置
# echo "af8ced...0429" > /etc/zabbix/zabbix_agent2.psk
# chown zabbix:zabbix /etc/zabbix/zabbix_agent2.psk
# chmod 400 /etc/zabbix/zabbix_agent2.psk

# 3. エージェント設定
# vi /etc/zabbix/zabbix_agent2.conf
----------------------------------------
TLSConnect=psk
TLSAccept=psk
TLSPSKIdentity=PSK 001
TLSPSKFile=/etc/zabbix/zabbix_agent2.psk
----------------------------------------
# systemctl restart zabbix-agent2

# 4. フロントエンド側
#    ［データ収集］→［ホスト］→ 対象ホスト →［暗号化］タブ
#    ・サーバーからホストへの接続：PSK
#    ・ホストからサーバーへの接続：PSK
#    ・PSK identity：PSK 001
#    ・PSK：生成した 64 桁の16進文字列""", caption="PSK の設定手順［16］")
    D.add_table(doc,
        ["項目", "内容"],
        [
            ["最小鍵長", "128 ビット（16 バイト＝16 進数 32 桁）［16］"],
            ["推奨鍵長", "256 ビット（16 進数 64 桁）"],
            ["ファイル権限", "Zabbix ユーザーのみ読み取り可能とする［16］"],
            ["鍵の管理", "ホストごとに別の PSK を使うのが望ましい。\n全台共通鍵は 1 台の漏洩が全体に波及する"],
            ["反映タイミング", "設定キャッシュの同期後に暗号化接続が確立する［16］"],
        ], [1.8, 6.2], size=8.5)

    D.h(doc, 2, "12.7　UserParameter による独自監視")
    D.add_code(doc, """# vi /etc/zabbix/zabbix_agent2.d/custom.conf
----------------------------------------
# 引数なし
UserParameter=myapp.queue.length,/usr/local/bin/queue_len.sh

# 引数あり（$1 が第1引数）
UserParameter=myapp.status[*],/usr/local/bin/app_status.sh "$1"
----------------------------------------

# 動作確認（サーバー側から）
# zabbix_get -s 192.168.10.21 -k myapp.queue.length

# エージェントを再起動して反映
# systemctl restart zabbix-agent2""", caption="UserParameter")
    D.add_note(doc, "UserParameter はエージェントのタイムアウト（既定 3 秒）内に終了しなければならない。"
                    "時間がかかる処理は cron で定期実行してファイルに結果を落とし、"
                    "UserParameter ではそのファイルを読むだけにするか、zabbix_sender で"
                    "能動的に送る設計にする。", "tip")

    D.h(doc, 2, "12.8　動作確認コマンド")
    D.add_code(doc, """# パッシブチェックの疎通確認（サーバー側で実行）
# dnf install -y zabbix-get
# zabbix_get -s 192.168.10.21 -p 10050 -k agent.ping
1
# zabbix_get -s 192.168.10.21 -k agent.version
# zabbix_get -s 192.168.10.21 -k system.cpu.util
# zabbix_get -s 192.168.10.21 -k 'vfs.fs.size[/,pfree]'

# PSK を使っている場合
# zabbix_get -s 192.168.10.21 -k agent.ping \\
    --tls-connect=psk --tls-psk-identity="PSK 001" \\
    --tls-psk-file=/etc/zabbix/agent.psk

# 値の送信（バッチ結果の送信など）
# dnf install -y zabbix-sender
# zabbix_sender -z 192.168.10.11 -s "batch01.example.local" \\
    -k batch.result -o 0

# エージェント側で単体テスト
# zabbix_agent2 -t system.cpu.util
# zabbix_agent2 -p | head -40        # 全アイテムの値を表示""", caption="疎通確認")

    # ============================================================ 第13章
    D.h(doc, 1, "第13章　監視設定の基本", page_break=True)

    D.h(doc, 2, "13.1　オブジェクトモデル")
    D.add_table(doc,
        ["オブジェクト", "意味", "上位／下位の関係"],
        [
            ["ホストグループ", "ホストの集合。権限付与とフィルタの単位", "ホストを含む"],
            ["ホスト", "監視対象。1 つ以上のインタフェースを持つ", "テンプレートを適用し、\nアイテム／トリガーを持つ"],
            ["テンプレート", "アイテム・トリガー・グラフ・ディスカバリの\n定義をまとめた雛形", "ホストに適用する。\nテンプレート同士の入れ子も可"],
            ["アイテム", "収集する値そのもの。キーで指定する", "ホストまたはテンプレートに属する"],
            ["トリガー", "アイテムの値を評価する条件式。真で障害イベント", "1 つ以上のアイテムを参照する"],
            ["イベント", "トリガーの状態変化、ディスカバリ、自動登録などの記録", "アクションの起点"],
            ["アクション", "イベント発生時に行う処理（通知・コマンド実行）", "条件と操作の組"],
            ["タグ", "ホスト／アイテム／トリガーに付ける キー=値 のラベル", "フィルタ・通知条件・\n相関に使う"],
        ], [1.6, 3.6, 3.2], size=8)

    D.h(doc, 2, "13.2　ホストとインタフェース")
    D.add_table(doc,
        ["設定項目", "内容", "設計上の注意"],
        [
            ["ホスト名", "システム内で一意の識別子", "エージェントの Hostname と一致させる"],
            ["表示名", "画面に表示される名前", "日本語可。未入力ならホスト名が使われる"],
            ["テンプレート", "適用するテンプレート", "直接アイテムを作らずテンプレートで管理する"],
            ["ホストグループ", "所属グループ（複数可）", "権限設計の単位"],
            ["インタフェース", "エージェント／SNMP／JMX／IPMI の\n接続先（IP または DNS、ポート）", "1 ホストに複数種別を持てる。\n既定インタフェースを明示する"],
            ["監視されている", "有効／無効", "無効化すると収集もトリガーも止まる"],
            ["タグ", "ホストレベルのタグ", "env=prod、system=sales など"],
            ["マクロ", "ホスト固有のパラメータ", "閾値をホストごとに変える際に使う"],
        ], [1.6, 3.4, 3.4], size=8)

    D.h(doc, 2, "13.3　テンプレート運用")
    D.body(doc, "監視設定はテンプレートで管理し、ホストに直接アイテムを作らないのが原則である。"
                "ホスト直付けのアイテムが増えると、設定の一括変更ができなくなり、"
                "「このホストだけ監視項目が違う」という状態の把握が困難になる。")
    D.add_table(doc,
        ["運用方針", "内容"],
        [
            ["公式テンプレートを基点にする", "［データ収集］→［テンプレート］に多数の公式テンプレートが同梱されている\n（Linux by Zabbix agent、Windows by Zabbix agent、"
             "各種 DB、ネットワーク機器など）"],
            ["公式テンプレートは直接編集しない", "バージョンアップ時に上書きされる可能性があるため、\nコピーして自社用テンプレートを作るか、上位テンプレートとして入れ子にする"],
            ["閾値はマクロで外出しする", "テンプレート内の閾値を {$CPU.UTIL.CRIT} のようなマクロにしておき、\nホスト側のマクロで上書きする"],
            ["テンプレートを階層化する", "「共通OS監視」＋「役割別（Web/DB/AP）」のように分けて組み合わせる"],
            ["変更はエクスポートで差分管理", "YAML / JSON / XML でエクスポートし、構成管理リポジトリで履歴を残す"],
        ], [2.4, 5.8], size=8.5)

    D.h(doc, 2, "13.4　アイテムの設定項目")
    D.add_table(doc,
        ["項目", "内容", "設計の注意"],
        [
            ["名前", "画面に表示される名前", "命名規則を統一する"],
            ["タイプ", "収集方式（エージェント、SNMP、計算 など）", "第2.4 節参照"],
            ["キー", "収集対象を指定する識別子\n例：system.cpu.util[,idle]", "キーの引数で対象を指定する"],
            ["データ型", "数値（整数）／数値（浮動小数）／文字列／ログ／テキスト", "型を誤ると値が「サポートされていません」になる"],
            ["単位", "B、bps、%、s、uptime など", "単位を入れるとグラフが自動で読みやすくなる"],
            ["更新間隔", "収集間隔（1m、30s など）", "短いほど NVPS が増える。\n必要性の低い項目を 1 分にしない"],
            ["カスタム間隔", "時間帯別の間隔、スケジューリング間隔", "夜間だけ間隔を延ばす等"],
            ["ヒストリの保存期間", "生値の保持期間（既定 31 日 / 90 日など）", "容量に直結する"],
            ["トレンドの保存期間", "1 時間ごとの集計値の保持期間（既定 365 日）", "文字列型では保持されない"],
            ["値のマッピング", "数値を意味のある文字列に変換", "0→OK、1→NG など"],
            ["前処理", "取得値の加工", "第13.5 節"],
            ["タグ", "アイテムレベルのタグ", "component=cpu など"],
        ], [1.8, 3.4, 3.2], size=8)
    D.add_note(doc, "「収集間隔を短く、保持期間を長く」は最も容量を食う設定である。"
                    "本当に 1 分間隔が必要な項目はごく一部であり、多くは 5 分間隔で足りる。"
                    "設計段階で項目ごとに間隔と保持期間を決めておくこと。", "warn")

    D.h(doc, 2, "13.5　前処理（プリプロセッシング）")
    D.add_table(doc,
        ["分類", "ステップ", "用途"],
        [
            ["テキスト", "正規表現、置換、トリム、XML XPath、JSONPath、\nCSV から JSON、SNMP walk 値", "生の応答から必要な値を切り出す"],
            ["算術", "カスタム乗数、単純変化、秒間変化率", "カウンタ値を差分・レートに変換する"],
            ["変換", "ブール→10進、8進→10進、16進→10進、JavaScript", "任意の変換は JavaScript で書ける"],
            ["検証", "範囲内／範囲外、正規表現一致／不一致、\nエラーチェック（JSON・XML・正規表現）", "異常値の除去、エラー応答の判定"],
            ["スロットリング", "重複値を破棄、心拍付きで破棄", "変化が無いときに保存しないことで容量を削減"],
            ["プロメテウス", "Prometheus パターン、Prometheus から JSON", "エクスポーターの出力を取り込む"],
        ], [1.2, 3.8, 3.2], size=8)
    D.add_note(doc, "1 回の HTTP 取得で複数の値を得たい場合は、「マスターアイテム」で本文を取得し、"
                    "「従属アイテム」で JSONPath 抽出する構成にすると、対象への接続回数を 1 回に抑えられる。", "tip")

    D.h(doc, 2, "13.6　トリガーと条件式")
    D.body(doc, "トリガー式は「関数(/ホスト/アイテムキー,パラメータ) 演算子 値」の形で書く。")
    D.add_table(doc,
        ["関数", "意味", "記述例"],
        [
            ["last()", "最新の値", "last(/web01/agent.ping)=0"],
            ["min() / max() / avg()", "期間内の最小・最大・平均", "avg(/web01/system.cpu.util,5m)>90"],
            ["sum() / count()", "合計・件数", "count(/web01/log[...],5m,\"like\",\"ERROR\")>0"],
            ["change() / diff()", "直前値との差分・変化有無", "change(/sw01/ifOperStatus)<0"],
            ["nodata()", "指定期間に値が来ていない", "nodata(/web01/agent.ping,5m)=1"],
            ["timeleft()", "閾値到達までの予測時間", "timeleft(/db01/vfs.fs.size[/,free],1h,10G)<7d"],
            ["fuzzytime()", "値と現在時刻の差", "fuzzytime(/srv/system.localtime,60s)=0"],
            ["find()", "条件に一致する値の有無", "find(/web01/log[...],,\"regexp\",\"FATAL\")=1"],
            ["trendavg()", "トレンドの平均（長期比較）", "trendavg(/db01/system.cpu.util,1d:now/d)>80"],
        ], [1.8, 2.4, 4.0], size=8, mono_cols=(2,))
    D.add_table(doc,
        ["設定項目", "内容", "設計の注意"],
        [
            ["深刻度", "未分類／情報／警告／軽度の障害／重度の障害／致命的な障害", "通知条件の主要な分岐要素。\n社内の障害レベルと対応付ける"],
            ["条件式", "障害と判定する式", "ホストをまたぐ参照も可能"],
            ["正常イベントの生成", "条件式／回復条件式／なし", "復旧条件を別に書ける（ヒステリシス）"],
            ["障害イベント生成モード", "単一／複数", "複数にすると同一条件で複数イベントが立つ"],
            ["手動クローズを許可", "有効／無効", "自動復旧しない事象（ログ検知等）で有効にする"],
            ["依存関係", "他のトリガーに従属させる", "上位機器のダウン時に配下の通知を抑止する"],
            ["タグ", "トリガータグ", "通知先の振り分けに使う"],
        ], [2.0, 3.4, 3.0], size=8)

    D.h(doc, 2, "13.7　重大度の設計")
    D.add_table(doc,
        ["Zabbix の深刻度", "運用上の意味（例）", "通知先（例）", "対応時間（例）"],
        [
            ["致命的な障害 (Disaster)", "業務停止", "電話＋メール＋チャット（全員）", "即時"],
            ["重度の障害 (High)", "主要機能の停止、冗長性の喪失", "メール＋チャット（担当）", "1 時間以内"],
            ["軽度の障害 (Average)", "性能劣化、部分的な異常", "メール＋チャット（担当）", "当日中"],
            ["警告 (Warning)", "閾値接近、再試行で回復", "チャットのみ", "翌営業日"],
            ["情報 (Information)", "記録目的", "通知しない", "－"],
            ["未分類 (Not classified)", "分類前", "通知しない", "設計漏れとして是正"],
        ], [2.0, 2.6, 2.4, 1.4], size=8.5)
    D.add_note(doc, "深刻度の定義は組織ごとに決めるべきものであり、上表は考え方の例である。"
                    "重要なのは「深刻度＝通知先と対応時間の決定要素」として一貫させることで、"
                    "深刻度ごとの意味が曖昧なまま運用を始めると通知過多になる。", "note")

    D.h(doc, 2, "13.8　タグ設計")
    D.add_table(doc,
        ["タグ例", "付与先", "用途"],
        [
            ["env=prod / stg / dev", "ホスト", "環境で通知先や監視間隔を分ける"],
            ["system=販売管理", "ホスト", "業務システム単位の集計・権限"],
            ["role=web / ap / db", "ホスト", "役割別ダッシュボード"],
            ["component=cpu / memory / disk / network", "アイテム／トリガー", "公式テンプレートが使う標準的なタグ"],
            ["scope=availability / performance / capacity / security", "トリガー", "公式テンプレートが使う標準的なタグ"],
            ["service=nginx / postgresql", "アイテム／トリガー", "ミドルウェア単位の絞り込み"],
        ], [3.0, 2.0, 3.2], size=8.5)

    D.h(doc, 2, "13.9　トリガー依存関係")
    D.body(doc, "上位機器の障害時に配下ホストの障害通知を止めるには、トリガーの依存関係を設定する。"
                "たとえば「L2 スイッチの死活トリガー」に「配下サーバーの死活トリガー」を依存させると、"
                "スイッチがダウンしている間、配下サーバーの通知は抑止される。")
    D.add_note(doc, "依存関係はホスト単位ではなくトリガー単位で設定する。"
                    "対象が多い場合はテンプレート側で依存関係を定義し、"
                    "ホストマクロで上位ホストを指定する構成にすると保守しやすい。", "tip")

    D.h(doc, 2, "13.10　メンテナンス期間")
    D.add_table(doc,
        ["設定項目", "内容"],
        [
            ["期間タイプ", "1 回限り／毎日／毎週／毎月"],
            ["メンテナンスタイプ", "データ収集あり（収集は継続、通知のみ抑止）／\nデータ収集なし（収集自体を停止）"],
            ["対象", "ホストグループ、ホスト、タグ条件で絞り込み"],
            ["アクション側の設定", "アクションの条件に「メンテナンス期間中は通知しない」を入れることで\n通知を抑止する"],
        ], [2.2, 6.0], size=8.5)
    D.add_note(doc, "「データ収集なし」を選ぶと、その期間のグラフが欠損する。"
                    "計画停止であっても後から稼働状況を確認したい場合は「データ収集あり」を選ぶ。", "tip")

    # ============================================================ 第14章
    D.h(doc, 1, "第14章　監視項目の設計", page_break=True)
    D.body(doc, "本章は、公式テンプレートに含まれる項目を基準に、実務で設定することの多い"
                "監視項目と閾値の例を示す。閾値は環境依存であり、そのまま適用できる値ではない。"
                "初期値として設定し、運用しながら調整することを前提とする。")

    D.h(doc, 2, "14.1　Linux サーバーの標準監視項目")
    D.add_table(doc,
        ["分類", "監視項目", "アイテムキーの例", "閾値の例", "深刻度"],
        [
            ["死活", "ICMP 応答", "icmpping", "0（応答なし）", "致命的"],
            ["死活", "エージェント応答", "agent.ping", "nodata 5m", "重度"],
            ["CPU", "CPU 使用率", "system.cpu.util", "90% 以上が 5 分継続", "軽度"],
            ["CPU", "ロードアベレージ（1分）", "system.cpu.load[all,avg1]", "CPU コア数 × 2", "警告"],
            ["CPU", "I/O 待ち率", "system.cpu.util[,iowait]", "30% 以上が 10 分継続", "警告"],
            ["メモリ", "利用可能メモリ率", "vm.memory.size[pavailable]", "20% 未満＝警告、10% 未満＝重度", "警告／重度"],
            ["メモリ", "利用可能メモリ量", "vm.memory.size[available]", "－（グラフ用）", "－"],
            ["メモリ", "スワップ空き率", "system.swap.size[,pfree]", "50% 未満", "警告"],
            ["ディスク", "空き容量（率）", "vfs.fs.size[/,pfree]", "20% 未満＝警告、10% 未満＝重度", "警告／重度"],
            ["ディスク", "枯渇予測", "timeleft 関数", "7 日以内に枯渇", "軽度"],
            ["ディスク", "inode 空き率", "vfs.fs.inode[/,pfree]", "20% 未満", "警告"],
            ["ディスク", "ディスク使用時間率", "vfs.dev.util[sda]", "90% 以上が 15 分継続", "警告"],
            ["ネットワーク", "受信／送信トラフィック", "net.if.in[eth0] / net.if.out[eth0]", "帯域の 80%", "警告"],
            ["ネットワーク", "エラー・破棄パケット", "net.if.in[eth0,errors]", "増加", "警告"],
            ["プロセス", "プロセス数", "proc.num[nginx]", "0（停止）", "重度"],
            ["プロセス", "ゾンビプロセス数", "proc.num[,,zomb]", "10 以上", "警告"],
            ["サービス", "ポート応答", "net.tcp.service[tcp,,443]", "0", "重度"],
            ["OS", "稼働時間", "system.uptime", "10 分未満（再起動検知）", "情報"],
            ["OS", "起動中カーネルと\n導入済みカーネルの不一致", "system.sw.packages 等", "不一致", "情報"],
            ["セキュリティ", "適用可能な更新数", "system.sw.packages.get 等", "セキュリティ更新あり", "情報"],
        ], [1.2, 2.2, 2.6, 2.2, 1.0], size=7.5, mono_cols=(2,))
    D.add_note(doc, "公式テンプレート「Linux by Zabbix agent」では、CPU 使用率とメモリ使用率が"
                    "エージェントの単一キーではなく従属アイテム（マスターアイテムの値から算出する項目）"
                    "として実装されている。たとえば「Memory utilization」のキーは vm.memory.util だが、"
                    "これはエージェントのキーではなく、vm.memory.size[total] と "
                    "vm.memory.size[available] から算出した従属アイテムの名前である。"
                    "自分でアイテムを作る際に vm.memory.utilization のようなキーを指定しても"
                    "「サポートされていません」になるため、エージェントが実際に対応しているキーは"
                    "zabbix_agent2 -p または公式ドキュメントで確認すること［22］。", "warn")

    D.h(doc, 2, "14.2　Windows サーバーの標準監視項目")
    D.add_table(doc,
        ["分類", "監視項目", "アイテムキーの例", "閾値の例"],
        [
            ["CPU", "CPU 使用率", "system.cpu.util", "90% 以上が 5 分継続"],
            ["メモリ", "メモリ使用量／総量", "vm.memory.size[used]\nvm.memory.size[total]",
             "使用率 90% 以上\n（2 つの値から計算アイテムで算出）"],
            ["ディスク", "空き容量", "vfs.fs.size[C:,pfree]", "20% / 10% 未満"],
            ["サービス", "サービス状態", "service.info[<サービス名>,state]", "0 以外（停止）"],
            ["サービス", "自動起動サービスの停止検知", "services[automatic,stopped]", "停止しているものがある"],
            ["イベントログ", "システムログのエラー", "eventlog[System,,\"Error\",,,,skip]", "該当イベント発生"],
            ["イベントログ", "アプリケーションログのエラー", "eventlog[Application,,\"Error\"]", "該当イベント発生"],
            ["OS", "稼働時間", "system.uptime", "再起動検知"],
            ["プロセス", "プロセス数", "proc.num[<プロセス名>]", "0"],
        ], [1.4, 2.4, 3.0, 2.2], size=8, mono_cols=(2,))
    D.add_note(doc, "イベントログ監視はアクティブチェック専用である。"
                    "Windows エージェントに ServerActive の設定が無いと動作しない。", "warn")

    D.h(doc, 2, "14.3　ネットワーク機器（SNMP）")
    D.add_table(doc,
        ["監視項目", "取得方法", "備考"],
        [
            ["機器の死活", "ICMP ping", "3 回中 0 回応答で致命的"],
            ["SNMP 応答", "SNMP agent availability", "機器は生きているが SNMP が停止している状態の検知"],
            ["インタフェース状態", "LLD（ifOperStatus / ifAdminStatus）", "管理上 Up のポートが Down になったら通知"],
            ["インタフェース帯域使用率", "LLD（ifHCInOctets / ifHCOutOctets）", "64bit カウンタを使う。\n32bit では高速回線でラップする"],
            ["インタフェースエラー", "ifInErrors / ifOutErrors / ifInDiscards", "増加傾向を監視"],
            ["CPU / メモリ", "機器ベンダー固有 MIB", "公式テンプレート（Cisco、Juniper、\nFortinet 等）に含まれる"],
            ["筐体（電源・ファン・温度）", "ベンダー固有 MIB", "同上"],
            ["機器の再起動", "sysUpTime の減少", "change() で検知"],
        ], [2.2, 2.8, 3.2], size=8)
    D.add_note(doc, "SNMP 監視ではポート数の多い機器で大量のアイテムが生成される。"
                    "不要なインタフェース（未使用ポート、仮想インタフェース）は"
                    "LLD のフィルタで除外しないと、NVPS と DB 容量を無駄に消費する。", "warn")

    D.h(doc, 2, "14.4　データベースの監視")
    D.add_table(doc,
        ["対象", "監視項目", "取得方法"],
        [
            ["PostgreSQL", "接続数、キャッシュヒット率、レプリケーション遅延、\nデッドロック数、最長トランザクション時間、\nバキューム状況、DB サイズ",
             "公式テンプレート\n「PostgreSQL by Zabbix agent 2」"],
            ["MySQL", "接続数、スレッド数、InnoDB バッファプールヒット率、\nスロークエリ数、レプリケーション遅延",
             "公式テンプレート\n「MySQL by Zabbix agent 2」"],
            ["SQL Server", "接続数、バッファキャッシュヒット率、\nロック待ち、ジョブ失敗", "公式テンプレート\n「MSSQL by ODBC」"],
            ["共通", "任意 SQL の実行結果", "アイテムタイプ「データベースモニタ」\n（ODBC 経由）"],
        ], [1.4, 4.0, 2.8], size=8)

    D.h(doc, 2, "14.5　Web／アプリケーションの監視")
    D.add_table(doc,
        ["方式", "内容", "適する対象"],
        [
            ["シンプルチェック", "ポート応答の確認（net.tcp.service）", "疎通のみ確認したい場合"],
            ["HTTP エージェント", "URL を取得し、ステータスコード・応答時間・\n本文を評価。JSON API の値も取得できる", "REST API、ヘルスチェックURL"],
            ["Web シナリオ", "複数ステップの画面遷移を順に実行し、\n各ステップの応答時間と応答コードを取得", "ログイン→一覧→詳細のような\n業務画面の流れ"],
            ["ブラウザアイテム", "JavaScript で WebDriver を操作し、\n実ブラウザで画面を操作する（Zabbix 7.0 の新機能）［4］",
             "JavaScript で描画される\n画面の合成監視"],
            ["SSL 証明書", "エージェント 2 の web.certificate.get で証明書情報を\n取得し、有効期限までの日数を評価", "HTTPS サイト全般"],
        ], [1.6, 3.8, 2.8], size=8)
    D.add_code(doc, """# 公式テンプレート「Website certificate by Zabbix agent 2」の構成
# （Zabbix エージェント 2 が必要。従来のエージェントには web.certificate.get が無い）

# マスターアイテム（証明書情報を JSON で取得）
web.certificate.get[{$CERT.WEBSITE.HOSTNAME},{$CERT.WEBSITE.PORT},{$CERT.WEBSITE.IP}]

# 従属アイテム「Expires on」の前処理（JSONPath）
$.x509.not_after.timestamp

# トリガー式（残り日数が {$CERT.EXPIRY.WARN} 日を切ったら警告）
(last(/Website certificate by Zabbix agent 2/cert.not_after) - now()) / 86400
    < {$CERT.EXPIRY.WARN}

# 証明書が無効（期限切れ・別ドメイン向け）の判定
find(/Website certificate by Zabbix agent 2/cert.validation,,"like","invalid")=1""",
        caption="SSL 証明書期限監視（公式テンプレートの構成）［21］")

    D.h(doc, 2, "14.6　ログ監視")
    D.add_table(doc,
        ["キー", "用途", "注意点"],
        [
            ["log[file,regexp,...]", "固定ファイル名のログ", "アクティブチェック専用"],
            ["logrt[file_regexp,regexp,...]", "ローテートするログ", "ファイル名を正規表現で指定"],
            ["log.count[...] / logrt.count[...]", "一致行数のみを取得", "本文を保存しないので容量を節約できる"],
            ["eventlog[...]", "Windows イベントログ", "アクティブチェック専用"],
        ], [2.6, 2.4, 3.2], size=8.5, mono_cols=(0,))
    D.add_code(doc, """# アイテム（データ型はログ）
logrt["/var/log/myapp/app-.*\\.log","(ERROR|FATAL)",,,skip]

# トリガー（直近 5 分に FATAL があれば障害）
find(/app01/logrt["/var/log/myapp/app-.*\\.log","(ERROR|FATAL)",,,skip],,"regexp","FATAL")=1

# 手動クローズを許可しておく（自動では復旧しないため）""", caption="ログ監視の例")
    D.add_note(doc, "ログ監視は DB 容量を最も消費しやすい。抽出条件を正規表現で絞り、"
                    "「ヒストリの保存期間」を短く設定し、可能なら log.count 系で件数のみを"
                    "取得する設計にする。また MaxLinesPerSecond を超えるとログが読み飛ばされるため、"
                    "大量出力するログには注意が必要である。", "warn")

    D.h(doc, 2, "14.7　監視設計書のまとめ方")
    D.add_table(doc,
        ["記載項目", "内容"],
        [
            ["監視対象一覧", "ホスト名、IP、OS、役割、ホストグループ、適用テンプレート"],
            ["監視項目一覧", "テンプレートごとの項目、収集間隔、保持期間"],
            ["閾値一覧", "トリガー名、条件式、深刻度、閾値マクロ、ホスト別の上書き値"],
            ["通知設計", "深刻度別の通知先、エスカレーション段階、通知抑止条件"],
            ["監視除外一覧", "監視しない対象と、その理由（重要。後から「なぜ監視していないのか」\nを問われた際の根拠になる）"],
        ], [2.0, 6.2], size=8.5)
