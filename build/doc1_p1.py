# -*- coding: utf-8 -*-
"""本編 第1章〜第8章"""
import docxlib as D


def build(doc):
    # ============================================================ 第1章
    D.h(doc, 1, "第1章　本書の目的と適用範囲", page_break=True)

    D.h(doc, 2, "1.1　目的")
    D.body(doc, "本書は、Linux サーバーを新規に構築し、その上に統合監視ソフトウェア Zabbix を導入して、"
                "監視設計・通知設計を行い、日常運用とバージョンアップまでを回すための一連の作業手順を整理した"
                "技術文書である。個別の製品紹介ではなく、実機作業の順番と、各作業で決めるべき設定値、"
                "その設定値の根拠（公式ドキュメントの記述）を一冊に収めることを狙いとしている。")
    D.body(doc, "監視基盤は「入れて終わり」の製品ではなく、監視対象の増減・通知先の変更・データ量の増大に"
                "合わせて継続的に手を入れ続ける基盤である。そのため本書では構築手順と同じ分量を運用手順に"
                "割いている。")

    D.h(doc, 2, "1.2　対象読者")
    D.bullets(doc, [
        ("監視基盤の構築担当者：", "Linux サーバーの構築経験はあるが、Zabbix の構築は初めてという読者"),
        ("監視基盤の運用担当者：", "既に稼働している Zabbix の日常運用・障害対応・容量管理を引き継ぐ読者"),
        ("設計レビュー担当者：", "構成・サイジング・冗長化方針の妥当性を確認する立場の読者"),
    ])
    D.body(doc, "Linux の基本操作（シェル、vi などのエディタ、systemd、パッケージ管理）は既知のものとして"
                "説明を省略していない箇所もあるが、Zabbix に固有の事項は前提知識を求めずに記述している。")

    D.h(doc, 2, "1.3　適用範囲と前提")
    D.add_table(doc,
        ["区分", "本書が対象とするもの", "本書が対象としないもの"],
        [
            ["OS", "RHEL 9 系（AlmaLinux 9 / Rocky Linux 9 / Oracle Linux 9）、\nUbuntu 24.04 LTS",
             "Windows Server 上の Zabbix サーバー\n（Zabbix サーバーは Linux/UNIX のみ）"],
            ["Zabbix", "Zabbix 7.0 LTS（サーバー／フロントエンド／\nプロキシ／エージェント／エージェント 2）",
             "Zabbix Cloud、商用アプライアンス製品の\n導入代行、有償サポート契約の手続き"],
            ["データベース", "PostgreSQL（主）、MySQL / MariaDB（従）、\nTimescaleDB 拡張", "Oracle Database\n（Zabbix 7.0 で非推奨扱い）"],
            ["導入方式", "公式リポジトリからのパッケージ導入", "ソースビルド、Kubernetes への展開"],
            ["ネットワーク", "単一データセンター内、\nプロキシによる拠点分散", "監視対象機器そのものの設定変更\n（SNMP 有効化など個別手順）"],
        ], [1.3, 3.4, 3.4], size=8.5)

    D.add_note(doc, "本書に記載したコマンドは、公式ドキュメントおよび公式ダウンロードページの記載を典拠と"
                    "しているものと、一般的な構築慣行として筆者が記載しているものが混在する。前者には"
                    "出典番号［n］を付し、付録D に URL を一覧化した。出典番号の無い設定値は「一般的な"
                    "推奨」であり、公式に保証された値ではない。", "note")

    D.h(doc, 2, "1.4　本書の構成")
    D.add_table(doc,
        ["部", "章", "内容"],
        [
            ["第Ⅰ部　設計", "第1章〜第4章", "目的・全体像・バージョン選定・サイジングと前提要件"],
            ["第Ⅱ部　Linux サーバー構築", "第5章〜第8章", "OS 選定と設計、OS インストール、OS 初期設定、データベース構築"],
            ["第Ⅲ部　Zabbix 構築", "第9章〜第12章", "サーバー／フロントエンド導入、フロントエンド初期設定、\nzabbix_server.conf、エージェント導入"],
            ["第Ⅳ部　監視設定", "第13章〜第17章", "監視設定の基本、監視項目設計、障害通知、可視化、自動化"],
            ["第Ⅴ部　拡張と運用", "第18章〜第22章", "分散監視と冗長化、セキュリティ、運用手順、バージョンアップ、\nトラブルシューティング"],
            ["付録", "付録A〜D", "用語集、構築チェックシート、運用チェックシート、出典一覧"],
        ], [1.6, 1.4, 5.0], size=8.5)

    D.h(doc, 2, "1.5　表記規約")
    D.add_table(doc,
        ["表記", "意味"],
        [
            ["# コマンド", "root ユーザーで実行するコマンド"],
            ["$ コマンド", "一般ユーザーで実行するコマンド"],
            ["mysql> コマンド", "MySQL / MariaDB のクライアント内で実行"],
            ["<山括弧>", "環境に応じて読み替える値"],
            ["［n］", "付録D 出典一覧の番号"],
            ["［管理］→［一般設定］", "Zabbix フロントエンドのメニュー階層"],
        ], [2.2, 5.0], size=9)

    D.h(doc, 2, "1.6　調査時点のバージョン前提")
    D.body(doc, "本書の記載内容は 2026年9月22日時点で確認した情報に基づく。監視ソフトウェアはマイナー"
                "バージョンの更新頻度が高いため、実作業の前には必ず公式のリリースノートを確認すること。")
    D.add_table(doc,
        ["項目", "本書の前提", "確認日時点の状況"],
        [
            ["Zabbix（LTS）", "7.0 LTS", "最新マイナーは 7.0.30（2026-08-25 公開）［1］"],
            ["Zabbix（標準）", "7.4", "最新マイナーは 7.4.14（2026-08-25 公開）［1］"],
            ["Zabbix 8.0 LTS", "未採用", "8.0.0beta2（2026-07-09）が最新公開物。\n公式ライフサイクル表では「2026年 第3四半期リリース予定」［2］"],
            ["RHEL 系", "RHEL 9 系", "RHEL 9 はフルサポート 2027-05-31 まで。\nRHEL 10 は 2025-05-20 リリース［7］"],
            ["Ubuntu", "24.04 LTS", "標準サポート 2029年4月まで。26.04 LTS は 2026年4月リリース［8］"],
            ["PostgreSQL", "16 以上", "Zabbix 7.0 の対応範囲は 13.0〜18.X［3］"],
        ], [1.4, 1.6, 5.0], size=8.5)

    # ============================================================ 第2章
    D.h(doc, 1, "第2章　監視基盤の全体像", page_break=True)

    D.h(doc, 2, "2.1　Zabbix とは")
    D.body(doc, "Zabbix は、サーバー・ネットワーク機器・クラウドサービス・アプリケーションを一元的に監視する"
                "オープンソースの統合監視ソフトウェアである。数値・文字列・ログなどの「値」を収集し、蓄積し、"
                "条件式で異常を判定し、通知し、可視化するという一連の機能を単一の製品で提供する。")
    D.body(doc, "Zabbix 7.0 からライセンスが GPL v2.0 から AGPL-3.0 に変更されている［4］。"
                "ソフトウェア自体は無償で利用できるが、商用サポートは Zabbix 社との有償契約が必要である。")

    D.h(doc, 2, "2.2　コンポーネント構成")
    D.add_table(doc,
        ["コンポーネント", "役割", "必須", "既定ポート"],
        [
            ["Zabbix サーバー\n(zabbix-server)", "監視の中枢。値の収集、前処理、トリガー評価、\nアクション実行、DB への書き込みを行う", "必須", "10051/TCP"],
            ["データベース", "設定情報・ヒストリ・トレンド・イベントを保持。\nPostgreSQL / MySQL / MariaDB", "必須", "5432 または\n3306/TCP"],
            ["フロントエンド\n(zabbix-web)", "PHP 製の Web UI。設定・可視化・運用操作を行う。\nWeb サーバー（nginx / Apache）と PHP-FPM が必要", "必須", "80 / 443/TCP"],
            ["Zabbix エージェント\n(zabbix-agent / agent2)", "監視対象ホストに常駐し、OS やミドルウェアの\nメトリクスを収集する", "推奨", "10050/TCP"],
            ["Zabbix プロキシ\n(zabbix-proxy)", "サーバーに代わって収集を行う中継。拠点分散、\nNAT 越え、サーバー負荷分散に用いる", "任意", "10051/TCP"],
            ["Java ゲートウェイ\n(zabbix-java-gateway)", "JMX 監視の中継", "任意", "10052/TCP"],
            ["Web サービス\n(zabbix-web-service)", "定期レポートの PDF 生成、ブラウザ監視の\nスクリーンショット取得", "任意", "10053/TCP"],
        ], [1.8, 4.0, 0.8, 1.1], size=8, align_center_cols=(2, 3))

    D.h(doc, 2, "2.3　データの流れ")
    D.numbered(doc, [
        ("収集：", "ポーラー（サーバー側プロセス）がエージェントや SNMP 機器へ値を取りに行く（パッシブ）か、"
                  "エージェント側からサーバーへ値を送る（アクティブ）。"),
        ("前処理：", "プリプロセッシングワーカーが、収集した生の値に対して差分計算・正規表現抽出・"
                   "JSONPath 抽出・単位変換・スロットリングなどを適用する。"),
        ("キャッシュ：", "前処理済みの値はヒストリキャッシュに積まれ、ヒストリシンカーがまとめて DB へ書き込む。"
                      "同時にバリューキャッシュへ載り、トリガー評価時の DB 参照を減らす。"),
        ("判定：", "ヒストリシンカーが、値に関係するトリガー式を評価する。式が真になると障害イベントが生成される。"),
        ("アクション：", "エスカレータ／アラータが、条件に合致するアクションを実行する（通知送信、リモートコマンド実行）。"),
        ("可視化：", "フロントエンドは DB を直接参照してダッシュボード・グラフ・問題一覧を描画する。"
                  "サーバーへは一部の操作（設定キャッシュのリロードなど）でのみ接続する。"),
    ])
    D.add_note(doc, "フロントエンドはデータベースを直接読む。したがってフロントエンドの応答が遅いときは、"
                    "Zabbix サーバーではなくデータベースの性能を疑うのが先になる。", "tip")

    D.h(doc, 2, "2.4　監視方式")
    D.add_table(doc,
        ["方式", "通信の向き", "用途", "特徴と注意点"],
        [
            ["Zabbix エージェント\n（パッシブ）", "サーバー → エージェント\n(10050/TCP)", "OS メトリクス全般",
             "サーバー側で収集間隔を制御。監視対象へ\nインバウンド通信が必要"],
            ["Zabbix エージェント\n（アクティブ）", "エージェント → サーバー\n(10051/TCP)", "OS メトリクス、ログ監視",
             "NAT 配下や DMZ で有効。ログ監視は\nアクティブのみ対応"],
            ["SNMP エージェント", "サーバー → 機器\n(161/UDP)", "ネットワーク機器、\nハードウェア", "v1/v2c/v3 対応。\nバルク取得で負荷軽減"],
            ["SNMP トラップ", "機器 → サーバー\n(162/UDP)", "機器からの即時通知", "snmptrapd と連携スクリプトが別途必要"],
            ["シンプルチェック", "サーバー → 対象", "死活監視（ICMP）、\nポート監視", "ICMP は fping コマンドに依存"],
            ["HTTP エージェント", "サーバー → 対象", "REST API、\nHTTP エンドポイント", "7.0 で非同期化され\n大量実行に強くなった［4］"],
            ["外部チェック", "サーバー上でスクリプト実行", "既存監視スクリプトの流用", "スクリプト実行がサーバー負荷に\n直結するため多用しない"],
            ["Zabbix トラッパー", "任意の送信元 → サーバー", "バッチ処理結果の送信", "zabbix_sender コマンドを使用"],
            ["計算／集約アイテム", "サーバー内部で算出", "合計値、比率、\nホスト群の集約", "収集通信を伴わない"],
            ["ブラウザアイテム", "サーバー → WebDriver", "画面遷移を伴う合成監視", "Zabbix 7.0 の新機能。\nWebDriver が別途必要［4］"],
        ], [1.5, 1.7, 1.6, 2.8], size=8)

    D.h(doc, 2, "2.5　代表的な構成パターン")
    D.add_table(doc,
        ["パターン", "構成", "適する規模", "留意点"],
        [
            ["単一サーバー構成", "1台にサーバー・DB・フロントエンドを同居", "〜数百ホスト\n（〜1,000 NVPS）",
             "最も簡単。DB と監視処理が同じ I/O を\n奪い合う点に注意"],
            ["DB 分離構成", "監視サーバーと DB サーバーを分離", "数百〜数千ホスト",
             "DB を専用機にでき、バックアップも\n分離しやすい"],
            ["プロキシ分散構成", "拠点・セグメントごとに Zabbix プロキシを配置", "拠点数が多い環境",
             "中央サーバーの負荷と WAN 通信量を削減。\nプロキシ自身の運用対象が増える"],
            ["HA 構成", "Zabbix サーバーを複数ノードでクラスタ化", "停止許容時間が短い環境",
             "Zabbix 7.0 標準機能。DB 側の冗長化は\n別途設計が必要"],
        ], [1.4, 2.4, 1.4, 2.8], size=8.5)

    D.h(doc, 2, "2.6　ライセンスとサポート")
    D.bullets(doc, [
        ("ライセンス：", "Zabbix 7.0 以降は AGPL-3.0。改変して外部にサービス提供する場合の条件が GPL v2.0 と異なるため、"
                     "自社改変を行う場合は法務確認が必要である［4］。"),
        ("サポート：", "コミュニティ版に公式サポートは付かない。Zabbix 社のサブスクリプション（Tier 別）または"
                    "国内パートナーの保守サービスを利用する選択肢がある。"),
        ("ライフサイクル：", "LTS は「フルサポート 3 年 ＋ 限定サポート 2 年」の計 5 年。詳細は第3章で扱う［2］。"),
    ])

    # ============================================================ 第3章
    D.h(doc, 1, "第3章　バージョン選定とライフサイクル", page_break=True)

    D.h(doc, 2, "3.1　リリースポリシー")
    D.body(doc, "Zabbix には LTS（Long Term Support）リリースと、標準リリース（Point Release）の 2 系統がある。"
                "LTS は概ね 2 年ごとに X.0 として公開され、その間に X.2 / X.4 といった標準リリースが挟まる。")
    D.add_table(doc,
        ["区分", "サポート期間", "位置付け", "業務システムでの採用可否"],
        [
            ["LTS リリース\n（例：7.0）", "フルサポート 3 年＋\n限定サポート 2 年＝計 5 年",
             "安定重視。新機能は入らず、\n不具合修正とセキュリティ修正が中心", "推奨"],
            ["標準リリース\n（例：7.4）", "次の LTS が出るまでのフルサポート＋\n約 6 か月の限定サポート",
             "新機能の先行投入", "短命なため原則不可。\n新機能が必須の場合のみ"],
        ], [1.5, 2.4, 3.0, 1.2], size=8.5)
    D.add_note(doc, "フルサポート期間中は全ての不具合修正が提供される。限定サポート期間は"
                    "「重大な不具合とセキュリティ問題のみ」に縮退するため、限定サポート期間に入る前に"
                    "次の LTS へ移行する計画を立てておく。", "note")

    D.h(doc, 2, "3.2　ライフサイクル一覧")
    D.add_table(doc,
        ["バージョン", "リリース日", "フルサポート終了", "限定サポート終了"],
        [
            ["Zabbix 8.0 LTS", "2026年 第3四半期（予定）", "2029年 第3四半期（予定）", "2031年 第3四半期（予定）"],
            ["Zabbix 7.4", "2025-07-01", "8.0 LTS リリースまで", "2026年 第4四半期"],
            ["Zabbix 7.0 LTS", "2024-06-04", "2027-06-30", "2029-06-30"],
            ["Zabbix 6.0 LTS", "2022-02-08", "2025-02-28（終了済）", "2027-02-28"],
        ], [1.6, 2.0, 2.2, 2.2], size=8.5, align_center_cols=(1, 2, 3),
        caption="表3-1　Zabbix ライフサイクル（出典［2］、2026-09-22 時点）")

    D.h(doc, 2, "3.3　Zabbix 8.0 LTS の扱い")
    D.body(doc, "8.0 LTS は公式ライフサイクル表で「2026年 第3四半期リリース予定」とされている［2］。"
                "本書の調査時点（2026-09-22）でリリースノートに掲載されている 8.0 系の最新成果物は "
                "8.0.0beta2（2026-07-09 公開）であり、正式版（GA）の公開は確認できなかった［1］。"
                "また公式ドキュメントの current 版は 7.4 のままであり、公式ダウンロードページでも 8.0 は "
                "「8.0 PRE-RELEASE」として区別されている。")
    D.body(doc, "したがって本書は 7.0 LTS を前提に記述する。8.0 LTS が GA となった後に新規構築を行う場合は、"
                "以下の点を確認したうえで 8.0 LTS を選ぶ判断もあり得る。ただし GA 直後は周辺情報が少ないため、"
                "本番系では 7.0 LTS で構築し、8.0 系は検証環境で先行評価する進め方が無難である。")
    D.bullets(doc, [
        "利用予定のディストリビューション向けパッケージが公式リポジトリに存在するか",
        "使用予定のテンプレート・Webhook 連携が 8.0 に追随しているか",
        "7.0 からのアップグレードパスと DB スキーマ移行の所要時間",
    ])

    D.h(doc, 2, "3.4　コンポーネント間のバージョン互換")
    D.add_table(doc,
        ["組み合わせ", "互換性", "備考"],
        [
            ["サーバー ＝ プロキシ（同一メジャー）", "完全にサポート", "推奨構成"],
            ["サーバー ＞ プロキシ\n（プロキシが 1 つ前の LTS 以降）", "限定的にサポート",
             "設定更新とデータ収集は行われるが機能制限あり。\n暫定状態として扱い、早期に揃える"],
            ["サーバー ＜ プロキシ", "非サポート", "プロキシをサーバーより新しくしてはならない"],
            ["サーバー と エージェント", "旧バージョンのエージェントも概ね動作",
             "アップグレードは推奨だが必須ではない。\n新機能を使う場合はエージェントも更新が必要"],
        ], [2.4, 1.4, 4.2], size=8.5, caption="表3-2　バージョン互換（出典［5］）")
    D.add_note(doc, "アップグレード順序は「サーバー → プロキシ → エージェント」。"
                    "サーバー停止中もプロキシは収集を続けるため、サーバー側の停止時間は"
                    "データ欠損に直結しない［5］。", "tip")

    # ============================================================ 第4章
    D.h(doc, 1, "第4章　サイジングと前提要件", page_break=True)

    D.h(doc, 2, "4.1　サイジングの考え方")
    D.body(doc, "Zabbix のサイジングはホスト台数ではなく NVPS（New Values Per Second：毎秒の新規値数）で行う。"
                "NVPS は「全アイテム数 ÷ 平均収集間隔（秒）」で概算できる。")
    D.add_code(doc, "NVPS ＝ Σ（アイテム数 ÷ 収集間隔[秒]）\n\n"
                    "例：サーバー 200 台 × アイテム 150 個 ＝ 30,000 アイテム\n"
                    "　　平均収集間隔 60 秒 → 30,000 ÷ 60 ＝ 500 NVPS",
                    caption="計算例")
    D.body(doc, "稼働後は内部アイテム zabbix[wcache,values,all] の変化率、または "
                "zabbix[requiredperformance] で実測値を確認できる（第20章参照）。")

    D.h(doc, 2, "4.2　公式のハードウェア目安")
    D.add_table(doc,
        ["規模", "監視メトリクス数", "CPU コア", "メモリ (GiB)", "データベース"],
        [
            ["Small", "1,000", "2", "8", "MySQL / PostgreSQL"],
            ["Medium", "10,000", "4", "16", "MySQL / PostgreSQL"],
            ["Large", "100,000", "16", "64", "MySQL / PostgreSQL / Oracle"],
            ["Very large", "1,000,000", "32", "96", "MySQL / PostgreSQL / Oracle"],
        ], [1.2, 1.8, 1.0, 1.2, 2.8], size=8.5, align_center_cols=(1, 2, 3),
        caption="表4-1　公式ドキュメントのサイジング目安（出典［3］）")
    D.add_note(doc, "この表は Zabbix サーバーとデータベースを同居させた場合の目安である。"
                    "実際には収集方式（SNMP の比率、ログ監視の有無）とヒストリ保持期間で必要資源が"
                    "大きく変わるため、あくまで出発点として扱い、稼働後の実測で見直すこと。", "warn")

    D.h(doc, 2, "4.3　データベース容量の見積もり")
    D.body(doc, "ヒストリ（生値）とトレンド（1 時間ごとの最小・最大・平均）で必要容量が決まる。"
                "概算は次のとおり。")
    D.add_table(doc,
        ["テーブル", "1 レコードあたりの目安", "レコード数の算出", "支配要因"],
        [
            ["history（数値・浮動小数）", "約 90 バイト（索引込み）", "NVPS × 保持秒数", "ヒストリ保持期間"],
            ["history_str / history_text / history_log", "可変（本文長に依存）", "ログ行数",
             "ログ監視の行数。数値系より\n桁違いに膨らみやすい"],
            ["trends / trends_uint", "約 90 バイト", "数値アイテム数 × 保持時間数", "トレンド保持期間"],
            ["events / problem / alerts", "数百バイト", "発生イベント数", "トリガーの粒度と\nフラッピングの有無"],
        ], [2.2, 1.8, 2.0, 2.4], size=8)
    D.add_code(doc, "history 容量 ≒ NVPS × 86,400 × 保持日数 × 90 バイト\n\n"
                    "例：500 NVPS、ヒストリ 31 日保持\n"
                    "　　500 × 86,400 × 31 × 90 ＝ 約 120 GB\n\n"
                    "trends 容量 ≒ 数値アイテム数 × 24 × 保持日数 × 90 バイト\n"
                    "例：30,000 アイテム、トレンド 365 日保持\n"
                    "　　30,000 × 24 × 365 × 90 ＝ 約 23 GB",
                    caption="容量概算")
    D.add_note(doc, "上記は索引を含むおおよその値であり、DB 製品・バージョン・圧縮の有無で変動する。"
                    "TimescaleDB の圧縮を有効にした場合、ヒストリ部分は大幅に縮小するが、"
                    "圧縮率は値の分布に依存するため事前に断定できない。実データでの実測が必要である。", "warn")

    D.h(doc, 2, "4.4　データベース要件")
    D.add_table(doc,
        ["製品", "Zabbix 7.0 の対応範囲", "備考"],
        [
            ["PostgreSQL", "13.0 〜 18.X", "大規模環境では work_mem の調整が必要"],
            ["MySQL / Percona", "8.0.30 〜 9.7.X", "InnoDB 必須"],
            ["MariaDB", "10.5.00 〜 12.3.X", "InnoDB 必須"],
            ["Oracle", "19c 〜 21c", "Zabbix 7.0 で非推奨（deprecated）扱い"],
            ["SQLite", "3.3.5 〜 3.53.X", "プロキシ専用。サーバーでは使用不可"],
        ], [1.6, 2.4, 4.0], size=8.5, caption="表4-2　対応データベース（出典［3］）")
    D.add_note(doc, "文字コードは UTF-8 のみサポートされる。MySQL / MariaDB では "
                    "utf8mb4 文字セット・utf8mb4_bin 照合順序が推奨される［6］。", "note")

    D.h(doc, 2, "4.5　フロントエンドの要件")
    D.add_table(doc,
        ["項目", "要件"],
        [
            ["PHP", "8.0.0 〜 8.5.X"],
            ["必須 PHP 拡張", "mysqli（MySQL の場合）または pgsql（PostgreSQL の場合）、bcmath、mbstring、\n"
                          "sockets、gd（2.0.28 以降）、libxml（2.6.15 以降）、xmlwriter、xmlreader、ctype、session"],
            ["任意 PHP 拡張", "ldap（LDAP 認証）、openssl（SAML）、gettext（翻訳）、cURL（多要素認証・Webhook）"],
            ["Web サーバー", "nginx または Apache。公式パッケージに設定ファイル\n（zabbix-nginx-conf / zabbix-apache-conf）が用意されている"],
            ["画面幅", "最小サポート解像度は横 1200px"],
        ], [1.6, 6.5], size=8.5, caption="表4-3　フロントエンド要件（出典［3］）")

    D.h(doc, 2, "4.6　ネットワーク要件（使用ポート）")
    D.add_table(doc,
        ["通信", "送信元", "宛先", "ポート", "備考"],
        [
            ["エージェント（パッシブ）", "Zabbix サーバー／プロキシ", "監視対象", "10050/TCP", "必須（パッシブ利用時）"],
            ["エージェント（アクティブ）", "監視対象", "Zabbix サーバー／プロキシ", "10051/TCP", "必須（アクティブ利用時）"],
            ["プロキシ（アクティブ）", "Zabbix プロキシ", "Zabbix サーバー", "10051/TCP", "プロキシ利用時"],
            ["プロキシ（パッシブ）", "Zabbix サーバー", "Zabbix プロキシ", "10051/TCP", "プロキシ利用時"],
            ["SNMP ポーリング", "Zabbix サーバー／プロキシ", "ネットワーク機器", "161/UDP", "SNMP 監視時"],
            ["SNMP トラップ", "ネットワーク機器", "Zabbix サーバー／プロキシ", "162/UDP", "トラップ受信時"],
            ["JMX", "Java ゲートウェイ", "Java アプリケーション", "任意", "JMX 監視時"],
            ["Java ゲートウェイ", "Zabbix サーバー", "Java ゲートウェイ", "10052/TCP", "JMX 監視時"],
            ["Web サービス", "Zabbix サーバー", "Zabbix Web サービス", "10053/TCP", "定期レポート利用時"],
            ["データベース", "Zabbix サーバー／フロントエンド", "DB サーバー", "5432 または 3306/TCP", "DB 分離時"],
            ["フロントエンド", "運用端末", "Web サーバー", "443/TCP", "HTTPS 化を推奨"],
            ["ICMP", "Zabbix サーバー／プロキシ", "監視対象", "ICMP echo", "fping 経由"],
        ], [1.9, 1.9, 1.8, 1.3, 1.6], size=8, caption="表4-4　使用ポート一覧")

    D.h(doc, 2, "4.7　本書で前提とする検証構成")
    D.add_table(doc,
        ["項目", "値"],
        [
            ["ホスト名", "zbx-srv01.example.local"],
            ["IP アドレス", "192.168.10.11/24（ゲートウェイ 192.168.10.1）"],
            ["OS", "AlmaLinux 9（RHEL 9 互換）／ 比較対象として Ubuntu 24.04 LTS"],
            ["CPU / メモリ", "4 vCPU / 16 GB"],
            ["ディスク", "OS 用 60GB、DB 用 200GB（別 LV として /var/lib/pgsql に割り当て）"],
            ["Zabbix", "7.0 LTS（サーバー、フロントエンド、エージェント 2）"],
            ["データベース", "PostgreSQL 16（同一ホスト）"],
            ["Web サーバー", "nginx ＋ php-fpm"],
            ["想定規模", "監視対象 200 台、約 30,000 アイテム、約 500 NVPS"],
        ], [1.8, 6.0], size=8.5)

    # ============================================================ 第5章
    D.h(doc, 1, "第5章　Linux サーバー構築（選定と設計）", page_break=True)

    D.h(doc, 2, "5.1　ディストリビューションの選定")
    D.body(doc, "Zabbix の公式リポジトリは、RHEL 系（AlmaLinux、CentOS Stream、Oracle Linux、Rocky Linux、"
                "Amazon Linux 2023）、Debian 系（Debian、Ubuntu、Raspberry Pi OS）、SUSE 系"
                "（SUSE Linux Enterprise Server、openSUSE Leap）向けに提供されている［9］。"
                "どれを選んでも Zabbix の機能差は生じない。選定は OS 側の事情で決めることになる。")
    D.add_table(doc,
        ["観点", "RHEL 系（AlmaLinux / Rocky / Oracle Linux）", "Ubuntu LTS"],
        [
            ["サポート期間", "RHEL 9 はフルサポート 2027-05-31、\n保守サポート 2032-05-31［7］",
             "24.04 LTS は標準サポート 2029年4月。\nUbuntu Pro で 2034年4月まで延長可［8］"],
            ["有償サポート", "Red Hat のサブスクリプション（RHEL 本体）。\nAlmaLinux / Rocky は無償だが公式有償保守は限定的",
             "Canonical の Ubuntu Pro"],
            ["SELinux / AppArmor", "SELinux が標準有効。Zabbix 公式が\nzabbix-selinux-policy を提供", "AppArmor が標準"],
            ["パッケージ管理", "dnf / rpm", "apt / dpkg"],
            ["社内標準との整合", "業務システムでは RHEL 系が標準の組織が多い", "クラウド・コンテナ基盤では Ubuntu が多い"],
        ], [1.3, 3.6, 3.1], size=8)
    D.add_note(doc, "本書は RHEL 9 系（AlmaLinux 9）を主として記述し、Ubuntu 24.04 LTS の手順は"
                    "差分として併記する。どちらを採用するかは、既存サーバー群の標準・運用要員の習熟・"
                    "保守契約の有無で決めるべき事項であり、技術的な優劣で決まるものではない。", "note")

    D.h(doc, 2, "5.2　ディスク構成とファイルシステム設計")
    D.body(doc, "監視サーバーは、データベースの書き込みが継続的に発生する。OS 領域と DB 領域を分離し、"
                "DB 領域が満杯になっても OS が停止しないようにするのが基本方針である。")
    D.add_table(doc,
        ["マウントポイント", "容量目安", "ファイルシステム", "用途・備考"],
        [
            ["/boot", "1 GB", "xfs", "ブートローダとカーネル"],
            ["/boot/efi", "600 MB", "vfat", "UEFI 環境の場合"],
            ["/（ルート）", "20 GB", "xfs (LVM)", "OS 本体"],
            ["/var", "20 GB", "xfs (LVM)", "ログ・パッケージキャッシュ。\n/var/log/journal の肥大化に注意"],
            ["/var/lib/pgsql", "200 GB 以上", "xfs (LVM)", "PostgreSQL データ領域。別 LV とし、\n容量拡張できるようにしておく"],
            ["/home", "5 GB", "xfs (LVM)", "運用ユーザー"],
            ["/tmp", "5 GB", "xfs (LVM)", "tmpfs でも可"],
            ["swap", "メモリの 1/4 程度\n（最大 8 GB 目安）", "swap", "DB サーバーでは大量のスワップは避ける"],
        ], [2.0, 1.6, 1.4, 3.6], size=8, caption="表5-1　ディスク構成例（OS 60GB ＋ DB 200GB の場合）")
    D.add_note(doc, "LVM で構成しておくと、DB 領域の枯渇時に LV 拡張（lvextend ＋ xfs_growfs）で"
                    "オンライン拡張できる。xfs は縮小できないため、初期は控えめに切って後から広げる方が扱いやすい。", "tip")

    D.h(doc, 2, "5.3　セキュリティ設計方針")
    D.add_table(doc,
        ["項目", "方針", "実装"],
        [
            ["SELinux", "Enforcing のまま運用する", "zabbix-selinux-policy パッケージを導入。\n独自スクリプト実行時はポリシー追加で対応"],
            ["ファイアウォール", "必要ポートのみ開放", "firewalld のゾーン／サービス定義"],
            ["SSH", "パスワード認証を禁止、rootログイン禁止", "公開鍵認証、AllowUsers による限定"],
            ["管理者権限", "個人アカウント＋sudo", "root の直接ログインは行わない"],
            ["フロントエンド", "HTTPS のみ、管理画面は接続元を制限", "nginx のリスナ設定と\nファイアウォールで制御"],
            ["パスワード", "初期パスワードは必ず変更", "Zabbix の Admin/zabbix は導入直後に変更"],
            ["監査", "OS の監査ログと Zabbix の監査ログを両方保全", "auditd ＋ Zabbix 監査ログ設定"],
        ], [1.4, 2.6, 4.0], size=8)

    D.h(doc, 2, "5.4　命名規則とドキュメント")
    D.body(doc, "構築前に、後から変更しづらい項目の命名規則を決めておく。特にホスト名・ホストグループ名・"
                "テンプレート名・タグ名は、運用開始後の変更コストが高い。")
    D.add_table(doc,
        ["対象", "規則例", "理由"],
        [
            ["OS ホスト名", "<用途><連番>.<サブドメイン>.<ドメイン>\n例：zbx-srv01.monitor.example.local", "FQDN で一意になること"],
            ["Zabbix ホスト名", "OS ホスト名と一致させる", "エージェントの Hostname と一致しないと\nアクティブチェックが動かない"],
            ["表示名（Visible name）", "日本語の用途名を入れてよい", "運用者が画面で識別しやすい"],
            ["ホストグループ", "<システム名>/<環境>/<役割>\n例：販売管理/本番/APサーバー", "権限をグループ単位で付与するため"],
            ["タグ", "小文字英数、キー＝値形式\n例：service=nginx、env=prod", "通知条件・フィルタに使うため\n表記ゆれを避ける"],
        ], [1.8, 3.2, 3.0], size=8)

    # ============================================================ 第6章
    D.h(doc, 1, "第6章　Linux OS のインストール", page_break=True)

    D.h(doc, 2, "6.1　インストール方式")
    D.add_table(doc,
        ["方式", "内容", "適する場面"],
        [
            ["対話インストール", "ISO から起動し Anaconda（RHEL 系）／Subiquity（Ubuntu）で設定", "1〜数台の構築"],
            ["キックスタート／autoinstall", "設定ファイルを与えて無人インストール", "同一構成を複数台作る場合"],
            ["テンプレート展開", "仮想化基盤のテンプレートから複製", "仮想環境。複製後にホスト名・\nIP・machine-id の再設定が必要"],
            ["クラウドイメージ", "クラウド提供の OS イメージ＋cloud-init", "IaaS 上に構築する場合"],
        ], [1.8, 3.6, 2.6], size=8.5)

    D.h(doc, 2, "6.2　インストール時の設定値（AlmaLinux 9 の例）")
    D.add_table(doc,
        ["設定項目", "設定値", "備考"],
        [
            ["言語", "日本語（日本）", "サーバーのロケールは C.UTF-8 に後で変更してもよい"],
            ["キーボード", "日本語", ""],
            ["タイムゾーン", "アジア/東京", "NTP は後述の chrony で設定"],
            ["ソフトウェア選択", "最小限のインストール", "GUI は入れない。必要なパッケージは後から追加"],
            ["インストール先", "カスタム（LVM）", "表5-1 の構成"],
            ["ネットワーク", "固定 IP、接続を自動で有効化", "DHCP は使用しない"],
            ["ホスト名", "zbx-srv01.example.local", "FQDN で設定"],
            ["root パスワード", "設定する（リモートログインは無効）", ""],
            ["管理ユーザー", "作成し wheel グループに追加", "この後の作業はこのユーザーで行う"],
            ["セキュリティポリシー", "要件に応じて選択", "CIS / PCI-DSS 等の準拠が必要な場合のみ"],
        ], [1.7, 3.0, 3.3], size=8.5)

    D.h(doc, 2, "6.3　キックスタート例（抜粋）")
    D.add_code(doc, """# AlmaLinux 9 kickstart（抜粋）
text
lang ja_JP.UTF-8
keyboard jp
timezone Asia/Tokyo --utc
rootpw --iscrypted <ハッシュ値>
user --name=opsadmin --groups=wheel --iscrypted --password=<ハッシュ値>
network --bootproto=static --ip=192.168.10.11 --netmask=255.255.255.0 \\
        --gateway=192.168.10.1 --nameserver=192.168.10.2 \\
        --hostname=zbx-srv01.example.local --activate
firewall --enabled --service=ssh
selinux --enforcing
bootloader --location=mbr
ignoredisk --only-use=sda,sdb

clearpart --all --initlabel
part /boot     --fstype=xfs  --size=1024 --ondisk=sda
part /boot/efi --fstype=efi  --size=600  --ondisk=sda
part pv.01     --size=1      --grow      --ondisk=sda
part pv.02     --size=1      --grow      --ondisk=sdb
volgroup vg_os  pv.01
volgroup vg_db  pv.02
logvol /     --vgname=vg_os --name=lv_root --fstype=xfs --size=20480
logvol /var  --vgname=vg_os --name=lv_var  --fstype=xfs --size=20480
logvol /home --vgname=vg_os --name=lv_home --fstype=xfs --size=5120
logvol /tmp  --vgname=vg_os --name=lv_tmp  --fstype=xfs --size=5120
logvol swap  --vgname=vg_os --name=lv_swap --fstype=swap --size=4096
logvol /var/lib/pgsql --vgname=vg_db --name=lv_pgdata --fstype=xfs --size=1 --grow

%packages
@^minimal-environment
chrony
vim-enhanced
bash-completion
tar
%end

reboot""", caption="ks.cfg（例）")
    D.add_note(doc, "上記キックスタートは構成例であり、本書の検証環境で実行して確認したものではない。"
                    "適用前に検証環境で動作を確認すること。", "warn")

    D.h(doc, 2, "6.4　インストール直後の確認")
    D.add_code(doc, """# OS バージョン
$ cat /etc/os-release
$ uname -r

# ディスク構成
$ lsblk
$ df -hT
$ sudo vgs; sudo lvs

# ネットワーク
$ ip -br addr
$ ip route
$ cat /etc/resolv.conf

# SELinux とファイアウォール
$ getenforce
$ sudo firewall-cmd --list-all

# 稼働サービス
$ systemctl list-units --type=service --state=running""", caption="確認コマンド")

    # ============================================================ 第7章
    D.h(doc, 1, "第7章　OS 初期設定", page_break=True)
    D.body(doc, "本章の作業は、監視サーバーに限らず Linux サーバーを業務利用する際の共通設定である。"
                "既に社内標準の初期設定手順がある場合はそちらを優先し、本章は差分の確認に用いること。")

    D.h(doc, 2, "7.1　ホスト名・ロケール・タイムゾーン")
    D.add_code(doc, """# ホスト名（FQDN で設定）
# hostnamectl set-hostname zbx-srv01.example.local

# ロケール（サーバーはC.UTF-8 でもよいが、日本語ログを扱うなら ja_JP.UTF-8）
# localectl set-locale LANG=ja_JP.UTF-8
# dnf install -y glibc-langpack-ja      ※ja_JP.UTF-8 を使う場合

# タイムゾーン
# timedatectl set-timezone Asia/Tokyo

# 確認
$ hostnamectl
$ timedatectl""", caption="基本設定")
    D.add_note(doc, "Zabbix フロントエンドの表示タイムゾーンは、OS のタイムゾーンとは別に"
                    "PHP 側とユーザープロファイル側で設定する（第10章）。OS を Asia/Tokyo にしても"
                    "画面が UTC 表示になることがあるのはこのためである。", "note")

    D.h(doc, 2, "7.2　ネットワーク設定（nmcli）")
    D.add_code(doc, """# 接続名の確認
$ nmcli connection show

# 固定 IP の設定（接続名が ens192 の場合）
# nmcli connection modify ens192 \\
    ipv4.method manual \\
    ipv4.addresses 192.168.10.11/24 \\
    ipv4.gateway 192.168.10.1 \\
    ipv4.dns "192.168.10.2 192.168.10.3" \\
    ipv4.dns-search example.local \\
    connection.autoconnect yes

# IPv6 を使わない場合
# nmcli connection modify ens192 ipv6.method disabled

# 反映
# nmcli connection down ens192 && nmcli connection up ens192

# 確認
$ nmcli device show ens192
$ ip -br addr""", caption="nmcli による固定 IP 設定")
    D.add_note(doc, "リモート作業中に connection down を実行すると接続が切れる。"
                    "コンソールが使えない環境では「nmcli connection up」のみを実行するか、"
                    "再起動で反映させる。", "warn")

    D.h(doc, 2, "7.3　名前解決")
    D.body(doc, "監視サーバーは多数のホストへ接続するため、名前解決の失敗が監視の失敗に直結する。"
                "DNS に依存する設計とするか、hosts ファイルで固定するかを明確に決めておく。")
    D.add_table(doc,
        ["方式", "利点", "欠点", "推奨する場面"],
        [
            ["DNS", "一元管理できる", "DNS 障害が監視全体に波及", "対象が多く動的に増減する環境"],
            ["/etc/hosts", "DNS 障害の影響を受けない", "台数が増えると保守が困難", "対象が少数で固定的な環境"],
            ["IP 直指定", "名前解決を一切行わない", "IP 変更時の追従が必要", "ネットワーク機器など IP 固定の対象"],
        ], [1.2, 2.4, 2.4, 2.4], size=8.5)
    D.add_note(doc, "Zabbix のホスト設定では、インタフェースを「IP アドレス」と「DNS 名」のどちらで"
                    "接続するか選択できる。運用方針に合わせてテンプレート的に統一しておくと、"
                    "障害切り分け時に迷わない。", "tip")

    D.h(doc, 2, "7.4　時刻同期（chrony）")
    D.body(doc, "監視サーバーと監視対象の時刻がずれると、グラフの時刻がずれ、トリガーの評価対象期間が"
                "ずれ、イベントの前後関係が狂う。時刻同期は監視基盤における必須要件である。")
    D.add_code(doc, """# chrony の導入と設定
# dnf install -y chrony
# vi /etc/chrony.conf
----------------------------------------
# 社内 NTP サーバーを指定する例
server ntp1.example.local iburst
server ntp2.example.local iburst
# 公開 NTP を使う場合
# pool ntp.nict.jp iburst

driftfile /var/lib/chrony/drift
makestep 1.0 3
rtcsync
logdir /var/log/chrony
----------------------------------------

# systemctl enable --now chronyd

# 確認（^* が付いた行が同期先）
$ chronyc sources -v
$ chronyc tracking
$ timedatectl status""", caption="chrony の設定")
    D.add_note(doc, "監視対象側でも同じ NTP サーバーを参照させる。時刻同期そのものも"
                    "監視項目に含めておくとよい（Zabbix の Linux 用公式テンプレートには"
                    "NTP 関連の項目は含まれないため、system.localtime などを用いて"
                    "監視サーバーとの差分を計算アイテムで評価する方法がある）。", "tip")

    D.h(doc, 2, "7.5　ユーザーと sudo")
    D.add_code(doc, """# 運用ユーザーの作成（インストール時に作成済みなら不要）
# useradd -m -G wheel opsadmin
# passwd opsadmin

# wheel グループに sudo 権限（RHEL 系は既定で有効）
# visudo
----------------------------------------
%wheel  ALL=(ALL)       ALL
# パスワード無しにする場合（推奨しない）
# %wheel        ALL=(ALL)       NOPASSWD: ALL
----------------------------------------

# sudo の実行ログを残す
# echo 'Defaults log_output' >> /etc/sudoers.d/99-logging
# echo 'Defaults!/usr/bin/sudoreplay !log_output' >> /etc/sudoers.d/99-logging""",
        caption="運用ユーザーと sudo")

    D.h(doc, 2, "7.6　SSH の設定")
    D.add_code(doc, """# 公開鍵の配置（クライアント側で生成した公開鍵を登録）
$ mkdir -p ~/.ssh && chmod 700 ~/.ssh
$ vi ~/.ssh/authorized_keys
$ chmod 600 ~/.ssh/authorized_keys

# サーバー側設定
# vi /etc/ssh/sshd_config.d/50-hardening.conf
----------------------------------------
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
PermitEmptyPasswords no
ClientAliveInterval 300
ClientAliveCountMax 2
MaxAuthTries 4
AllowUsers opsadmin
----------------------------------------

# 構文確認してから再起動（重要）
# sshd -t
# systemctl restart sshd""", caption="SSH ハードニング")
    D.add_note(doc, "PasswordAuthentication no を反映する前に、必ず別セッションで公開鍵ログインが"
                    "成功することを確認する。現在のセッションを閉じてからでは復旧手段がコンソールのみになる。", "warn")

    D.h(doc, 2, "7.7　ファイアウォール（firewalld）")
    D.add_code(doc, """# 状態確認
# firewall-cmd --state
# firewall-cmd --list-all

# Zabbix サーバーに必要なポートを開放
# firewall-cmd --permanent --add-service=ssh
# firewall-cmd --permanent --add-service=http
# firewall-cmd --permanent --add-service=https
# firewall-cmd --permanent --add-port=10050/tcp     # エージェント（自ホスト監視）
# firewall-cmd --permanent --add-port=10051/tcp     # サーバー（アクティブチェック受信）
# firewall-cmd --reload

# 管理画面を特定セグメントからのみ許可する例（rich rule）
# firewall-cmd --permanent --add-rich-rule=\\
  'rule family="ipv4" source address="192.168.20.0/24" service name="https" accept'
# firewall-cmd --permanent --remove-service=https
# firewall-cmd --reload""", caption="firewalld の設定")

    D.h(doc, 2, "7.8　SELinux")
    D.body(doc, "Zabbix は公式に SELinux ポリシーパッケージを提供しているため、Enforcing のまま運用できる。"
                "Permissive へ落とす対処は行わない。")
    D.add_table(doc,
        ["ディストリビューション", "パッケージ", "備考"],
        [
            ["AlmaLinux / RHEL / Rocky /\nOracle Linux / CentOS Stream 9", "zabbix-selinux-policy",
             "第9章のインストールコマンドに含める"],
            ["同 10 系", "zabbix-selinux-policy-main",
             "selinux-policy-targeted-extra と競合するため、\n併用できない［9］"],
        ], [2.6, 2.4, 3.4], size=8.5)
    D.add_code(doc, """# 拒否ログの確認
# ausearch -m avc -ts recent
# sealert -a /var/log/audit/audit.log      ※setroubleshoot-server 導入時

# 独自スクリプト等で拒否が出た場合のポリシー追加
# ausearch -c 'zabbix_server' --raw | audit2allow -M zabbix_custom
# semodule -i zabbix_custom.pp

# ブール値の確認（HTTP 経由の接続を許可する等）
# getsebool -a | grep -i zabbix
# setsebool -P httpd_can_connect_zabbix on""", caption="SELinux の確認と調整")

    D.h(doc, 2, "7.9　パッケージ管理とリポジトリ")
    D.add_code(doc, """# 全体更新（構築直後に一度実施し、再起動する）
# dnf -y update
# reboot

# EPEL（必要な場合のみ）
# dnf install -y epel-release

# 自動更新（セキュリティ更新のみ通知する設定例）
# dnf install -y dnf-automatic
# vi /etc/dnf/automatic.conf
----------------------------------------
upgrade_type = security
download_updates = yes
apply_updates = no          # 適用は手動。監視サーバーの無断再起動を避ける
emit_via = email
email_to = ops@example.local
----------------------------------------
# systemctl enable --now dnf-automatic.timer""", caption="パッケージ管理")
    D.add_note(doc, "EPEL には Zabbix の古いパッケージが含まれており、公式リポジトリと競合する。"
                    "EPEL を導入する場合は /etc/yum.repos.d/epel.repo の [epel] セクションに "
                    "excludepkgs=zabbix* を追記して除外すること（第9章に再掲）［10］。", "warn")

    D.h(doc, 2, "7.10　ログ管理")
    D.add_code(doc, """# journald の永続化とサイズ上限
# mkdir -p /var/log/journal
# vi /etc/systemd/journald.conf
----------------------------------------
[Journal]
Storage=persistent
SystemMaxUse=2G
SystemMaxFileSize=200M
MaxRetentionSec=1month
----------------------------------------
# systemctl restart systemd-journald

# logrotate（Zabbix のログは公式パッケージが設定を配置する）
$ cat /etc/logrotate.d/zabbix-server
$ cat /etc/logrotate.d/zabbix-agent2

# 確認
$ journalctl --disk-usage
$ journalctl -u zabbix-server -n 50 --no-pager""", caption="ログ管理")

    D.h(doc, 2, "7.11　カーネルパラメータとリソース制限")
    D.add_table(doc,
        ["パラメータ", "設定値の例", "目的"],
        [
            ["vm.swappiness", "10", "DB サーバーでのスワップ抑制"],
            ["vm.overcommit_memory", "2（PostgreSQL 利用時の選択肢）", "OOM Killer による DB 停止の回避。\n適用時は overcommit_ratio も併せて設計する"],
            ["net.core.somaxconn", "4096", "大量の同時接続受付"],
            ["net.ipv4.tcp_max_syn_backlog", "4096", "同上"],
            ["fs.file-max", "2097152", "ファイルディスクリプタ上限"],
            ["kernel.shmmax / shmall", "環境に応じて", "PostgreSQL の共有メモリ（近年の版では\nhuge page 設定の方が影響が大きい）"],
        ], [2.2, 2.6, 4.0], size=8.5)
    D.add_code(doc, """# vi /etc/sysctl.d/90-zabbix.conf
----------------------------------------
vm.swappiness = 10
net.core.somaxconn = 4096
net.ipv4.tcp_max_syn_backlog = 4096
fs.file-max = 2097152
----------------------------------------
# sysctl --system

# プロセスごとの上限（systemd ユニットで指定するのが確実）
# systemctl edit zabbix-server
----------------------------------------
[Service]
LimitNOFILE=65536
----------------------------------------
# systemctl daemon-reload""", caption="カーネルパラメータ")
    D.add_note(doc, "上記の値は一般的な出発点であり、公式ドキュメントが指定する値ではない。"
                    "特に vm.overcommit_memory の変更は影響範囲が広いため、"
                    "既存の社内標準がある場合はそちらに従うこと。", "warn")

    D.h(doc, 2, "7.12　OS 初期設定チェックリスト")
    D.add_table(doc,
        ["No", "確認項目", "確認コマンド／方法", "判定"],
        [
            ["1", "ホスト名が FQDN で設定されている", "hostnamectl", "□"],
            ["2", "タイムゾーンが Asia/Tokyo", "timedatectl", "□"],
            ["3", "NTP 同期が確立している", "chronyc sources -v", "□"],
            ["4", "固定 IP が設定され自動接続が有効", "nmcli connection show <name>", "□"],
            ["5", "名前解決ができる", "dig / getent hosts", "□"],
            ["6", "OS が最新に更新されている", "dnf check-update", "□"],
            ["7", "SELinux が Enforcing", "getenforce", "□"],
            ["8", "firewalld が有効で必要ポートのみ開放", "firewall-cmd --list-all", "□"],
            ["9", "SSH の rootログイン・パスワード認証が無効", "sshd -T | grep -E 'permitrootlogin|passwordauth'", "□"],
            ["10", "運用ユーザーで sudo できる", "sudo -l", "□"],
            ["11", "ディスクが設計どおり分割されている", "lsblk / df -hT", "□"],
            ["12", "journald が永続化されサイズ上限がある", "journalctl --disk-usage", "□"],
            ["13", "再起動後も全て維持される", "reboot 後に再確認", "□"],
        ], [0.6, 3.4, 3.6, 0.7], size=8.5, align_center_cols=(0, 3))

    # ============================================================ 第8章
    D.h(doc, 1, "第8章　データベースの構築", page_break=True)

    D.h(doc, 2, "8.1　データベース製品の選択")
    D.body(doc, "Zabbix はデータベースの種類によって機能差がほとんど無いが、運用面では違いがある。"
                "本書は PostgreSQL を主として記述する。")
    D.add_table(doc,
        ["製品", "採用理由になりやすい点", "留意点"],
        [
            ["PostgreSQL", "TimescaleDB 拡張によるヒストリ圧縮と\nパーティション自動管理が使える。\nVACUUM の挙動が理解しやすい",
             "TimescaleDB の圧縮機能は Timescale ライセンスであり\nApache 2.0 版では使えない［11］"],
            ["MySQL / MariaDB", "社内に運用ノウハウがある場合が多い",
             "パーティション管理を自前で行う必要がある。\nスキーマ投入時に log_bin_trust_function_creators の\n一時変更が必要［12］"],
        ], [1.4, 3.6, 3.8], size=8)

    D.h(doc, 2, "8.2　PostgreSQL 16 の導入（AlmaLinux 9）")
    D.add_code(doc, """# 方式A：OS の AppStream モジュールを使う
# dnf module list postgresql
# dnf module enable -y postgresql:16
# dnf install -y postgresql-server postgresql-contrib

# 方式B：PostgreSQL 公式リポジトリ（PGDG）を使う
#        ※より新しいマイナーバージョンを追従したい場合
# dnf install -y https://download.postgresql.org/pub/repos/yum/reporpms/\\
EL-9-x86_64/pgdg-redhat-repo-latest.noarch.rpm
# dnf -qy module disable postgresql
# dnf install -y postgresql16-server postgresql16-contrib""",
        caption="PostgreSQL の導入")
    D.add_note(doc, "方式A と方式B ではデータディレクトリとサービス名が異なる（方式A は "
                    "/var/lib/pgsql/data と postgresql、方式B は /var/lib/pgsql/16/data と "
                    "postgresql-16）。以降の手順は方式A を前提に記載する。", "note")

    D.h(doc, 2, "8.3　初期化と起動")
    D.add_code(doc, """# データディレクトリの初期化（文字コードは UTF-8）
# postgresql-setup --initdb

# ※ 文字コードを明示する場合
# su - postgres -c "/usr/bin/initdb -D /var/lib/pgsql/data \\
    --encoding=UTF8 --locale=C --lc-messages=C"

# 起動と自動起動
# systemctl enable --now postgresql
# systemctl status postgresql

# 確認
# su - postgres -c "psql -c 'SELECT version();'"
# su - postgres -c "psql -l" """, caption="初期化")

    D.h(doc, 2, "8.4　postgresql.conf の設定")
    D.add_table(doc,
        ["パラメータ", "既定値", "設定値の目安（メモリ 16GB の場合）", "意味"],
        [
            ["listen_addresses", "localhost", "localhost（同居時）／'*'（分離時）", "接続受付アドレス"],
            ["max_connections", "100", "200", "最大同時接続数。Zabbix サーバーの\nDB 接続数＋フロントエンド分"],
            ["shared_buffers", "128MB", "4GB（物理メモリの 25%）", "共有バッファ"],
            ["effective_cache_size", "4GB", "12GB（物理メモリの 75%）", "OS キャッシュを含む想定キャッシュ量"],
            ["work_mem", "4MB", "16MB", "ソート・ハッシュ用作業領域。\n大規模環境では調整が必要［3］"],
            ["maintenance_work_mem", "64MB", "1GB", "VACUUM／索引作成用"],
            ["wal_buffers", "-1（自動）", "16MB", "WAL バッファ"],
            ["checkpoint_completion_target", "0.9", "0.9", "チェックポイント分散"],
            ["max_wal_size", "1GB", "8GB", "チェックポイント間隔に影響"],
            ["random_page_cost", "4.0", "1.1（SSD の場合）", "ランダムアクセスのコスト見積り"],
            ["effective_io_concurrency", "1", "200（SSD の場合）", "同時 I/O 数"],
            ["autovacuum", "on", "on", "無効にしてはならない"],
            ["log_min_duration_statement", "-1", "1000", "1 秒以上のクエリを記録"],
            ["timezone", "環境依存", "Asia/Tokyo", "ログの時刻表示"],
        ], [2.6, 1.2, 2.6, 2.6], size=8,
        caption="表8-1　postgresql.conf の主要パラメータ")
    D.add_note(doc, "上表の「設定値の目安」は一般的なチューニング指針であり、Zabbix 公式が"
                    "指定している値ではない。実際の値は監視規模・ディスク性能・同居プロセスの"
                    "有無によって変わるため、稼働後に pg_stat_statements などで検証すること。", "warn")

    D.h(doc, 2, "8.5　pg_hba.conf と接続制御")
    D.add_code(doc, """# vi /var/lib/pgsql/data/pg_hba.conf
----------------------------------------
# TYPE  DATABASE  USER    ADDRESS            METHOD
local   all       postgres                   peer
local   zabbix    zabbix                     scram-sha-256
host    zabbix    zabbix  127.0.0.1/32       scram-sha-256
host    zabbix    zabbix  ::1/128            scram-sha-256
# DB を分離する場合のみ（監視サーバーの IP を限定して許可）
# host  zabbix    zabbix  192.168.10.11/32   scram-sha-256
----------------------------------------

# パスワード暗号化方式
# vi /var/lib/pgsql/data/postgresql.conf
password_encryption = scram-sha-256

# 反映
# systemctl reload postgresql""", caption="接続制御")

    D.h(doc, 2, "8.6　Zabbix 用ロールとデータベースの作成")
    D.body(doc, "以下は Zabbix 公式ダウンロードページに記載された手順である［10］。")
    D.add_code(doc, """# ロール（ユーザー）の作成。パスワードを対話入力する
# sudo -u postgres createuser --pwprompt zabbix

# データベースの作成（所有者を zabbix にする）
# sudo -u postgres createdb -O zabbix zabbix

# 初期スキーマとデータの投入（数分かかる）
# zcat /usr/share/zabbix-sql-scripts/postgresql/server.sql.gz | sudo -u zabbix psql zabbix""",
        caption="DB 作成（PostgreSQL）")
    D.add_note(doc, "スキーマ投入は zabbix-sql-scripts パッケージの導入後（第9章 b の後）に実行する。"
                    "本章で先に DB とロールを作っておき、パッケージ導入後にスキーマを投入する順番になる。", "note")

    D.h(doc, 2, "8.7　MySQL / MariaDB の場合")
    D.add_code(doc, """# データベースとユーザーの作成
# mysql -uroot -p
mysql> create database zabbix character set utf8mb4 collate utf8mb4_bin;
mysql> create user zabbix@localhost identified by '<パスワード>';
mysql> grant all privileges on zabbix.* to zabbix@localhost;
mysql> set global log_bin_trust_function_creators = 1;
mysql> quit;

# スキーマ投入
# zcat /usr/share/zabbix-sql-scripts/mysql/server.sql.gz | \\
    mysql --default-character-set=utf8mb4 -uzabbix -p zabbix

# 投入後は必ず元に戻す
# mysql -uroot -p
mysql> set global log_bin_trust_function_creators = 0;
mysql> quit;""", caption="DB 作成（MySQL / MariaDB）［12］")
    D.add_table(doc,
        ["パラメータ", "設定値の目安", "意味"],
        [
            ["innodb_buffer_pool_size", "物理メモリの 50〜70%", "最重要。バッファプール"],
            ["innodb_buffer_pool_instances", "8", "バッファプールの分割数"],
            ["innodb_log_file_size", "1〜2GB", "REDO ログサイズ"],
            ["innodb_flush_log_at_trx_commit", "2（性能重視）／1（耐久性重視）", "コミット時のフラッシュ方針"],
            ["innodb_flush_method", "O_DIRECT", "二重キャッシュの回避"],
            ["innodb_file_per_table", "ON", "テーブルごとのファイル分離"],
            ["max_connections", "300", "同時接続数"],
            ["character_set_server", "utf8mb4", "文字コード"],
        ], [2.8, 2.8, 2.6], size=8.5, caption="表8-2　MySQL の主要パラメータ（一般的な目安）")

    D.h(doc, 2, "8.8　TimescaleDB（任意）")
    D.body(doc, "TimescaleDB は PostgreSQL の拡張で、ヒストリ／トレンドのテーブルを時系列用の"
                "ハイパーテーブルに変換し、古いデータの自動圧縮とパーティション単位の削除を行う。"
                "ヒストリ削除の負荷が下がり、ディスク使用量も削減できる。")
    D.add_code(doc, """# 前提：PostgreSQL は公式リポジトリから導入されていること［11］

# 拡張の有効化
# echo "CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;" | sudo -u postgres psql zabbix

# Zabbix 用スキーマの適用
# cat /usr/share/zabbix-sql-scripts/postgresql/timescaledb/schema.sql | \\
    sudo -u zabbix psql zabbix

# 適用後、Zabbix サーバーを再起動
# systemctl restart zabbix-server""", caption="TimescaleDB の適用［11］")
    D.add_table(doc,
        ["項目", "既定", "説明"],
        [
            ["アイテムのヒストリ保持期間の上書き", "有効", "スクリプト適用時に自動で有効化される"],
            ["アイテムのトレンド保持期間の上書き", "有効", "同上"],
            ["圧縮", "有効", "変更は HousekeepingFrequency の 2 倍の時間内に反映される"],
            ["圧縮対象", "7 日より古いレコード", "7 日未満には設定できない。この値より古い\n遅延データは破棄される"],
        ], [2.6, 1.4, 4.2], size=8.5, caption="表8-3　TimescaleDB 関連設定（［管理］→［ハウスキーピング］）［11］")
    D.add_note(doc, "圧縮済みチャンクは変更できない（INSERT / UPDATE / DELETE 不可、スキーマ変更不可）。"
                    "また既存環境への移行は Zabbix サーバーとフロントエンドを停止して行う必要があり、"
                    "データ量によっては長時間の停止を伴う［11］。新規構築時に適用するのが望ましい。", "warn")

    D.h(doc, 2, "8.9　データベースのバックアップ設計")
    D.add_table(doc,
        ["方式", "内容", "利点", "欠点"],
        [
            ["論理バックアップ\n(pg_dump)", "SQL / カスタム形式でダンプ", "移植性が高い。\n部分リストアが可能", "DB が大きいと時間がかかる"],
            ["物理バックアップ\n(pg_basebackup)", "データディレクトリごと取得", "大規模でも高速", "同一メジャーバージョンへの\nリストアに限られる"],
            ["PITR", "基準バックアップ＋WAL アーカイブ", "任意時点へ復旧できる", "WAL 保管領域と運用設計が必要"],
            ["ストレージスナップショット", "仮想基盤／ストレージ機能", "短時間で取得できる", "整合性確保の作業が別途必要"],
        ], [1.8, 2.4, 2.2, 2.4], size=8)
    D.add_code(doc, """# 設定情報のみを短時間で取る（ヒストリを除外）
# sudo -u postgres pg_dump -Fc \\
    --exclude-table-data='history*' \\
    --exclude-table-data='trends*' \\
    zabbix > /backup/zabbix_conf_$(date +%Y%m%d).dump

# 全体を取る
# sudo -u postgres pg_dump -Fc zabbix > /backup/zabbix_full_$(date +%Y%m%d).dump

# リストア
# sudo -u postgres pg_restore -d zabbix -c /backup/zabbix_full_20260922.dump""",
        caption="pg_dump によるバックアップ")
    D.add_note(doc, "ヒストリを含む全体バックアップは容量・所要時間とも大きい。"
                    "「設定情報は毎日、ヒストリを含む全体は週次」のように分けるのが実務的である。"
                    "リストア手順は第20章で扱う。", "tip")
