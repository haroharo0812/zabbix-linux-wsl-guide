# -*- coding: utf-8 -*-
"""学習用WSL編 第9章〜第14章＋付録"""
import docxlib as D


def build(doc):
    # ============================================================ 第9章
    D.h(doc, 1, "第9章　WSL 上への Zabbix の構築", page_break=True)
    D.body(doc, "本章以降の手順は、Zabbix 公式ドキュメントおよび公式ダウンロードページの記載を"
                "WSL 向けに読み替えたものである。本章の手順は 2026年9月22日に"
                "この端末の AlmaLinux-9 上で実際に通して確認した【実測】であり、"
                "結果は第9.11 節にまとめた。")

    D.h(doc, 2, "9.1　構成")
    D.add_table(doc,
        ["項目", "値", "本編（業務用）との違い"],
        [
            ["実行基盤", "WSL 2 上の AlmaLinux 9.5", "物理／仮想サーバー"],
            ["Zabbix", "7.0 LTS（サーバー、フロントエンド、エージェント 2）", "同じ"],
            ["データベース", "PostgreSQL 16（同居）", "同じ（本番では分離も検討）"],
            ["Web サーバー", "nginx（ポート 8080）＋ php-fpm", "同じ（本番は 443 で HTTPS）"],
            ["SELinux", "使わない（WSL では動作しない）", "Enforcing で運用"],
            ["firewalld", "使わない", "必要ポートのみ開放"],
            ["アクセス方法", "Windows のブラウザから http://localhost:8080/", "運用端末から HTTPS"],
            ["監視対象", "自ホスト（WSL）＋ Windows 端末", "サーバー群・ネットワーク機器"],
        ], [1.7, 3.5, 3.0], size=8.5)

    D.h(doc, 2, "9.2　作業の流れ")
    D.add_table(doc,
        ["No", "作業", "節"],
        [
            ["1", "スナップショットを取る（失敗しても戻れるようにする）", "9.3"],
            ["2", "PostgreSQL を導入して初期化する", "9.4"],
            ["3", "Zabbix 公式リポジトリを導入する", "9.5"],
            ["4", "Zabbix のパッケージを導入する", "9.5"],
            ["5", "データベースとユーザーを作り、スキーマを投入する", "9.6"],
            ["6", "zabbix_server.conf に DB 接続情報を書く", "9.7"],
            ["7", "nginx と php-fpm を設定する", "9.8"],
            ["8", "サービスを起動する", "9.9"],
            ["9", "Windows のブラウザから接続する", "9.10"],
            ["10", "セットアップウィザードを完了する", "第10章"],
        ], [0.6, 6.0, 0.8], size=8.5, align_center_cols=(0, 2))

    D.h(doc, 2, "9.3　事前のスナップショット")
    D.add_code(doc, """rem 作業前に必ず取得する（数分で終わる）
PS> mkdir D:\\wsl-backup -Force
PS> wsl --shutdown
PS> wsl --export AlmaLinux-9 D:\\wsl-backup\\alma9-before-zabbix.tar

rem 失敗したときの戻し方（第12章）
rem PS> wsl --unregister AlmaLinux-9
rem PS> wsl --import AlmaLinux-9 <配置先> D:\\wsl-backup\\alma9-before-zabbix.tar""",
        caption="スナップショット")
    D.add_note(doc, "wsl --export は対象を停止してから実行する。"
                    "tar ファイルのサイズは、ディストリビューションの実使用量に比例する"
                    "（この端末の AlmaLinux-9 は使用 976MB【実測】）。", "tip")

    D.h(doc, 2, "9.4　PostgreSQL の導入")
    D.add_code(doc, """# dnf module list postgresql
# dnf module enable -y postgresql:16
# dnf install -y postgresql-server postgresql-contrib

# 初期化
# postgresql-setup --initdb

# 起動と自動起動
# systemctl enable --now postgresql
# systemctl status postgresql --no-pager

# 確認
# su - postgres -c "psql -c 'SELECT version();'" """,
        caption="PostgreSQL の導入")
    D.add_note(doc, "systemctl enable を付けておくと、次回 WSL のディストリビューションを"
                    "起動したときに自動で立ち上がる（systemd が有効な場合）。", "tip")

    D.h(doc, 2, "9.5　Zabbix リポジトリとパッケージの導入")
    D.add_code(doc, """# リポジトリ（AlmaLinux 9 用）
# rpm -Uvh https://repo.zabbix.com/zabbix/7.0/alma/9/x86_64/\\
zabbix-release-latest-7.0.el9.noarch.rpm
# dnf clean all

# パッケージ（SELinux ポリシーは WSL では不要なので入れない）
# dnf install -y zabbix-server-pgsql zabbix-web-pgsql zabbix-nginx-conf \\
                 zabbix-sql-scripts zabbix-agent2 zabbix-get zabbix-sender

# 導入されたバージョンの確認
# rpm -qa 'zabbix*' | sort""", caption="Zabbix の導入［4］")
    D.add_note(doc, "EPEL を導入している場合は、/etc/yum.repos.d/epel.repo の [epel] セクションに "
                    "excludepkgs=zabbix* を追記して、EPEL 側の古い Zabbix パッケージを"
                    "除外しておく［4］。", "warn")

    D.h(doc, 2, "9.6　データベースの作成とスキーマ投入")
    D.add_code(doc, """# ロールとデータベースを作る（パスワードを対話入力）
# sudo -u postgres createuser --pwprompt zabbix
# sudo -u postgres createdb -O zabbix zabbix

# 初期スキーマの投入
# zcat /usr/share/zabbix-sql-scripts/postgresql/server.sql.gz | \\
    sudo -u zabbix psql zabbix

# 確認（テーブルが作られていること）
# sudo -u postgres psql zabbix -c "\\dt" | head
# sudo -u postgres psql zabbix -c "SELECT count(*) FROM items;" """,
        caption="DB 作成とスキーマ投入［4］")

    D.h(doc, 3, "(1) pg_hba.conf の変更（必須）")
    D.body(doc, "RHEL 系の PostgreSQL は、初期化直後の pg_hba.conf が "
                "「ローカルソケット＝peer、127.0.0.1＝ident」になっている。"
                "この状態で次節の zabbix_server.conf に DBHost=localhost（＝TCP 接続）を"
                "設定すると、Zabbix サーバーは ident 認証で弾かれて起動に失敗する。"
                "パスワード認証（scram-sha-256）を通すため、先に pg_hba.conf を変更しておく。")
    D.add_code(doc, """# cp -a /var/lib/pgsql/data/pg_hba.conf /var/lib/pgsql/data/pg_hba.conf.orig
# vi /var/lib/pgsql/data/pg_hba.conf
----------------------------------------
# TYPE  DATABASE        USER            ADDRESS                 METHOD
local   all             postgres                                peer
local   zabbix          zabbix                                  scram-sha-256
host    zabbix          zabbix          127.0.0.1/32            scram-sha-256
host    zabbix          zabbix          ::1/128                 scram-sha-256
local   all             all                                     peer
host    all             all             127.0.0.1/32            ident
host    all             all             ::1/128                 ident
----------------------------------------

# systemctl reload postgresql

# 接続確認（-w を付けるとパスワード入力待ちで固まらず即エラーになる）
# PGPASSWORD='<パスワード>' psql -w -h 127.0.0.1 -U zabbix -d zabbix -tAc 'select 1;'""",
        caption="pg_hba.conf（zabbix 用の行を一般行より前に置く）")
    D.add_note(doc, "pg_hba.conf は上から順に評価され、最初に一致した行が使われる。"
                    "zabbix 用の行は必ず local all all / host all all より前に書くこと。\n"
                    "DBHost を空欄にしてローカルソケット＋peer 認証で接続する方法もあるが、"
                    "本番環境の構成（本編 第8.5 節）に揃えるため本書ではパスワード認証を使う。", "note")

    D.h(doc, 3, "(2) パスワードを扱うときの注意")
    D.add_note(doc, "PGPASSWORD が未設定・誤りのまま psql を実行すると、psql はパスワード入力の"
                    "プロンプトを出して待ち続ける。スクリプトや非対話のシェルから実行した場合は"
                    "これが「スキーマ投入が終わらない」という形で現れる。-w（--no-password）を"
                    "付けておくと、待たずに即座にエラーになるので原因が分かりやすい。\n"
                    "また psql の -c オプションは :'変数' 形式の変数展開を行わない。"
                    "ALTER ROLE ... PASSWORD :'pw' は構文エラーになるため、"
                    "変数を使うならヒアドキュメント（標準入力）経由にするか、"
                    "スクリプト内でシェル変数を直接埋め込む。", "warn")

    D.h(doc, 2, "9.7　zabbix_server.conf の設定")
    D.add_code(doc, """# vi /etc/zabbix/zabbix_server.conf
----------------------------------------
DBHost=localhost
DBName=zabbix
DBUser=zabbix
DBPassword=<createuser で設定したパスワード>

# 学習環境なので小さめに（既定のままでも動く）
CacheSize=32M
StartPollers=5
LogFile=/var/log/zabbix/zabbix_server.log
DebugLevel=3

# 自分自身の統計を取得できるようにする（第11章 シナリオ13 で使う）
StatsAllowedIP=127.0.0.1
----------------------------------------

# 権限
# chown root:zabbix /etc/zabbix/zabbix_server.conf
# chmod 640 /etc/zabbix/zabbix_server.conf""", caption="サーバー設定")

    D.h(doc, 2, "9.8　nginx と php-fpm の設定")
    D.add_code(doc, """# vi /etc/nginx/conf.d/zabbix.conf
----------------------------------------
server {
        listen          8080;          # 行頭の # を外す
        server_name     localhost;     # 行頭の # を外して localhost にする
        ...（以降は既定のまま）
}
----------------------------------------

# PHP のタイムゾーン
#  ※ date.timezone の行は既定の zabbix.conf には「存在しない」。
#     既存行の編集ではなく、末尾への追記になる。
# vi /etc/php-fpm.d/zabbix.conf
----------------------------------------
[zabbix]
user = apache
group = apache
listen = /run/php-fpm/zabbix.sock
...
php_value[max_input_vars] = 10000
php_value[date.timezone] = Asia/Tokyo     ← この行を追記する
----------------------------------------

# 構文確認
# nginx -t""", caption="Web の設定［4］")
    D.add_note(doc, "listen にアドレスを書かず 8080; のままにしておくこと。"
                    "127.0.0.1:8080 のように特定アドレスへ限定すると、"
                    "WSL の localhost 転送の挙動によっては Windows 側から接続できなくなる場合がある。", "tip")

    D.h(doc, 2, "9.9　サービスの起動")
    D.add_code(doc, """# systemctl enable --now zabbix-server zabbix-agent2 nginx php-fpm

# 状態確認
# systemctl status zabbix-server --no-pager
# systemctl status nginx php-fpm --no-pager

# 待ち受けの確認
# ss -ltnp | grep -E '8080|10050|10051|5432'

# ログ確認（起動完了を示す行が出るか）
# tail -30 /var/log/zabbix/zabbix_server.log""", caption="起動")
    D.add_table(doc,
        ["ログの内容", "意味", "対処"],
        [
            ["Starting Zabbix Server.", "起動開始", "正常"],
            ["server #0 started [main process]", "メインプロセス起動", "正常"],
            ["Cannot connect to database", "DB へ接続できない", "DBPassword、PostgreSQL の起動状態、\npg_hba.conf を確認"],
            ["database is not upgraded", "スキーマが未投入または古い", "9.6 のスキーマ投入をやり直す"],
            ["cannot bind to [...]:10051", "ポートが使用中", "ss -ltnp で使用元を確認"],
            ["Failed to start ... systemd", "systemd が有効でない", "/etc/wsl.conf を確認し\nwsl --shutdown で再起動"],
        ], [2.8, 2.2, 3.2], size=8)

    D.h(doc, 2, "9.10　Windows からのアクセス")
    D.add_code(doc, """rem WSL 内から確認
$ curl -I http://localhost:8080/

rem Windows 側から確認
PS> Test-NetConnection -ComputerName localhost -Port 8080
PS> curl.exe -I http://localhost:8080/
PS> start http://localhost:8080/""", caption="疎通確認")
    D.add_table(doc,
        ["症状", "確認", "対処"],
        [
            ["Windows から接続できない", "WSL 内で curl は成功するか", "成功するなら localhostForwarding の問題。\nwsl --shutdown で再起動する"],
            ["WSL 内でも接続できない", "ss -ltnp で 8080 が待ち受けているか", "nginx の listen 設定、nginx の起動状態"],
            ["502 Bad Gateway", "php-fpm の状態", "systemctl status php-fpm、\n/var/log/php-fpm/error.log"],
            ["403 Forbidden", "root ディレクトリの権限", "/usr/share/zabbix の所有者・権限"],
        ], [1.8, 2.6, 3.8], size=8)

    D.h(doc, 2, "9.11　構築の実測記録")
    D.body(doc, "本章の手順を、第3章で確認した端末の AlmaLinux-9 上で実際に通した結果を示す"
                "（2026年9月22日実施）【実測】。所要時間は端末性能と回線速度に依存する。")
    D.add_table(doc,
        ["工程", "結果", "所要時間"],
        [
            ["OS 更新（dnf -y update）", "AlmaLinux 9.5 → 9.8（Olive Jaguar）へ更新された", "約 3 分"],
            ["PostgreSQL の導入と初期化", "postgresql:16 モジュール → PostgreSQL 16.15", "約 2 分"],
            ["Zabbix パッケージの導入", "Zabbix 7.0.30、PHP 8.0.30（依存で導入される）", "約 1 分"],
            ["DB とロールの作成", "zabbix ロール／zabbix データベース", "数秒"],
            ["スキーマ投入", "203 テーブル、dbversion.mandatory = 7000000、DB サイズ 69 MB", "21 秒"],
            ["設定とサービス起動", "postgresql / zabbix-server / zabbix-agent2 / nginx /\nphp-fpm の 5 つがすべて active", "10 秒"],
            ["Web フロントエンド", "WSL 内・Windows 側とも http://localhost:8080/ が HTTP 200。\nログイン画面が表示された", "－"],
            ["自ホストの監視", "起動 1 秒後に「enabling Zabbix agent checks on host\n\"Zabbix server\": interface became available」。\nヒストリへの書き込みを確認", "－"],
        ], [2.2, 4.6, 1.4], size=8, align_center_cols=(2,))
    D.add_table(doc,
        ["導入されたもの", "バージョン"],
        [
            ["AlmaLinux", "9.8（更新前は 9.5）"],
            ["Linux カーネル", "5.15.167.4-microsoft-standard-WSL2"],
            ["PostgreSQL", "16.15"],
            ["Zabbix（サーバー／エージェント 2／フロントエンド）", "7.0.30"],
            ["PHP", "8.0.30"],
            ["nginx", "AlmaLinux 9 AppStream 版"],
        ], [4.4, 3.8], size=8.5)

    D.h(doc, 3, "実際に出た警告とその扱い")
    D.add_table(doc,
        ["メッセージ", "出る場面", "扱い"],
        [
            ["your 131072x1 screen size is bogus.\nexpect trouble", "wsl コマンドで非対話実行したとき",
             "端末サイズが取得できないことによる警告。\n動作に影響しない"],
            ["warning: Unable to get systemd shutdown\ninhibition lock: Could not activate remote peer.",
             "dnf のスクリプトレット実行時", "WSL では D-Bus の一部が使えないことによる。\nパッケージ導入自体は成功している"],
            ["item \"Zabbix server:zabbix[process,ipmi\npoller,avg,busy]\" became not supported",
             "サーバー起動直後", "IPMI／Java ポーラーを起動していないため。\n既定構成では正常。使わないなら無効化してよい"],
            ["system.cpu.util が 1 回目だけ\nZBX_NOTSUPPORTED になる", "エージェント起動直後の初回取得",
             "CPU 使用率は前回値との差分で求めるため、\n収集開始直後は値が無い。2 回目以降は取得できる"],
        ], [2.6, 2.4, 3.2], size=7.5)

    # ============================================================ 第10章
    D.h(doc, 1, "第10章　セットアップと初期設定", page_break=True)

    D.h(doc, 2, "10.1　セットアップウィザード")
    D.add_table(doc,
        ["手順", "画面", "入力内容"],
        [
            ["1", "Welcome", "言語で「日本語 (ja_JP)」を選ぶ"],
            ["2", "前提条件の確認", "全て OK であることを確認。NG があれば php-fpm の設定を直して再読込"],
            ["3", "データベース接続設定", "種別：PostgreSQL／ホスト：localhost／ポート：5432\nDB 名：zabbix／ユーザー：zabbix／パスワード：9.6 で設定したもの"],
            ["4", "設定のサマリ", "Zabbix サーバーのホスト：localhost／ポート：10051\n名前：任意（例：ZbxLab）"],
            ["5", "設定ファイルの書き込み", "/etc/zabbix/web/zabbix.conf.php が作られる"],
            ["6", "完了", "ログイン画面へ"],
        ], [0.7, 2.0, 5.5], size=8.5, align_center_cols=(0,))
    D.add_note(doc, "手順 3 で「前提条件の確認」に日本語が出てこない場合は、"
                    "ロケールが導入されていない。第8.4 節で glibc-langpack-ja を入れ、"
                    "php-fpm と nginx を再起動してから再度開く。", "tip")

    D.h(doc, 2, "10.2　初回ログイン")
    D.add_table(doc,
        ["項目", "値"],
        [
            ["URL", "http://localhost:8080/"],
            ["ユーザー名", "Admin"],
            ["パスワード", "zabbix"],
            ["最初にやること", "右上のユーザーアイコン →［プロファイル］でパスワードを変更する"],
        ], [1.8, 6.4], size=9)

    D.h(doc, 2, "10.3　表示の調整")
    D.add_table(doc,
        ["場所", "項目", "設定値"],
        [
            ["ユーザープロファイル", "言語", "日本語 (ja_JP)"],
            ["ユーザープロファイル", "タイムゾーン", "Asia/Tokyo"],
            ["ユーザープロファイル", "自動更新", "30 秒"],
            ["［管理］→［一般設定］→［GUI］", "既定の言語／既定のタイムゾーン", "日本語／Asia/Tokyo"],
            ["［管理］→［一般設定］→［GUI］", "障害表示", "学習中は「最新の値」が分かりやすい"],
        ], [2.8, 2.6, 2.8], size=8.5)

    D.h(doc, 2, "10.4　最初に見ておく画面")
    D.add_table(doc,
        ["メニュー", "画面", "何が分かるか"],
        [
            ["ダッシュボード", "Global view", "現在の障害、システム情報、稼働状況"],
            ["監視データ", "障害", "発生中の障害一覧。運用の中心になる画面"],
            ["監視データ", "最新データ", "収集できている値。値が来ているかの確認はここ"],
            ["監視データ", "ホスト", "ホスト単位の状況"],
            ["データ収集", "ホスト", "監視対象の設定。アイテム・トリガーへの入口"],
            ["データ収集", "テンプレート", "同梱されているテンプレート一覧"],
            ["アラート", "アクション／メディアタイプ", "通知の設定"],
            ["レポート", "システム情報", "サーバーの稼働状態、必要性能（NVPS）"],
            ["管理", "キュー", "収集の遅延状況"],
        ], [1.6, 2.4, 4.2], size=8.5)

    D.h(doc, 2, "10.5　自ホストの監視を有効にする")
    D.body(doc, "初期状態で「Zabbix server」というホストが登録済みであり、"
                "テンプレート「Zabbix server health」と「Linux by Zabbix agent」も"
                "既にリンクされている（実測で確認）。追加のリンク作業は不要で、"
                "エージェントが動いていれば数分で値が入り始める。")
    D.numbered(doc, [
        "［データ収集］→［ホスト］を開く",
        "「Zabbix server」のステータスが「無効」なら、クリックして「有効」にする",
        "インタフェースが 127.0.0.1:10050 になっていることを確認する",
        "［テンプレート］欄に「Zabbix server health」と「Linux by Zabbix agent」が"
        "付いていることを確認する（既定でリンク済み）",
        "［監視データ］→［最新データ］でホストを「Zabbix server」に絞り、数分待って値が入ることを確認する",
    ])
    D.add_note(doc, "本書の構築手順どおりに進めた場合、サーバー起動の約 1 秒後に"
                    "サーバーログへ「enabling Zabbix agent checks on host \"Zabbix server\": "
                    "interface became available」が出力され、そのまま収集が始まった（実測）。", "tip")
    D.add_code(doc, """# 値が来ない場合は手動で取得してみる
# zabbix_get -s 127.0.0.1 -k agent.ping
1
# zabbix_get -s 127.0.0.1 -k agent.version
# zabbix_get -s 127.0.0.1 -k system.cpu.util

# エージェント側の設定を確認
# grep -E '^(Server|ServerActive|Hostname)' /etc/zabbix/zabbix_agent2.conf""",
        caption="値が来ないときの確認")

    # ============================================================ 第11章
    D.h(doc, 1, "第11章　学習シナリオ集", page_break=True)
    D.body(doc, "ここからが本書の中心である。順番に実施することで、"
                "監視の設定から通知までを一通り体験できる。"
                "各シナリオには「目的」「手順」「確認ポイント」「つまずきやすい点」を記載した。")

    # ---- シナリオ1
    D.h(doc, 2, "シナリオ1　収集されている値を読む")
    D.add_table(doc,
        ["項目", "内容"],
        [
            ["目的", "アイテム・キー・収集間隔・ヒストリの関係を理解する"],
            ["所要時間", "15 分"],
        ], [1.4, 6.8], size=9)
    D.numbered(doc, [
        "［監視データ］→［最新データ］でホスト「Zabbix server」を選ぶ",
        "「CPU utilization」の値をクリックし、［グラフ］を表示する",
        "表示期間を「直近 1 時間」「直近 1 日」と切り替え、データ点の間隔を観察する",
        "［データ収集］→［ホスト］→ Zabbix server →［アイテム］を開き、"
        "「Number of logged in users」（キー：system.users.num）の"
        "「更新間隔」「ヒストリの保存期間」「トレンドの保存期間」を確認する",
        "同じ一覧で「CPU utilization」を開き、こちらは更新間隔が空欄で"
        "「タイプ：従属アイテム」になっていることを確認する",
        "「キー」の欄を見て、キーの文字列がどう値と対応しているかを確認する",
    ])
    D.add_table(doc,
        ["確認ポイント", "期待される理解"],
        [
            ["エージェントタイプのアイテムは更新間隔とグラフの\n点の間隔が一致する", "収集間隔がグラフの粒度を決める"],
            ["「CPU utilization」は更新間隔を持たない", "従属アイテムはマスターアイテムが更新された\nタイミングで値が入るため"],
            ["ヒストリとトレンドで保存期間が違う", "生値は短期、集計値は長期という二段構えになっている"],
            ["キーに引数がある（例：vfs.fs.size[/,pfree]）", "1 つのキーで対象を切り替えられる"],
        ], [3.4, 4.8], size=8.5)
    D.add_note(doc, "公式テンプレート「Linux by Zabbix agent」では、CPU 使用率は"
                    "エージェントが直接返す値ではなく、マスターアイテム "
                    "system.cpu.util[,idle]（更新間隔 1m）から算出する従属アイテムとして"
                    "実装されている。そのため「更新間隔」の欄は 0（空欄）になり、"
                    "API から見ると delay=0、タイプ=18（従属アイテム）である（実測で確認）。\n"
                    "収集間隔とグラフの粒度の関係を確かめるときは、"
                    "system.users.num のような素のエージェントアイテムで見る方が分かりやすい。", "note")

    # ---- シナリオ2
    D.h(doc, 2, "シナリオ2　自分でアイテムを作る")
    D.add_table(doc, ["項目", "内容"],
        [["目的", "アイテムの作成と、エージェントのキーの仕組みを理解する"], ["所要時間", "20 分"]],
        [1.4, 6.8], size=9)
    D.numbered(doc, [
        "［データ収集］→［ホスト］→ Zabbix server →［アイテム］で、"
        "これから作ろうとするキーが既に存在しないことを確認する",
        "［アイテムの作成］を押す",
        "名前：【学習】/etc/passwd のサイズ／タイプ：Zabbix エージェント／"
        "キー：vfs.file.size[/etc/passwd]／データ型：数値（整数）／更新間隔：30s",
        "［追加］を押し、［監視データ］→［最新データ］で値が入ることを確認する",
        "同様に、キー：proc.num[nginx]、net.tcp.listen[8080]、"
        "vfs.dir.count[/etc] なども作ってみる",
    ])
    D.add_note(doc, "ホストには既にテンプレート「Linux by Zabbix agent」が適用されており、"
                    "system.users.num・kernel.maxproc・vfs.file.cksum[/etc/passwd,sha256]・"
                    "system.swap.size[,pfree] などの代表的なキーは"
                    "すでにアイテムとして存在する。同じキーをもう一度作ろうとすると\n"
                    "　An item with key \"system.users.num\" already exists on the host \"Zabbix server\".\n"
                    "というエラーになる（実測で確認）。\n"
                    "「作れないキー」に当たったときは、そのキーが既にテンプレート由来で"
                    "存在していないかをまず疑うこと。上の手順で挙げたキーは"
                    "既定のテンプレートと重複しないものを選んである。", "warn")
    D.add_code(doc, """# 事前にエージェント側で値が取れるか試す
# zabbix_get -s 127.0.0.1 -k 'vfs.file.size[/etc/passwd]'
# zabbix_get -s 127.0.0.1 -k 'proc.num[nginx]'
# zabbix_get -s 127.0.0.1 -k 'vfs.fs.size[/,pfree]'

# 既存アイテムと重複しないか確認する
# （フロントエンドの［アイテム］一覧でキーを検索するのが早い）

# エージェントが対応しているキーの一覧を見る
# zabbix_agent2 -p | less""", caption="キーの確認")
    D.add_note(doc, "アイテムが「サポートされていません」になったら、"
                    "アイテム一覧でその行のエラーアイコンにカーソルを当てる。"
                    "原因（キーの誤り、引数不足、権限不足）が表示される。", "tip")

    # ---- シナリオ3
    D.h(doc, 2, "シナリオ3　UserParameter で独自の値を取る")
    D.add_table(doc, ["項目", "内容"],
        [["目的", "エージェントを拡張して任意のコマンドの結果を監視できるようにする"], ["所要時間", "20 分"]],
        [1.4, 6.8], size=9)
    D.add_code(doc, """# 1. スクリプトを用意する
# cat > /usr/local/bin/count_logins.sh <<'EOF'
#!/bin/bash
who | wc -l
EOF
# chmod 755 /usr/local/bin/count_logins.sh

# 2. UserParameter を定義する
# cat > /etc/zabbix/zabbix_agent2.d/lab.conf <<'EOF'
UserParameter=lab.logins,/usr/local/bin/count_logins.sh
UserParameter=lab.filecount[*],ls -1 "$1" | wc -l
EOF

# 3. エージェントを再起動
# systemctl restart zabbix-agent2

# 4. 取得できるか確認
# zabbix_get -s 127.0.0.1 -k lab.logins
# zabbix_get -s 127.0.0.1 -k 'lab.filecount[/etc]'

# 5. フロントエンドでアイテムを作る
#    タイプ：Zabbix エージェント／キー：lab.logins""", caption="UserParameter")
    D.add_table(doc,
        ["つまずきやすい点", "対処"],
        [
            ["値が返らない", "zabbix ユーザーの権限でスクリプトが実行できるか確認する\n（su -s /bin/bash zabbix -c '/usr/local/bin/count_logins.sh'）"],
            ["タイムアウトする", "エージェントの Timeout（既定 3 秒）を超えていないか。\n重い処理は cron で結果をファイルに落としてから読む"],
            ["引数が渡らない", "キー側に [*] を付けているか。スクリプト側で \"$1\" を引用しているか"],
        ], [2.4, 5.8], size=8.5)

    # ---- シナリオ4
    D.h(doc, 2, "シナリオ4　トリガーを作り、意図的に障害を起こす")
    D.add_table(doc, ["項目", "内容"],
        [["目的", "トリガー式の書き方と、障害イベントの発生・復旧の流れを理解する"], ["所要時間", "30 分"]],
        [1.4, 6.8], size=9)
    D.h(doc, 3, "(1) CPU 負荷で発火させる")
    D.add_code(doc, """# トリガーの作成
#  ［データ収集］→［ホスト］→ Zabbix server →［トリガー］→［トリガーの作成］
#  名前     : 【学習】CPU使用率が高い
#  深刻度   : 警告
#  条件式   : avg(/Zabbix server/system.cpu.util,1m)>50

# 負荷をかける（コア数分の無限ループ）
# for i in $(seq 1 $(nproc)); do yes > /dev/null & done

# 1〜2 分待って［監視データ］→［障害］に出ることを確認

# 負荷を止める
# pkill yes

# 数分待って障害が「解決済み」になることを確認""", caption="CPU 負荷")
    D.h(doc, 3, "(2) ディスクを埋めて発火させる")
    D.add_code(doc, """# 現在の空き容量を確認
# df -h /

# トリガー条件式の例
#  last(/Zabbix server/vfs.fs.size[/,pfree])<95

# ※ WSL の仮想ディスクは 1TB あるため、実際に 20% まで埋めるのは現実的ではない。
#    そこで「閾値の方を現実に合わせる」形で学習する。
#    上の例は「空きが 95% を下回ったら」という、必ず発火する条件。

# 小さめのファイルを作って空き率の変化を観察する
# fallocate -l 5G /var/tmp/dummy.bin
# df -h /
# rm -f /var/tmp/dummy.bin""", caption="ディスク")
    D.h(doc, 3, "(3) サービスを止めて発火させる")
    D.add_code(doc, """# nginx のプロセス数を監視するアイテムを作る
#  キー : proc.num[nginx]

# トリガー
#  名前   : 【学習】nginx が停止している
#  深刻度 : 重度の障害
#  条件式 : last(/Zabbix server/proc.num[nginx])=0

# 止める（フロントエンドも止まるので、先に別の方法で画面を見られるようにしておくか、
#          復旧してから確認する）
# systemctl stop nginx
# sleep 120
# systemctl start nginx""", caption="サービス停止")
    D.add_table(doc,
        ["確認ポイント", "期待される理解"],
        [
            ["障害の発生に 1〜2 分かかる", "収集間隔と条件式の評価期間の合計が検知までの時間になる"],
            ["復旧も自動で行われる", "条件式が偽に戻ると「解決済み」になる（正常イベント生成＝条件式の場合）"],
            ["深刻度によって色が変わる", "深刻度は画面表示と通知条件の両方に効く"],
            ["［監視データ］→［障害］で「確認する」ができる", "確認（Acknowledge）はエスカレーションを止める操作"],
        ], [3.4, 4.8], size=8.5)

    # ---- シナリオ5
    D.h(doc, 2, "シナリオ5　通知を飛ばす")
    D.add_table(doc, ["項目", "内容"],
        [["目的", "メディアタイプ・ユーザーのメディア・アクションの三者関係を理解する"], ["所要時間", "30 分"]],
        [1.4, 6.8], size=9)
    D.body(doc, "学習環境には外部へ出せる SMTP サーバーが無いことが多い。"
                "ここでは外部に依存しない「スクリプト型メディアタイプ」でファイルに書き出す方法を主とし、"
                "SMTP を試したい場合の方法を補足する。")

    D.h(doc, 3, "(1) スクリプト型メディアタイプ（外部依存なし）")
    D.add_code(doc, """# 1. スクリプト置き場を確認する
# grep -E '^AlertScriptsPath' /etc/zabbix/zabbix_server.conf
#   → 既定は /usr/lib/zabbix/alertscripts

# 2. スクリプトを作る（引数: $1=宛先 $2=件名 $3=本文）
# cat > /usr/lib/zabbix/alertscripts/notify_file.sh <<'EOF'
#!/bin/bash
LOG=/var/log/zabbix/notify.log
{
  echo "==== $(date '+%F %T') ===="
  echo "TO      : $1"
  echo "SUBJECT : $2"
  echo "BODY    :"
  echo "$3"
  echo
} >> "$LOG"
EOF
# chmod 755 /usr/lib/zabbix/alertscripts/notify_file.sh
# touch /var/log/zabbix/notify.log
# chown zabbix:zabbix /var/log/zabbix/notify.log

# 3. フロントエンドでメディアタイプを作る
#   ［アラート］→［メディアタイプ］→［メディアタイプの作成］
#    名前         : ファイル出力（学習用）
#    タイプ       : スクリプト
#    スクリプト名 : notify_file.sh
#    パラメータ   : {ALERT.SENDTO} / {ALERT.SUBJECT} / {ALERT.MESSAGE}

# 4. ユーザーにメディアを割り当てる
#   ［ユーザー］→［ユーザー］→ Admin →［メディア］タブ →［追加］
#    タイプ：ファイル出力（学習用）／送信先：lab／深刻度：全て

# 5. アクションを作る
#   ［アラート］→［アクション］→［トリガーアクション］→［アクションの作成］
#    名前：学習用通知／実行内容：ユーザー Admin へ「ファイル出力（学習用）」で送信

# 6. シナリオ4 で障害を起こし、ログを確認する
# tail -f /var/log/zabbix/notify.log""", caption="ファイル出力型の通知")

    D.h(doc, 3, "(2) SMTP を試す場合")
    D.add_code(doc, """# 方法A：ローカルにダミーSMTPサーバーを立てる
# dnf install -y python3-pip
# pip3 install aiosmtpd
# python3 -m aiosmtpd -n -l 127.0.0.1:1025 &
#   → 受信したメールが標準出力に表示される

#   メディアタイプ［Email］の設定
#    SMTP サーバー     : 127.0.0.1
#    SMTP サーバーポート: 1025
#    接続のセキュリティ : なし／認証：なし

# 方法B：社内 SMTP リレーが使える場合はそれを指定する
#    SMTP サーバー     : <リレーのホスト名>
#    SMTP サーバーポート: 25 または 587""", caption="SMTP の例【一般】")
    D.add_note(doc, "方法A の aiosmtpd は pip での導入が必要であり、"
                    "この端末では未検証である。外部ネットワークへ接続できない環境では"
                    "pip の導入自体ができない場合がある。その場合は (1) の方法を使う。", "warn")

    D.add_note(doc, "アクションは「そのアクションが作られたあとに新しく発生したイベント」にだけ"
                    "適用される。アクションを作る前から開いたままになっている障害には、"
                    "あとからアクションを作っても通知は飛ばない（実測で確認）。\n"
                    "テストするときは、アクションを作ってから障害を起こすこと。"
                    "既に障害が出ている状態で試すと「設定は正しいのに通知が来ない」という"
                    "紛らわしい結果になる。", "warn")

    D.h(doc, 3, "(3) 通知が来ないときの切り分け")
    D.add_table(doc,
        ["順番", "確認箇所", "見るもの"],
        [
            ["1", "障害の発生時刻とアクションの作成時刻", "アクションより前から続いている障害ではないか"],
            ["2", "［アラート］→［メディアタイプ］", "有効になっているか。［テスト］で送信できるか"],
            ["3", "［ユーザー］→ Admin →［メディア］", "宛先・有効な時間帯・通知する深刻度"],
            ["4", "［アラート］→［アクション］", "アクションが有効か。条件が合っているか"],
            ["5", "［レポート］→［アクションログ］", "送信の成否とエラーメッセージ。\nそもそも記録が無いならアクションが発火していない"],
            ["6", "サーバーログ", "/var/log/zabbix/zabbix_server.log の alerter 関連の行"],
        ], [0.6, 3.0, 4.6], size=8.5, align_center_cols=(0,))

    # ---- シナリオ6
    D.h(doc, 2, "シナリオ6　Windows 端末自身を監視する")
    D.add_table(doc, ["項目", "内容"],
        [["目的", "エージェントの導入と、ホスト登録・テンプレート適用の流れを理解する"], ["所要時間", "40 分"]],
        [1.4, 6.8], size=9)
    D.body(doc, "WSL 上の Zabbix から、ホストである Windows 端末を監視する。"
                "WSL → Windows 方向の通信になるため、Windows ファイアウォールの設定が必要になる。")
    D.numbered(doc, [
        ("エージェントの入手：", "zabbix.com の「Zabbix Agents」ページから Windows 版 MSI を入手する。"),
        ("導入：", "MSI を実行し、Zabbix サーバーのアドレスとホスト名を指定する。"),
        ("ファイアウォール：", "WSL のサブネットから 10050/TCP への受信を許可する。"),
        ("WSL から疎通確認：", "zabbix_get で値が取れることを確認する。"),
        ("ホスト登録：", "フロントエンドでホストを作り、テンプレート「Windows by Zabbix agent」を適用する。"),
    ])
    D.add_code(doc, """rem 【Windows 側】サイレントインストールの例
PS> msiexec /i zabbix_agent2-7.0.30-windows-amd64-openssl.msi /qn `
      SERVER=<WSLのIP> SERVERACTIVE=<WSLのIP> HOSTNAME=win-host ENABLEPATH=1

rem 【Windows 側】受信を許可する（管理者 PowerShell）
PS> New-NetFirewallRule -DisplayName "Zabbix Agent from WSL" `
      -Direction Inbound -Protocol TCP -LocalPort 10050 -Action Allow `
      -RemoteAddress 172.16.0.0/12

rem 【WSL 側】Windows ホストの IP を調べる（NAT モードの既定ゲートウェイ）
$ ip route show default | awk '{print $3}'

rem 【WSL 側】疎通確認
# zabbix_get -s <WindowsホストのIP> -k agent.ping
# zabbix_get -s <WindowsホストのIP> -k system.cpu.util""",
        caption="Windows 監視の準備【文献・一般】")
    D.add_table(doc,
        ["つまずきやすい点", "原因と対処"],
        [
            ["zabbix_get が応答しない", "Windows ファイアウォールで 10050 が塞がれている。\n許可規則の RemoteAddress が WSL のサブネットを含むか確認"],
            ["「接続が拒否されました」", "エージェントの Server パラメータに WSL の IP が入っていない。\n"
                          "C:\\Program Files\\Zabbix Agent 2\\zabbix_agent2.conf を確認"],
            ["WSL の IP が変わってしまった", "NAT モードでは起動ごとに変わる。\n"
                              "ミラーモード（networkingMode=mirrored）にすると Windows と同じ IP になる"],
            ["アクティブチェックが動かない", "エージェントの Hostname と Zabbix 上のホスト名が一致していない"],
        ], [2.4, 5.8], size=8.5)
    D.add_note(doc, "ミラーモードにすると、WSL と Windows が同じ IP を共有するため、"
                    "WSL から 127.0.0.1:10050 で Windows のエージェントに到達できる構成になる。"
                    "ただしポートの取り合いが起きることがあり、"
                    "その場合は [experimental] の ignoredPorts で調整する［2］。"
                    "この構成はこの端末では未検証である。", "warn")

    # ---- シナリオ7
    D.h(doc, 2, "シナリオ7　テンプレートを作る")
    D.add_table(doc, ["項目", "内容"],
        [["目的", "テンプレートによる設定の共通化と、マクロによる閾値の外出しを理解する"], ["所要時間", "30 分"]],
        [1.4, 6.8], size=9)
    D.numbered(doc, [
        "［データ収集］→［テンプレート］→［テンプレートの作成］で「Lab common」を作る",
        "アイテム「lab.logins」（シナリオ3 のもの）をテンプレート側に作る",
        "マクロ {$LAB.LOGIN.MAX} をテンプレートのマクロとして定義し、値を 5 にする",
        "トリガー「ログインユーザーが多い」を条件式 "
        "last(/Lab common/lab.logins)>{$LAB.LOGIN.MAX} で作る",
        "ホスト「Zabbix server」にこのテンプレートをリンクする",
        "ホスト側のマクロで {$LAB.LOGIN.MAX} を 2 に上書きし、トリガーの挙動が変わることを確認する",
        "［エクスポート］でテンプレートを YAML として保存し、内容を読む",
    ])
    D.add_table(doc,
        ["確認ポイント", "期待される理解"],
        [
            ["テンプレート側のアイテムがホストに現れる", "テンプレートはホストへ「リンク」される"],
            ["ホスト側でアイテムを直接編集できない", "テンプレート由来の設定はホスト側では変更できない"],
            ["マクロの値がホスト側で上書きされる", "グローバル ＜ テンプレート ＜ ホスト の順で優先される"],
            ["YAML に全設定が入っている", "設定をコードとして管理できる"],
        ], [3.4, 4.8], size=8.5)

    # ---- シナリオ8
    D.h(doc, 2, "シナリオ8　ローレベルディスカバリ（LLD）を観察する")
    D.add_table(doc, ["項目", "内容"],
        [["目的", "自動的にアイテムが増える仕組みを理解する"], ["所要時間", "20 分"]],
        [1.4, 6.8], size=9)
    D.numbered(doc, [
        "［データ収集］→［ホスト］→ Zabbix server →［ディスカバリルール］を開く",
        "「Mounted filesystem discovery」を選び、キー（vfs.fs.dependent.discovery）と"
        "タイプが「従属アイテム」であること、フィルタの内容を確認する",
        "［アイテムのプロトタイプ］を開き、キーに {#FSNAME} が使われていることを確認する",
        "［監視データ］→［最新データ］で、マウントポイントごとにアイテムが生成されていることを確認する",
        "WSL 内で新しいマウントを作り、次のディスカバリ実行後にアイテムが増えることを確認する",
    ])
    D.add_table(doc,
        ["ディスカバリルール", "キー", "タイプ", "更新間隔"],
        [
            ["Network interface discovery", "net.if.discovery", "Zabbix エージェント", "1h"],
            ["Block devices discovery", "vfs.dev.discovery", "Zabbix エージェント", "1h"],
            ["Mounted filesystem discovery", "vfs.fs.dependent.discovery", "従属アイテム", "－（0 固定）"],
            ["High availability cluster node discovery", "zabbix.nodes.discovery", "従属アイテム", "－"],
            ["Zabbix proxy discovery", "zabbix.proxy.discovery", "従属アイテム", "－"],
            ["Zabbix proxy groups discovery", "zabbix.proxy.groups.discovery", "従属アイテム", "－"],
        ], [2.6, 2.6, 1.6, 1.4], size=8,
        caption="表：既定で登録されているディスカバリルール（実測）")
    D.add_note(doc, "「Mounted filesystem discovery」は従属タイプのディスカバリルールで、"
                    "マスターアイテム vfs.fs.get の値から一覧を作る。"
                    "従属ルールは更新間隔を持てないため、画面でも API でも間隔を変更できない"
                    "（API では Invalid parameter \"/1/delay\": value must be 0. になる）。\n"
                    "検出を早く試したい場合は、ディスカバリルールではなく"
                    "マスターアイテム vfs.fs.get の更新間隔を一時的に短くする。", "warn")
    D.h(doc, 3, "フィルタで何が除外されているかを見る")
    D.body(doc, "ディスカバリルールの［フィルタ］タブには 4 つの条件が入っている。"
                "その値はテンプレートのマクロで外出しされており、"
                "既定値は次のとおりである（実測）。")
    D.add_table(doc,
        ["マクロ", "既定値", "意味"],
        [
            ["{$VFS.FS.FSNAME.MATCHES}", ".+", "マウントポイント名が一致するもの（全て）"],
            ["{$VFS.FS.FSNAME.NOT_MATCHES}", "^(/dev|/sys|/run|/proc|.+/shm$)", "擬似ファイルシステムを除外"],
            ["{$VFS.FS.FSTYPE.MATCHES}",
             "^(btrfs|ext2|ext3|ext4|reiser|xfs|ffs|ufs|\njfs|jfs2|vxfs|hfs|apfs|refs|ntfs|fat32|zfs)$",
             "この種別だけを監視対象にする"],
            ["{$VFS.FS.FSTYPE.NOT_MATCHES}", "^\\s$", "（実質すべて通す）"],
        ], [2.4, 3.4, 2.4], size=8)
    D.add_note(doc, "この既定値には **tmpfs が入っていない**。"
                    "そのため tmpfs をマウントしても、いくら待ってもアイテムは増えない"
                    "（実測で確認）。検出対象を増やしたい場合は、ホスト側のマクロで"
                    "{$VFS.FS.FSTYPE.MATCHES} を上書きする。"
                    "これはシナリオ7 で学んだ「マクロはホスト側で上書きできる」の実例でもある。", "warn")
    D.add_code(doc, """# 1. マウントを 1 つ増やす
# mkdir -p /mnt/labdisk
# mount -t tmpfs -o size=256M tmpfs /mnt/labdisk
# df -hT /mnt/labdisk        ← Type 列が tmpfs であることを確認

# 2. ホスト側のマクロで tmpfs を検出対象に加える
#   ［データ収集］→［ホスト］→ Zabbix server →［マクロ］タブ →［継承とホストマクロ］
#   {$VFS.FS.FSTYPE.MATCHES} を「変更」し、末尾に |tmpfs を足す
#   ^(btrfs|ext2|ext3|ext4|reiser|xfs|ffs|ufs|jfs|jfs2|vxfs|hfs|apfs|refs|ntfs|fat32|zfs|tmpfs)$

# 3. ディスカバリの実行を待つ
#   Mounted filesystem discovery は従属ルールなので更新間隔を持たない。
#   マスターアイテム vfs.fs.get の更新間隔（既定 1m）で再評価される。

# 4. 片付け
# umount /mnt/labdisk && rmdir /mnt/labdisk
#   マクロを元に戻すと、次のディスカバリで該当アイテムは
#   「消失したリソースの保持期間」の経過後に削除される。

# 片付け
# umount /mnt/labdisk""", caption="LLD の確認")

    # ---- シナリオ9
    D.h(doc, 2, "シナリオ9　API を操作する")
    D.add_table(doc, ["項目", "内容"],
        [["目的", "設定作業を自動化する手段を知る"], ["所要時間", "30 分"]],
        [1.4, 6.8], size=9)
    D.add_code(doc, """# 1. API トークンを作る
#   ［ユーザー］→［APIトークン］→［APIトークンの作成］
#    名前：lab-token／ユーザー：Admin／有効期限：任意
#    ※ トークン文字列は作成時にしか表示されない

# 2. バージョンを確認する（認証不要）
$ curl -s -X POST -H 'Content-Type: application/json-rpc' \\
    -d '{"jsonrpc":"2.0","method":"apiinfo.version","params":{},"id":1}' \\
    http://localhost:8080/api_jsonrpc.php

# 3. ホスト一覧を取得する
$ TOKEN=<発行したトークン>
$ curl -s -X POST -H 'Content-Type: application/json-rpc' \\
    -H "Authorization: Bearer $TOKEN" \\
    -d '{"jsonrpc":"2.0","method":"host.get",
         "params":{"output":["hostid","host","status"]},"id":2}' \\
    http://localhost:8080/api_jsonrpc.php | python3 -m json.tool

# 4. ホストグループを作る
$ curl -s -X POST -H 'Content-Type: application/json-rpc' \\
    -H "Authorization: Bearer $TOKEN" \\
    -d '{"jsonrpc":"2.0","method":"hostgroup.create",
         "params":{"name":"Lab hosts"},"id":3}' \\
    http://localhost:8080/api_jsonrpc.php

# 5. 直近の障害を取得する
$ curl -s -X POST -H 'Content-Type: application/json-rpc' \\
    -H "Authorization: Bearer $TOKEN" \\
    -d '{"jsonrpc":"2.0","method":"problem.get",
         "params":{"output":"extend","recent":true},"id":4}' \\
    http://localhost:8080/api_jsonrpc.php | python3 -m json.tool""",
        caption="API の操作")
    D.add_note(doc, "API のエンドポイントは Web サーバー経由であるため、"
                    "WSL 内からは http://localhost:8080/api_jsonrpc.php、"
                    "Windows 側からも同じ URL で到達できる。", "tip")

    # ---- シナリオ10
    D.h(doc, 2, "シナリオ10　ログ監視を試す")
    D.add_table(doc, ["項目", "内容"],
        [["目的", "アクティブチェック専用の監視と、手動クローズの必要性を理解する"], ["所要時間", "25 分"]],
        [1.4, 6.8], size=9)
    D.add_code(doc, """# 1. 監視対象のログを用意する
# mkdir -p /var/log/lab
# touch /var/log/lab/app.log
# chmod 644 /var/log/lab/app.log

# 2. アイテムを作る
#   タイプ   : Zabbix エージェント（アクティブ）   ← 重要
#   キー     : log[/var/log/lab/app.log,"(ERROR|FATAL)",,,skip]
#   データ型 : ログ
#   更新間隔 : 30s
#   ヒストリ : 7d

# 3. トリガーを作る
#   名前     : 【学習】アプリログにFATALが出力された
#   条件式   : find(/Zabbix server/log[/var/log/lab/app.log,"(ERROR|FATAL)",,,skip],,"regexp","FATAL")=1
#   手動クローズを許可 : チェックする   ← 重要

# 4. エージェントがアイテムを受け取るまで待つ（重要）
#    アイテムを作ってすぐ書き込むと、skip の仕様により読み飛ばされる。
#    ［データ収集］→［ホスト］→［アイテム］で対象の「情報」列にエラーが無いことを
#    確認し、1 分ほど置いてから次へ進む。

# 5. ログに書き込んで検知させる
# echo "$(date) INFO  normal message"        >> /var/log/lab/app.log
# echo "$(date) ERROR something went wrong"  >> /var/log/lab/app.log
# echo "$(date) FATAL service is down"       >> /var/log/lab/app.log

# 6. ［監視データ］→［最新データ］でログ行が取り込まれることを確認
# 7. ［監視データ］→［障害］で障害が出たら、手動で「閉じる」""",
        caption="ログ監視")
    D.add_note(doc, "キー末尾の skip は「アイテムの監視を始めた時点より後に追記された行だけを読む」"
                    "という指定である。したがってアイテム作成の直後に書き込むと、"
                    "エージェントがそのアイテムを受け取るより前に書かれた行は"
                    "**すべて読み飛ばされる**。\n"
                    "実測では、アイテム作成の約 20 秒後に 3 行追記したところ 5 分待っても"
                    "取り込まれず、その後あらためて追記した行は 30 秒で取り込まれた。"
                    "「設定は正しいのに値が来ない」と思ったら、まず新しい行を"
                    "もう一度追記してみること。", "warn")
    D.add_table(doc,
        ["つまずきやすい点", "対処"],
        [
            ["値が全く来ない", "アイテムのタイプが「Zabbix エージェント（アクティブ）」になっているか。\n"
                     "エージェントの ServerActive と Hostname が正しいか"],
            ["既存の行が全部取り込まれる", "キーの最後に skip を付けると、設定時点より後の行だけを取り込む"],
            ["障害が復旧しない", "ログ検知は自動では戻らない。手動クローズを許可し、運用者が閉じる"],
            ["行が読み飛ばされる", "MaxLinesPerSecond（既定 20）を超えている。大量出力するログでは調整する"],
        ], [2.4, 5.8], size=8.5)

    # ---- シナリオ11
    D.h(doc, 2, "シナリオ11　ダッシュボードを作る")
    D.add_table(doc, ["項目", "内容"],
        [["目的", "運用で毎日見る画面を自分で組み立てる"], ["所要時間", "25 分"]],
        [1.4, 6.8], size=9)
    D.numbered(doc, [
        "［ダッシュボード］→［すべてのダッシュボード］→［ダッシュボードの作成］",
        "ウィジェット「問題」を追加し、深刻度を「警告」以上に絞る",
        "ウィジェット「グラフ」を追加し、CPU 使用率とメモリ使用率を 1 枚に並べる",
        "ウィジェット「Top hosts」を追加し、CPU 使用率の高い順に表示する",
        "ウィジェット「ゲージ」を追加し、ディスク使用率を表示する",
        "ウィジェット「時計」「テキスト」で見出しを付け、共有設定で他ユーザーへ公開する",
    ])

    # ---- シナリオ12
    D.h(doc, 2, "シナリオ12　メンテナンス期間で通知を止める")
    D.add_table(doc, ["項目", "内容"],
        [["目的", "計画作業中の通知抑止を理解する"], ["所要時間", "20 分"]],
        [1.4, 6.8], size=9)
    D.numbered(doc, [
        "［データ収集］→［メンテナンス］→［メンテナンス期間の作成］",
        "名前：学習用メンテナンス／メンテナンスタイプ：データ収集あり／"
        "期間：今から 1 時間／対象：ホスト「Zabbix server」",
        "アクション側の条件に「メンテナンス期間中は抑止する」が入っていることを確認する",
        "シナリオ4 の方法で障害を起こし、画面には出るが通知が飛ばないことを確認する",
        "メンテナンスタイプを「データ収集なし」に変えて同じことを試し、グラフが欠けることを確認する",
    ])

    # ---- シナリオ13
    D.h(doc, 2, "シナリオ13　Zabbix 自身の状態を見る")
    D.add_table(doc, ["項目", "内容"],
        [["目的", "監視基盤の健全性をどう測るかを理解する"], ["所要時間", "25 分"]],
        [1.4, 6.8], size=9)
    D.numbered(doc, [
        "［レポート］→［システム情報］を開き、必要性能（NVPS）と稼働状況を確認する",
        "［管理］→［キュー］を開き、遅延しているアイテムが無いことを確認する",
        "ホスト「Zabbix server」にテンプレート「Zabbix server health」が付いていることを確認する",
        "［監視データ］→［最新データ］で、zabbix[...] で始まるアイテムの値を見る",
        "下表のアイテムをまとめたダッシュボードを作る",
    ])
    D.add_table(doc,
        ["アイテムキー", "見方"],
        [
            ["zabbix[wcache,values,all]", "変化率が実測 NVPS になる"],
            ["zabbix[rcache,buffer,pfree]", "設定キャッシュの空き率。低いなら CacheSize を増やす"],
            ["zabbix[wcache,history,pfree]", "ヒストリキャッシュの空き率。低いなら DB 書き込みが遅い"],
            ["zabbix[vcache,buffer,pfree]", "バリューキャッシュの空き率"],
            ["zabbix[process,poller,avg,busy]", "ポーラーのビジー率。75% を超えるなら StartPollers を増やす"],
            ["zabbix[queue]", "遅延しているアイテム数"],
            ["zabbix[uptime]", "サーバープロセスの稼働時間"],
        ], [3.0, 5.2], size=8.5, mono_cols=(0,))
    D.add_code(doc, """# 負荷をかけて数値の変化を観察する
#  例：更新間隔 10s のアイテムを 100 個作る（テンプレートとLLDで一気に増やす）
#  その前後で［レポート］→［システム情報］の必要性能を比較する

# コマンドラインから内部状態を見る
# zabbix_server -R diaginfo
#   → ヒストリキャッシュ・前処理・値キャッシュ・LLD・アラートの各診断情報が出る""",
        caption="観察")
    D.add_note(doc, "zabbix[...] は「Zabbix 内部」タイプのアイテムであり、"
                    "サーバー自身が算出する。エージェントのキーではないため、"
                    "zabbix_get で取得しようとしても "
                    "ZBX_NOTSUPPORTED: Invalid item key format になる（実測で確認）。"
                    "値を見る手段はフロントエンドの［最新データ］か、"
                    "コマンドラインなら zabbix_server -R diaginfo である。", "warn")

    # ---- シナリオ14
    D.h(doc, 2, "シナリオ14　データの保持とハウスキーピングを確かめる")
    D.add_table(doc, ["項目", "内容"],
        [["目的", "DB 容量が何で決まるかを体感する"], ["所要時間", "25 分"]],
        [1.4, 6.8], size=9)
    D.add_code(doc, """# 1. 現在の DB サイズを確認する
# sudo -u postgres psql zabbix -c "SELECT pg_size_pretty(pg_database_size('zabbix'));"

# 2. テーブル別のサイズを見る
# sudo -u postgres psql zabbix -c "
  SELECT relname, pg_size_pretty(pg_total_relation_size(relid)) AS size
  FROM pg_catalog.pg_statio_user_tables
  ORDER BY pg_total_relation_size(relid) DESC LIMIT 10;"

# 3. ［管理］→［ハウスキーピング］で
#    ヒストリを 1d、トレンドを 7d に変更してみる

# 4. ハウスキーピングを即時実行する
# zabbix_server -R housekeeper_execute

# 5. 再度サイズを確認して変化を見る""", caption="DB サイズの確認")
    D.add_table(doc,
        ["確認ポイント", "期待される理解"],
        [
            ["history 系テーブルが最大", "容量は収集間隔 × アイテム数 × 保持期間で決まる"],
            ["保持期間を縮めてもすぐには減らない", "PostgreSQL では削除後に VACUUM／再編成が必要"],
            ["ログ系のテーブルは行あたりが大きい", "ログ監視は容量への影響が大きい"],
        ], [3.4, 4.8], size=8.5)

    # ---- 実測記録
    D.h(doc, 2, "11.15　学習シナリオの実測記録")
    D.body(doc, "シナリオ1〜11 を、第9章で構築した環境に対して実際に実行した結果である"
                "（2026年9月22日、Zabbix API と CLI から実施）【実測】。"
                "シナリオ6（Windows 端末の監視）は Windows 側へのエージェント導入を伴うため未実施、"
                "シナリオ12〜14 も未実施である。")
    D.add_table(doc,
        ["シナリオ", "結果", "実測値・確認できたこと"],
        [
            ["1　収集されている値を読む", "合格（記述を修正）",
             "ヒストリ 31d／トレンド 365d、データ点の間隔 30 秒を確認。\nCPU 使用率が従属アイテムである点を本文に追記"],
            ["2　自分でアイテムを作る", "合格（記述を修正）",
             "重複しないキーで作成 → 10.3 秒で値が到着。\n既定テンプレートとのキー重複を本文に追記"],
            ["3　UserParameter", "合格",
             "zabbix_get で lab.logins=1、lab.filecount[/etc]=134。\nアイテムには 30.3 秒で値が到着"],
            ["4　トリガーと障害の発生", "合格",
             "CPU 負荷 →101.3 秒で障害発生、負荷停止 →122.8 秒で自動解決。\nnginx 停止も障害として記録された"],
            ["5　通知を飛ばす", "合格（注意点を追記）",
             "スクリプト型メディアタイプで通知を出力。マクロはすべて展開された。\n「アクション作成前から開いている障害には飛ばない」を追記"],
            ["6　Windows 端末の監視", "未実施", "Windows 側へのエージェント導入を伴うため"],
            ["7　テンプレートを作る", "合格",
             "テンプレート作成、マクロ定義、トリガー、ホストへのリンク、\nホスト側マクロでの上書き、YAML エクスポート（722 文字）まで確認"],
            ["8　LLD を観察する", "不合格 →修正後に合格",
             "tmpfs は既定フィルタで除外されるため検出されず。\nマクロを上書きすると 60.4 秒で 7 アイテムが自動生成された"],
            ["9　API を操作する", "合格",
             "apiinfo.version は認証不要、API トークン発行、\nトークンでの host.get、hostgroup.create、problem.get を確認"],
            ["10　ログ監視", "不合格 →修正後に合格",
             "skip により監視開始前の行は無視される。\n改めて追記した行は 30.3 秒で取り込み、\n262.6 秒でトリガー発火、手動クローズ 10.2 秒"],
            ["11　ダッシュボードを作る", "合格",
             "problems／clock／item／gauge／tophosts の 5 種類を配置できた"],
        ], [2.0, 1.6, 4.6], size=8)

    D.add_note(doc, "シナリオ8 と 10 は、本書の初版どおりに実行すると待っても結果が出ない状態になった。"
                    "いずれも Zabbix 側の不具合ではなく、既定のフィルタ設定と skip の仕様によるものである。"
                    "本文はこの実測結果を反映して修正済みである。", "warn")

    D.add_table(doc,
        ["検知にかかった時間", "実測値", "内訳"],
        [
            ["CPU 使用率のトリガー", "約 100 秒", "マスターアイテムの更新間隔 1m ＋ avg(...,1m) の評価期間"],
            ["CPU 使用率の自動回復", "約 120 秒", "同上"],
            ["ログ監視の取り込み", "約 30 秒", "アイテムの更新間隔 30s"],
            ["ログ監視のトリガー発火", "約 260 秒", "取り込み後、find() の評価と設定キャッシュの反映を含む"],
            ["通知の送信", "ほぼ即時", "障害イベント生成後、エスカレータが 1 ステップ目を実行"],
            ["LLD による自動生成", "約 60 秒", "マスターアイテム vfs.fs.get の更新間隔 1m"],
        ], [2.4, 1.4, 4.4], size=8,
        caption="表：検知までにかかる時間の目安（この学習環境での実測）")

    # ============================================================ 第12章
    D.h(doc, 1, "第12章　スナップショットとやり直し", page_break=True)
    D.body(doc, "学習では壊すことが前提である。壊してから戻す手順を先に身に付けておくと、"
                "思い切った操作ができるようになる。")

    D.h(doc, 2, "12.1　エクスポートとインポート")
    D.add_code(doc, """rem 【取得】対象を停止してから書き出す
PS> wsl --shutdown
PS> wsl --export AlmaLinux-9 D:\\wsl-backup\\alma9-20260922.tar

rem 圧縮形式で書き出す（新しい WSL）
PS> wsl --export AlmaLinux-9 D:\\wsl-backup\\alma9.tar.gz --vhd

rem 【復元】いったん登録解除してから読み込む
PS> wsl --unregister AlmaLinux-9
PS> wsl --import AlmaLinux-9 C:\\wsl\\alma9 D:\\wsl-backup\\alma9-20260922.tar

rem 【別名で復元】元を残したまま復元する（推奨）
PS> wsl --import AlmaLinux-9-restore C:\\wsl\\alma9-restore ^
      D:\\wsl-backup\\alma9-20260922.tar
PS> wsl -d AlmaLinux-9-restore -u root""", caption="エクスポート／インポート")
    D.add_note(doc, "wsl --import で復元したディストリビューションは、"
                    "既定ユーザーが root に戻る。/etc/wsl.conf の [user] default を"
                    "設定し直すか、wsl -d <名前> -u <ユーザー> で起動する。", "warn")

    D.h(doc, 2, "12.2　やり直しの段階")
    D.add_table(doc,
        ["レベル", "操作", "所要時間", "使う場面"],
        [
            ["1", "サービスの再起動\n（systemctl restart）", "数秒", "設定変更の反映"],
            ["2", "ディストリビューションの再起動\n（wsl --terminate → 起動）", "数十秒", "wsl.conf の変更を反映"],
            ["3", "WSL 全体の再起動\n（wsl --shutdown）", "1 分程度", ".wslconfig の変更を反映"],
            ["4", "Zabbix の再構築\n（DB を落として作り直す）", "10 分程度", "DB スキーマを壊した場合"],
            ["5", "tar から復元\n（unregister → import）", "5〜15 分", "OS ごとおかしくなった場合"],
            ["6", "ディストリビューションの再導入", "15 分程度", "最後の手段"],
        ], [0.8, 3.0, 1.4, 3.0], size=8.5, align_center_cols=(0,))

    D.h(doc, 2, "12.3　Zabbix だけを作り直す")
    D.add_code(doc, """# データベースだけ作り直す
# systemctl stop zabbix-server
# sudo -u postgres dropdb zabbix
# sudo -u postgres createdb -O zabbix zabbix
# zcat /usr/share/zabbix-sql-scripts/postgresql/server.sql.gz | \\
    sudo -u zabbix psql zabbix
# rm -f /etc/zabbix/web/zabbix.conf.php     # ウィザードをやり直す
# systemctl start zabbix-server nginx php-fpm

# パッケージごと入れ直す
# dnf remove -y 'zabbix*'
# rm -rf /etc/zabbix /var/log/zabbix
# （第9.5 節からやり直す）""", caption="Zabbix の再構築")

    # ============================================================ 第13章
    D.h(doc, 1, "第13章　学習環境の維持", page_break=True)

    D.h(doc, 2, "13.1　起動と停止")
    D.add_code(doc, """rem 起動
PS> wsl -d AlmaLinux-9

rem 中のサービスだけ確認する
PS> wsl -d AlmaLinux-9 -u root systemctl status zabbix-server --no-pager

rem 停止（個別 / 全体）
PS> wsl --terminate AlmaLinux-9
PS> wsl --shutdown

rem 起動中のものを確認
PS> wsl --list --running""", caption="起動と停止")
    D.add_note(doc, "WSL のディストリビューションは、一定時間アイドル状態が続くと自動的に停止する"
                    "（[general] instanceIdleTimeout、既定 15000 ミリ秒）［2］。"
                    "学習中に勝手に止まると困る場合は -1 を設定する。"
                    "なお、Windows をシャットダウン・再起動・ログオフすると WSL も停止する。", "note")

    D.h(doc, 2, "13.2　ディスク使用量の管理")
    D.add_code(doc, """rem 仮想ディスクの実サイズを確認する
PS> Get-ChildItem "$env:LOCALAPPDATA\\Packages" -Recurse -Filter ext4.vhdx |
      Select-Object FullName, @{n='GB';e={[math]::Round($_.Length/1GB,2)}}

rem WSL 内で不要ファイルを消してから縮小する
PS> wsl -d AlmaLinux-9 -u root dnf clean all
PS> wsl --shutdown

rem 縮小（新しい WSL のコマンド）
PS> wsl --manage AlmaLinux-9 --set-sparse true

rem 旧来の方法（diskpart）【一般】
PS> diskpart
DISKPART> select vdisk file="<ext4.vhdx のフルパス>"
DISKPART> attach vdisk readonly
DISKPART> compact vdisk
DISKPART> detach vdisk
DISKPART> exit""", caption="ディスクの縮小")
    D.add_note(doc, "WSL の仮想ディスクは、中のファイルを削除しても自動では小さくならない。"
                    "学習で何度も作り直すと Windows 側の空き容量を圧迫するため、"
                    "定期的に縮小するか、.wslconfig の [experimental] sparseVhd=true を"
                    "設定しておく［2］。", "warn")

    D.h(doc, 2, "13.3　更新")
    D.add_code(doc, """rem WSL 本体
PS> wsl --update
PS> wsl --version

rem ディストリビューション内
# dnf -y update
# systemctl restart zabbix-server zabbix-agent2 nginx php-fpm

rem Zabbix だけ更新する
# dnf update 'zabbix*'
# systemctl restart zabbix-server""", caption="更新")

    D.h(doc, 2, "13.4　デスクトップから起動できるようにする")
    D.body(doc, "学習のたびにコマンドを打つのは続かない。"
                "WSL の起動・サービスの起動・ブラウザの起動をまとめたショートカットを"
                "デスクトップに置いておくと、クリック 1 回で学習を再開できる。")

    D.h(doc, 3, "(1) WSL のシェルを開くショートカット")
    D.add_table(doc,
        ["項目", "値"],
        [
            ["リンク先", "C:\\Windows\\System32\\wsl.exe"],
            ["引数", "-d AlmaLinux-9 --cd ~"],
            ["作業フォルダ", "%USERPROFILE%"],
            ["アイコン", "AlmaLinux のパッケージから取り出した .ico を任意の場所に置いて指定"],
        ], [1.8, 6.4], size=8.5)
    D.add_note(doc, "--cd ~ はショートカットから渡すと Linux 側のホームディレクトリ（既定ユーザーが"
                    "root なら /root）で開く。ただし PowerShell のプロンプトから同じコマンドを"
                    "打つと、チルダが Windows 側で展開されて /mnt/c/Users/<ユーザー> になる"
                    "（実測で確認）。動作確認するときはこの違いに注意する。\n"
                    "アイコンを C:\\Program Files\\WindowsApps\\ 配下のパスで直接指定すると、"
                    "ストアアプリ更新時にバージョン番号入りのフォルダ名が変わってアイコンが"
                    "消えるため、別の場所へコピーして指定する。", "tip")

    D.h(doc, 3, "(2) 管理コンソールを開くショートカット")
    D.body(doc, "Web フロントエンドの URL を直接ショートカットにすると、WSL が停止している"
                "状態ではページが開けない。次のようなスクリプトを経由させ、"
                "「WSL を起動 → サービスを起動 → 応答を待つ → ブラウザを開く」まで"
                "面倒を見させる。")
    D.add_code(doc, """# start-zabbix-web.ps1
$Distro   = 'AlmaLinux-9'
$Url      = 'http://localhost:8080/'
$Services = 'postgresql zabbix-server zabbix-agent2 nginx php-fpm'

# 1. ディストリビューションを起動
& wsl.exe -d $Distro -u root -- /bin/true

# 2. サービスを起動（起動済みなら何も起きない）
& wsl.exe -d $Distro -u root -- bash -lc "systemctl start $Services"

# 3. サービスの状態を表示
#    ※ 引用符や $() を含む文字列を bash -lc へ渡すと wsl.exe の引数解釈で壊れるため、
#      サービスごとに素の引数で呼ぶ
foreach ($s in $Services.Split(' ')) {
    $v = (& wsl.exe -d $Distro -u root -- systemctl is-active $s) -join ''
    Write-Host ('{0}={1}' -f $s, $v.Trim())
}

# 4. 8080 番が応答するまで待ってからブラウザを開く
for ($i = 1; $i -le 90; $i++) {
    try {
        if ((Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 3).StatusCode -eq 200) {
            Start-Process $Url; break
        }
    } catch { Start-Sleep -Seconds 1 }
}""", caption="起動スクリプトの骨子")
    D.add_table(doc,
        ["項目", "値"],
        [
            ["リンク先", "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe"],
            ["引数", "-NoProfile -ExecutionPolicy Bypass -File \"<スクリプトのフルパス>\""],
            ["アイコン", "/usr/share/zabbix/assets/img/touch-icon-192x192.png を\n.ico に変換したもの"],
        ], [1.8, 6.4], size=8.5)
    D.add_note(doc, "-ExecutionPolicy Bypass を付けるのは、署名していない .ps1 を"
                    "実行ポリシーの既定値のままでも起動できるようにするため。"
                    "ショートカットの引数には %LOCALAPPDATA% のような環境変数ではなく"
                    "展開済みのフルパスを書いた方が確実である。\n"
                    "実測では、WSL を完全停止（wsl --shutdown）した状態からブラウザが"
                    "開くまで約 15 秒だった。", "note")

    D.h(doc, 2, "13.5　学習環境の運用チェック")
    D.add_table(doc,
        ["頻度", "作業"],
        [
            ["学習の都度", "作業前に wsl --export でスナップショットを取る"],
            ["学習の都度", "Zabbix サーバーが起動しているか確認する（systemctl status）"],
            ["週次", "dnf -y update で OS を更新する"],
            ["月次", "wsl --update で WSL を更新する"],
            ["月次", "仮想ディスクのサイズを確認し、必要なら縮小する"],
            ["随時", "不要になったディストリビューションを unregister する"],
        ], [1.4, 6.8], size=8.5)

    # ============================================================ 第14章
    D.h(doc, 1, "第14章　トラブルシューティング", page_break=True)

    D.h(doc, 2, "14.1　WSL に起因するもの")
    D.add_table(doc,
        ["症状", "原因", "対処"],
        [
            ["wsl.conf を変えても反映されない", "ディストリビューションが停止していない",
             "wsl --shutdown を実行し、wsl --list --running で\n停止を確認してから起動する（8 秒ルール）［2］"],
            [".wslconfig を変えても反映されない", "同上、または書式の誤り",
             "wsl --shutdown。キー名の綴りを確認する。\n誤ったキーは無視される［2］"],
            ["systemctl が使えない", "systemd が有効になっていない",
             "/etc/wsl.conf に [boot] systemd=true を書き、\nwsl --shutdown してから起動［2］"],
            ["WSL が勝手に停止する", "アイドルによる自動停止",
             "[general] instanceIdleTimeout=-1 を設定する［2］。\n新しい WSL が必要"],
            ["Windows から localhost で繋がらない", "localhostForwarding の不調、\nまたはサービスが特定 IP でのみ待ち受け",
             "wsl --shutdown で再起動。nginx の listen を\nアドレス指定なしにする"],
            ["WSL の IP が毎回変わる", "NAT モードの仕様",
             "学習では localhost 経由で使う。\n固定したい場合は mirrored モードを検討［2］"],
            ["ディスク容量が戻らない", "仮想ディスクは自動縮小しない", "第13.2 節の縮小手順"],
            ["メモリを大量に消費する", "既定で物理メモリの 50% を割り当てる［2］",
             ".wslconfig の memory で上限を設定する"],
            ["起動が非常に遅い", "systemd のユニット起動待ち",
             "systemd-analyze blame で原因を確認。\n[boot] initTimeout を調整［2］"],
            ["時刻がずれている", "スリープ復帰後などに発生することがある",
             "wsl --shutdown で再起動する。\n本書の範囲では未検証"],
            ["Wsl/Service/CreateInstance/\nHCS_E_CONNECTION_TIMEOUT", "WSL の仮想マシン起動がタイムアウトした",
             "wsl --shutdown で一度落としてから起動し直す。\n実測でも一度発生し、この操作で復旧した"],
            ["新しく作った Windows 側の\nフォルダが /mnt/c に見えない", "9p ファイルシステムのディレクトリ情報が古い",
             "wsl --shutdown で再起動する。急ぐ場合は\nbase64 などで標準入出力を経由して受け渡す"],
            ["bash -lc に渡したコマンドが\n壊れる（Too few arguments 等）", "PowerShell → wsl.exe の引数解釈で\n引用符や $() が失われる",
             "スクリプトファイルにしてパスで渡すか、\n引用符を含まない素の引数で呼ぶ"],
        ], [2.2, 2.4, 3.6], size=7.5)

    D.h(doc, 2, "14.2　Zabbix に起因するもの")
    D.add_table(doc,
        ["症状", "確認", "対処"],
        [
            ["サーバーが起動しない", "/var/log/zabbix/zabbix_server.log",
             "DB 接続情報、PostgreSQL の起動、スキーマ投入の有無"],
            ["psql が終わらない（応答しない）", "ps -ef | grep psql",
             "PGPASSWORD が誤りでパスワード入力待ちになっている。\n-w を付けて即エラーにさせる（§9.6）"],
            ["password authentication failed\nfor user \"zabbix\"", "pg_authid の rolpassword が NULL か",
             "ロール作成時にパスワードが設定できていない。\nALTER ROLE zabbix PASSWORD '...' で設定し直す"],
            ["zabbix[...] を zabbix_get で\n取ると Invalid item key format", "アイテムのタイプ",
             "内部アイテムはサーバーが算出するもので、\nエージェントのキーではない（§シナリオ13）"],
            ["フロントエンドが真っ白", "/var/log/php-fpm/error.log、\n/var/log/nginx/error.log", "PHP 拡張の不足、権限"],
            ["「Zabbix サーバーが起動していません」", "zabbix.conf.php のサーバー設定",
             "localhost:10051 になっているか。\nzabbix-server が起動しているか"],
            ["値が来ない", "zabbix_get で手動取得", "エージェントの起動、Server パラメータ"],
            ["アクティブチェックが動かない", "エージェントのログ",
             "ServerActive の設定、Hostname と Zabbix 上のホスト名の一致"],
            ["アイテムが「サポートされていません」", "アイテム一覧のエラーアイコン", "キーの綴り、引数"],
            ["トリガーが上がらない", "最新データに値が来ているか", "条件式の書式、トリガーが有効か"],
            ["通知が来ない", "［レポート］→［アクションログ］", "シナリオ5 の切り分け手順"],
            ["画面が重い", "DB サイズ", "ヒストリの保持期間を短くする"],
        ], [2.2, 2.6, 3.4], size=7.5)

    D.h(doc, 2, "14.3　調査に使うコマンド")
    D.add_code(doc, """# WSL 側
PS> wsl --status
PS> wsl --version
PS> wsl --list --verbose
PS> wsl --list --running
PS> wsl -d AlmaLinux-9 -u root dmesg | tail -40

# Linux 側
$ systemctl --failed
$ systemctl status zabbix-server nginx php-fpm postgresql --no-pager
$ journalctl -u zabbix-server -n 50 --no-pager
$ tail -f /var/log/zabbix/zabbix_server.log
$ tail -f /var/log/zabbix/zabbix_agent2.log
$ ss -ltnp
$ free -m
$ df -h

# Zabbix 側
# zabbix_server -R diaginfo
# zabbix_server -R config_cache_reload
# zabbix_server -R log_level_increase
# zabbix_get -s 127.0.0.1 -k agent.ping
# zabbix_agent2 -p | head -40""", caption="調査コマンド")

    # ============================================================ 付録
    D.h(doc, 1, "付録A　WSL コマンドリファレンス", page_break=True)
    D.add_table(doc,
        ["コマンド", "内容"],
        [
            ["wsl --install", "WSL と既定のディストリビューションを導入する［1］"],
            ["wsl --install -d <名前>", "指定したディストリビューションを導入する［1］"],
            ["wsl --install --web-download -d <名前>", "先にダウンロードしてから導入する［1］"],
            ["wsl --list --online", "導入できるディストリビューションの一覧［1］"],
            ["wsl --list --verbose（wsl -l -v）", "導入済みの一覧と状態・WSL 版［1］"],
            ["wsl --list --running", "実行中のものだけ表示［2］"],
            ["wsl --set-default-version <1|2>", "新規導入時の既定バージョン［1］"],
            ["wsl --set-version <名前> <1|2>", "既存の WSL 版を変更［1］"],
            ["wsl --set-default <名前>", "既定のディストリビューションを変更［1］"],
            ["wsl -d <名前>", "指定して起動［1］"],
            ["wsl -d <名前> -u <ユーザー>", "ユーザーを指定して起動"],
            ["wsl <コマンド>", "既定のディストリビューションでコマンドを実行［1］"],
            ["wsl --terminate <名前>", "指定したものを停止［2］"],
            ["wsl --shutdown", "WSL 全体を停止［2］"],
            ["wsl --export <名前> <ファイル>", "tar へ書き出す"],
            ["wsl --import <名前> <フォルダ> <ファイル>", "tar から取り込む"],
            ["wsl --unregister <名前>", "登録解除（データも削除）［1］"],
            ["wsl --update", "WSL 本体を更新する"],
            ["wsl --update --pre-release", "プレビュー版へ更新する［1］"],
            ["wsl --version", "WSL・カーネル・WSLg などの版を表示"],
            ["wsl --status", "既定のディストリビューションと版を表示"],
        ], [3.4, 4.8], size=8, mono_cols=(0,))

    D.h(doc, 1, "付録B　学習チェックシート", page_break=True)
    D.add_table(doc,
        ["段階", "No", "確認項目", "判定", "実施日"],
        [
            ["準備", "1", "wsl --version でバージョンを確認した", "□", ""],
            ["準備", "2", "WSL を最新版へ更新した", "□", ""],
            ["準備", "3", "使用するディストリビューションを決めた", "□", ""],
            ["準備", "4", "一般ユーザーを作成し sudo できる", "□", ""],
            ["準備", "5", "/etc/wsl.conf で systemd を有効にした", "□", ""],
            ["準備", "6", ".wslconfig でメモリ・CPU を調整した", "□", ""],
            ["準備", "7", "作業前のスナップショットを取得した", "□", ""],
            ["構築", "8", "PostgreSQL を導入し起動した", "□", ""],
            ["構築", "9", "Zabbix 公式リポジトリを導入した", "□", ""],
            ["構築", "10", "Zabbix パッケージを導入した", "□", ""],
            ["構築", "11", "DB とスキーマを作成した", "□", ""],
            ["構築", "12", "zabbix_server.conf を設定した", "□", ""],
            ["構築", "13", "nginx を 8080 で設定した", "□", ""],
            ["構築", "14", "全サービスが起動している", "□", ""],
            ["構築", "15", "Windows のブラウザから接続できた", "□", ""],
            ["構築", "16", "セットアップウィザードを完了した", "□", ""],
            ["構築", "17", "管理者パスワードを変更した", "□", ""],
            ["構築", "18", "日本語・タイムゾーンを設定した", "□", ""],
            ["設定", "19", "自ホストの値が収集されている（シナリオ1）", "□", ""],
            ["設定", "20", "アイテムを自分で作成した（シナリオ2）", "□", ""],
            ["設定", "21", "UserParameter を作成した（シナリオ3）", "□", ""],
            ["設定", "22", "トリガーを作り障害を発生・復旧させた（シナリオ4）", "□", ""],
            ["設定", "23", "通知を受け取った（シナリオ5）", "□", ""],
            ["設定", "24", "Windows 端末を監視した（シナリオ6）", "□", ""],
            ["設定", "25", "テンプレートを作成しマクロで上書きした（シナリオ7）", "□", ""],
            ["設定", "26", "LLD の動きを確認した（シナリオ8）", "□", ""],
            ["設定", "27", "API を操作した（シナリオ9）", "□", ""],
            ["設定", "28", "ログ監視を設定した（シナリオ10）", "□", ""],
            ["設定", "29", "ダッシュボードを作成した（シナリオ11）", "□", ""],
            ["設定", "30", "メンテナンス期間で通知を止めた（シナリオ12）", "□", ""],
            ["運用", "31", "Zabbix 自身の状態を確認した（シナリオ13）", "□", ""],
            ["運用", "32", "DB サイズとハウスキーピングを確認した（シナリオ14）", "□", ""],
            ["運用", "33", "スナップショットから復元できた", "□", ""],
            ["運用", "34", "仮想ディスクを縮小した", "□", ""],
        ], [0.8, 0.5, 4.6, 0.6, 1.5], size=7.5, align_center_cols=(1, 3))

    D.h(doc, 1, "付録C　出典一覧", page_break=True)
    D.body(doc, "本書中の［n］は下表の番号に対応する。URL は 2026年9月22日に参照した。"
                "【実測】と記した内容は、同日にこの端末で実行して得た結果である。", first_indent=False)
    D.add_table(doc,
        ["No", "内容", "URL"],
        [
            ["1", "Microsoft Learn：WSL のインストール", "https://learn.microsoft.com/ja-jp/windows/wsl/install"],
            ["2", "Microsoft Learn：WSL の詳細設定の構成\n（wsl.conf と .wslconfig）", "https://learn.microsoft.com/ja-jp/windows/wsl/\nwsl-config"],
            ["3", "WSL リリース一覧（GitHub）", "https://github.com/microsoft/WSL/releases"],
            ["4", "Zabbix ダウンロードページ\n（AlmaLinux 9 / PostgreSQL / nginx を選択した際の手順）", "https://www.zabbix.com/download"],
            ["5", "Zabbix 7.0 ドキュメント：要件", "https://www.zabbix.com/documentation/7.0/en/manual/\ninstallation/requirements"],
            ["6", "Zabbix 7.0 ドキュメント：内部チェック", "https://www.zabbix.com/documentation/7.0/en/manual/\nconfig/items/itemtypes/internal"],
            ["7", "Zabbix 7.0 ドキュメント：ハウスキーピング", "https://www.zabbix.com/documentation/7.0/en/manual/\nweb_interface/frontend_sections/administration/housekeeping"],
            ["8", "Zabbix 7.0 ドキュメント：Zabbix エージェント 2", "https://www.zabbix.com/documentation/7.0/en/manual/\nconcepts/agent2"],
        ], [0.5, 3.6, 4.1], size=8, align_center_cols=(0,))

    D.add_note(doc, "検証の範囲（すべて 2026年9月22日にこの端末で実施）：\n"
                    "・第3章（環境確認）… 実測\n"
                    "・第9章（WSL 上への Zabbix 構築）… 実測。結果は第9.11 節\n"
                    "・第11章 シナリオ1〜5、7〜11 … 実測。結果は第11.15 節\n"
                    "・第13.4 節（デスクトップショートカット）… 作成・動作確認済み\n"
                    "未実施：シナリオ6（Windows 端末の監視。Windows 側へのエージェント導入を伴うため）、"
                    "シナリオ12〜14。\n"
                    "第10章のセットアップウィザードは、フロントエンドへのログインを伴うため画面操作は行わず、"
                    "ウィザードが生成する /etc/zabbix/web/zabbix.conf.php を直接作成する方法で構成した。"
                    "ログイン画面が表示されるところまでを確認している。\n"
                    "実行時に想定外のエラーが出た場合は、第14章の切り分け手順と、"
                    "本編（業務用手順書）の第22章を併せて参照すること。", "warn")
