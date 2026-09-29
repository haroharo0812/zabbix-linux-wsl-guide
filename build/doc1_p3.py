# -*- coding: utf-8 -*-
"""本編 第15章〜第22章＋付録"""
import docxlib as D
from doc1_p2 import SRV, PRX, _row


def build(doc):
    # ============================================================ 第15章
    D.h(doc, 1, "第15章　障害通知の設計", page_break=True)

    D.h(doc, 2, "15.1　アクションの仕組み")
    D.body(doc, "Zabbix は、イベントが発生すると「アクション」を評価し、条件に合致すれば"
                "「実行内容」を実施する。通知はこの仕組みの上に成り立っている。")
    D.numbered(doc, [
        ("イベント発生：", "トリガーが障害状態になる、ディスカバリで新規ホストが見つかる等。"),
        ("アクション条件の評価：", "ホストグループ、テンプレート、トリガー名、深刻度、タグ、"
                             "メンテナンス期間中かどうか等で絞り込む。"),
        ("実行内容（Operations）：", "メディアタイプを使った通知送信、リモートコマンド実行、"
                                "ホストの追加・削除、テンプレートのリンク等。"),
        ("エスカレーション：", "実行内容にステップ番号と間隔を設定することで、"
                          "一定時間解決しない場合に上位者へ通知を広げる。"),
        ("復旧時の実行内容（Recovery operations）：", "障害が解決したときの通知。"),
        ("更新時の実行内容（Update operations）：", "運用者が障害にコメントや深刻度変更を行ったときの通知。"),
    ])

    D.h(doc, 2, "15.2　メディアタイプ")
    D.add_table(doc,
        ["メディアタイプ", "内容", "設定に必要なもの"],
        [
            ["メール", "SMTP でメールを送信", "SMTP サーバー、ポート、認証情報、送信元アドレス"],
            ["Webhook", "JavaScript で任意の HTTP リクエストを送る", "接続先 URL、トークン等。標準で多数の\n連携用 Webhook が同梱されている"],
            ["スクリプト", "サーバー上のスクリプトを実行", "AlertScriptsPath 配下にスクリプトを配置"],
            ["SMS", "シリアル接続の GSM モデム", "モデムとデバイスファイル"],
        ], [1.5, 3.2, 3.5], size=8.5)
    D.body(doc, "同梱の Webhook には、Microsoft Teams、Slack、PagerDuty、Opsgenie、ServiceNow、"
                "Jira、Redmine、Telegram、LINE、Discord、Mattermost、Zendesk などがある"
                "（バージョンにより増減するため、実機の［アラート］→［メディアタイプ］で確認すること）。")

    D.h(doc, 2, "15.3　メール通知の設定手順")
    D.numbered(doc, [
        ("メディアタイプの設定：", "［アラート］→［メディアタイプ］→［Email］を開き、"
                             "SMTP サーバー、SMTP ヘルパー、送信元メールアドレス、"
                             "接続方式（なし／STARTTLS／SSL/TLS）、認証を設定する。"),
        ("テストの実行：", "画面右の［テスト］から実際に送信し、届くことを確認する。"),
        ("ユーザーへのメディア割り当て：", "［ユーザー］→ 対象ユーザー →［メディア］タブで、"
                                 "宛先アドレス、通知する時間帯、通知する深刻度を設定する。"),
        ("アクションの作成：", "［アラート］→［アクション］→［トリガーアクション］で"
                         "条件と実行内容を設定する。"),
        ("疎通確認：", "検証用トリガーを意図的に発生させ、通知が届くことと文面を確認する。"),
    ])
    D.add_table(doc,
        ["設定項目", "設定例", "備考"],
        [
            ["SMTP サーバー", "smtp.example.local", "社内リレーサーバー"],
            ["SMTP サーバーポート", "25 / 587", "STARTTLS を使うなら 587"],
            ["SMTP ヘルパー", "zbx-srv01.example.local", "HELO/EHLO で名乗る名前"],
            ["送信元メールアドレス", "zabbix@example.local", "受信側でフィルタしやすい固定アドレス"],
            ["接続のセキュリティ", "STARTTLS", "社内リレーの設定に合わせる"],
            ["認証", "ユーザー名とパスワード", "リレーが認証不要なら「なし」"],
            ["メッセージ形式", "HTML または プレーンテキスト", "携帯転送を考慮するならプレーンテキスト"],
            ["同時セッション数", "1", "大量通知時は増やせるが、\nリレー側の制限に注意"],
        ], [2.2, 2.6, 3.4], size=8.5)
    D.add_note(doc, "通知が届かない場合の切り分けは「①メディアタイプのテスト送信 → "
                    "②ユーザーのメディア設定（時間帯・深刻度）→ ③アクションの条件 → "
                    "④［レポート］→［アクションログ］でエラー内容を確認」の順で行う。", "tip")

    D.h(doc, 2, "15.4　チャット連携（Webhook）")
    D.add_table(doc,
        ["手順", "Microsoft Teams の場合", "Slack の場合"],
        [
            ["1. 受信側の準備", "対象チャネルで Workflows（Power Automate）の\n"
                          "「Webhook 要求受信時にチャネルに投稿する」\nテンプレートから URL を発行する",
             "Slack App を作成し Incoming Webhook URL を\n発行する、または Bot トークンを取得する"],
            ["2. メディアタイプの設定", "［アラート］→［メディアタイプ］→\n"
                              "［MS Teams Workflow］等を有効化し、\nパラメータに URL を設定",
             "［Slack］を有効化し、\nBot トークンまたは Webhook URL を設定"],
            ["3. ユーザーへの割り当て", "宛先にチャネル識別子を設定", "宛先にチャネル名（#alerts 等）を設定"],
            ["4. テスト", "メディアタイプのテスト送信で投稿を確認", "同左"],
        ], [1.8, 3.4, 3.0], size=8)
    D.add_note(doc, "Microsoft Teams の Incoming Webhook（Office 365 コネクタ）は Microsoft により"
                    "提供終了が案内されている。Teams 連携を新規に構成する場合は、"
                    "現時点で利用可能な方式（Power Automate のワークフロー等）を"
                    "Microsoft の最新の案内で確認したうえで選定すること。"
                    "本書ではこの点について実機検証を行っていない。", "warn")

    D.h(doc, 2, "15.5　エスカレーション設計")
    D.add_table(doc,
        ["ステップ", "経過時間", "通知先", "内容"],
        [
            ["1", "即時", "当番担当者（チャット＋メール）", "障害発生の一次通知"],
            ["2〜3", "10 分後、20 分後", "当番担当者（再送）", "未対応の場合の再通知"],
            ["4", "30 分後", "担当チーム全員", "対応者が捕まらない場合の拡大"],
            ["5", "60 分後", "運用責任者", "エスカレーション"],
            ["復旧時", "－", "ステップ 1〜5 で通知した全員", "復旧通知"],
        ], [1.0, 1.4, 2.6, 3.2], size=8.5, align_center_cols=(0,))
    D.add_table(doc,
        ["設定項目", "内容", "注意"],
        [
            ["デフォルトの実行間隔", "エスカレーションの 1 ステップあたりの時間", "既定 1h。短すぎると通知過多になる"],
            ["ステップ", "開始ステップ〜終了ステップ", "0 を指定すると無限に繰り返す"],
            ["条件", "「イベントが未確認の場合のみ」等", "確認（Acknowledge）したら再送を止める"],
            ["一時停止", "メンテナンス期間中はエスカレーションを一時停止", "既定で有効"],
        ], [2.0, 3.4, 2.8], size=8.5)

    D.h(doc, 2, "15.6　通知文面とマクロ")
    D.add_code(doc, """件名：
[{EVENT.SEVERITY}] {HOST.NAME} : {EVENT.NAME}

本文：
■ 発生日時 : {EVENT.DATE} {EVENT.TIME}
■ ホスト   : {HOST.NAME} ({HOST.IP})
■ 事象     : {EVENT.NAME}
■ 深刻度   : {EVENT.SEVERITY}
■ 状態     : {EVENT.STATUS}
■ 現在値   : {ITEM.NAME1} = {ITEM.LASTVALUE1}
■ イベントID: {EVENT.ID}
■ タグ     : {EVENT.TAGS}

詳細 : {$ZABBIX.URL}/tr_events.php?triggerid={TRIGGER.ID}&eventid={EVENT.ID}

--- 復旧通知 ---
件名：
[復旧] {HOST.NAME} : {EVENT.NAME}
本文：
■ 発生日時 : {EVENT.DATE} {EVENT.TIME}
■ 復旧日時 : {EVENT.RECOVERY.DATE} {EVENT.RECOVERY.TIME}
■ 継続時間 : {EVENT.DURATION}""", caption="通知テンプレートの例")
    D.add_table(doc,
        ["マクロ", "内容"],
        [
            ["{HOST.NAME} / {HOST.IP} / {HOST.DNS}", "ホスト名、IP、DNS 名"],
            ["{EVENT.NAME} / {EVENT.ID}", "イベント名（トリガー名）、イベント ID"],
            ["{EVENT.SEVERITY} / {EVENT.STATUS}", "深刻度、状態（障害／解決）"],
            ["{EVENT.DATE} / {EVENT.TIME} / {EVENT.DURATION}", "発生日、発生時刻、継続時間"],
            ["{EVENT.TAGS} / {EVENT.TAGSJSON}", "イベントのタグ"],
            ["{ITEM.NAME1} / {ITEM.LASTVALUE1} / {ITEM.VALUE1}", "1 番目のアイテム名、最新値、発生時の値"],
            ["{TRIGGER.ID} / {TRIGGER.DESCRIPTION}", "トリガー ID、トリガーの説明文"],
            ["{EVENT.UPDATE.MESSAGE}", "運用者が入力したコメント"],
            ["{$MACRO}", "ユーザーマクロ（グローバル／テンプレート／ホスト）"],
        ], [3.6, 4.6], size=8.5, mono_cols=(0,))
    D.add_note(doc, "トリガーの「説明」欄に一次対応手順を書いておき、通知文面に "
                    "{TRIGGER.DESCRIPTION} を含めると、通知を受けた担当者が"
                    "画面を開かずに初動を取れる。", "tip")

    D.h(doc, 2, "15.7　通知過多を防ぐ設計")
    D.add_table(doc,
        ["手段", "内容", "適用場面"],
        [
            ["トリガー依存関係", "上位障害時に配下の通知を抑止", "ネットワーク機器配下のサーバー群"],
            ["メンテナンス期間", "計画停止中の通知を抑止", "パッチ適用、リリース作業"],
            ["条件式の期間指定", "avg(...,5m) のように一定時間の継続を条件にする", "瞬間的なスパイクの除外"],
            ["回復条件式の分離", "障害判定と復旧判定の閾値を変える（ヒステリシス）", "閾値付近での振動（フラッピング）"],
            ["イベント相関", "特定タグの障害を 1 件にまとめる", "同一原因で多数のトリガーが立つ場合"],
            ["深刻度による絞り込み", "ユーザーのメディア設定で通知する深刻度を限定", "夜間は致命的のみ通知する等"],
            ["時間帯指定", "ユーザーのメディア設定で通知時間帯を限定", "日中のみ担当するチーム"],
            ["前処理のスロットリング", "変化が無い値を破棄", "値の保存自体を減らす"],
        ], [1.8, 3.6, 2.8], size=8)
    D.add_note(doc, "通知が多すぎる監視基盤は、結果として誰も通知を見なくなる。"
                    "運用開始後 1 か月は「通知件数」と「そのうち実際に対応が必要だった件数」を"
                    "集計し、対応不要の通知を出したトリガーを順に是正していく作業が必要である。", "warn")

    # ============================================================ 第16章
    D.h(doc, 1, "第16章　可視化とレポート", page_break=True)

    D.h(doc, 2, "16.1　ダッシュボード")
    D.add_table(doc,
        ["ウィジェット", "用途", "備考"],
        [
            ["問題（Problems）", "現在発生中の障害一覧", "最も基本。深刻度・タグで絞る"],
            ["問題のホスト", "ホストグループ別の障害件数", "全体状況の俯瞰"],
            ["トリガーの概要", "トリガー状態のマトリクス表示", ""],
            ["グラフ（Graph）", "複数アイテムの時系列グラフ", "データセット単位で系列を指定できる"],
            ["Top hosts", "指定した指標の上位ホスト一覧", "CPU 使用率の高い順など"],
            ["ゲージ（Gauge）", "単一値をメーター表示", "Zabbix 7.0 の新ウィジェット［4］"],
            ["円グラフ（Pie chart）", "構成比の表示", "同上［4］"],
            ["ハニカム（Honeycomb）", "多数ホストの状態を一覧表示", "同上［4］"],
            ["Top triggers", "発生回数の多いトリガー", "同上［4］。是正対象の抽出に使える"],
            ["ホストナビゲータ／\nアイテムナビゲータ", "他ウィジェットと連動した絞り込み", "同上［4］"],
            ["地図（Map）", "ネットワーク構成図上に状態を表示", "拠点構成の可視化"],
            ["データ概要", "アイテム値の一覧表示", ""],
            ["時計／URL／テキスト", "補助表示", "URL は外部ページの埋め込み"],
        ], [2.2, 3.2, 2.8], size=8)
    D.add_table(doc,
        ["ダッシュボード", "対象", "主な内容"],
        [
            ["全体俯瞰", "運用全員", "障害一覧、ホストグループ別状況、Top triggers"],
            ["インフラ", "基盤担当", "CPU／メモリ／ディスク／ネットワークの上位ホスト"],
            ["業務システム別", "システム担当", "該当システムのホスト・応答時間・エラー数"],
            ["Zabbix 自身", "監視基盤管理者", "内部プロセスのビジー率、キャッシュ使用率、\nキュー、NVPS（第20章）"],
        ], [1.8, 1.6, 4.8], size=8.5)

    D.h(doc, 2, "16.2　グラフとデータ表示")
    D.bullets(doc, [
        ("アドホックグラフ：", "［監視データ］→［最新データ］で複数アイテムを選び「表示グラフ」で即席表示できる。"
                        "定義を作らずに済むため、障害調査時に有用。"),
        ("カスタムグラフ：", "テンプレート／ホストに定義として保存するグラフ。複数系列の重ね合わせ、"
                       "積み上げ、Y 軸の固定などができる。"),
        ("SVG グラフ（ダッシュボード用）：", "データセット単位でホスト・アイテムをパターン指定できるため、"
                                 "ホストが増えても自動的にグラフに反映される。"),
        ("集約グラフ：", "ホストグループ全体の合計・平均を表示したい場合は、"
                    "計算アイテムまたは集約関数を使って別アイテムを作る。"),
    ])

    D.h(doc, 2, "16.3　マップ")
    D.body(doc, "マップは背景画像の上にホスト・ホストグループ・トリガー・他マップへのリンクを配置し、"
                "状態に応じて色を変える機能である。拠点図やネットワーク構成図に障害状態を重ねる用途で使う。"
                "要素数が多いと保守が負担になるため、階層化（全国図 → 拠点図 → ラック図）して作る。")

    D.h(doc, 2, "16.4　SLA")
    D.add_table(doc,
        ["概念", "内容"],
        [
            ["サービス", "監視対象を業務サービスの単位で階層化したもの\n（［サービス］→［サービス］で定義）"],
            ["問題タグ", "どのトリガーをそのサービスの障害と見なすかをタグで指定"],
            ["ステータス計算ルール", "子サービスのうち何件が異常なら親を異常とするか"],
            ["SLA", "対象サービス、SLO（目標稼働率）、稼働時間帯（サービス時間）、\n除外期間（計画停止）を定義"],
            ["レポート", "［サービス］→［SLA］で期間別の達成状況を確認できる"],
        ], [2.0, 6.2], size=8.5)

    D.h(doc, 2, "16.5　定期レポート（PDF）")
    D.add_code(doc, """# Web サービスの導入
# dnf install -y zabbix-web-service

# Chromium（または Google Chrome）が必要
# dnf install -y chromium

# vi /etc/zabbix/zabbix_web_service.conf
----------------------------------------
ListenPort=10053
AllowedIP=127.0.0.1,::1
----------------------------------------
# systemctl enable --now zabbix-web-service

# サーバー側の設定
# vi /etc/zabbix/zabbix_server.conf
----------------------------------------
WebServiceURL=http://localhost:10053/report
StartReportWriters=2
----------------------------------------
# systemctl restart zabbix-server

# フロントエンド側
#  ［管理］→［一般設定］→［その他］で
#   「レポート生成に使用するフロントエンドURL」を設定
#  ［レポート］→［定期レポート］でレポートを作成""", caption="定期レポートの構成")
    D.add_note(doc, "StartReportWriters の既定値は 0 であり、そのままでは定期レポートは生成されない［14］。"
                    "本書ではこの機能の実機検証を行っていないため、導入時は公式ドキュメントの"
                    "該当ページを併せて確認すること。", "warn")

    # ============================================================ 第17章
    D.h(doc, 1, "第17章　自動化", page_break=True)

    D.h(doc, 2, "17.1　ネットワークディスカバリ")
    D.add_table(doc,
        ["設定項目", "内容", "設定例"],
        [
            ["IP レンジ", "探索対象のアドレス範囲", "192.168.10.1-254"],
            ["更新間隔", "探索の実行間隔", "1h"],
            ["チェック", "何をもって「見つかった」とするか", "Zabbix エージェント（system.uname）、\nICMP ping、SNMP OID"],
            ["デバイスの一意性条件", "同一機器と判定する基準", "IP アドレス、または取得値"],
            ["ホスト名／表示名の元", "ホスト名に使う値", "DNS 名、または取得値"],
        ], [1.8, 2.8, 3.6], size=8.5)
    D.body(doc, "ディスカバリで検出したホストを実際に登録するには、［アラート］→［アクション］→"
                "［ディスカバリアクション］で「ホストの追加」「ホストグループへの追加」"
                "「テンプレートのリンク」を設定する。")
    D.add_note(doc, "ネットワークディスカバリは、意図しない機器（他部署の端末、検証機）まで"
                    "監視対象に登録してしまうことがある。IP レンジを限定し、"
                    "条件に「取得値が特定の文字列を含む」を加えて絞り込むこと。", "warn")

    D.h(doc, 2, "17.2　アクティブエージェントの自動登録")
    D.body(doc, "エージェント側に ServerActive と Hostname（必要なら HostMetadata）を設定しておくと、"
                "エージェントが初めてサーバーへ接続した時点で自動登録イベントが発生する。"
                "これを［アラート］→［アクション］→［自動登録アクション］で拾って、"
                "ホスト登録とテンプレート適用を自動化できる。")
    D.add_code(doc, """# エージェント側
# vi /etc/zabbix/zabbix_agent2.conf
----------------------------------------
ServerActive=192.168.10.11
Hostname=web05.example.local
HostMetadata=linux:prod:web
# または動的に取得する場合
# HostMetadataItem=system.uname
----------------------------------------
# systemctl restart zabbix-agent2""", caption="自動登録の準備")
    D.add_table(doc,
        ["アクション条件", "実行内容"],
        [
            ["ホストメタデータ に linux を含む", "ホストの追加、ホストグループ「Linux servers」へ追加、\nテンプレート「Linux by Zabbix agent」をリンク"],
            ["ホストメタデータ に windows を含む", "ホストの追加、ホストグループ「Windows servers」へ追加、\nテンプレート「Windows by Zabbix agent」をリンク"],
            ["ホストメタデータ に prod を含む", "ホストタグ env=prod を付与"],
        ], [3.0, 5.2], size=8.5)
    D.add_note(doc, "自動登録は便利だが、サーバー側で誰でもホストを登録できる状態にもなる。"
                    "PSK 暗号化を必須にする（［管理］→［一般設定］→［自動登録］で"
                    "「暗号化されたPSK」のみ許可する）ことで、想定外のホストの登録を防げる。", "tip")

    D.h(doc, 2, "17.3　ローレベルディスカバリ（LLD）")
    D.add_table(doc,
        ["構成要素", "内容"],
        [
            ["ディスカバリルール", "対象一覧を返すアイテム（例：vfs.fs.discovery はマウント済み\nファイルシステムの一覧を JSON で返す）"],
            ["LLD マクロ", "一覧の各要素を表す変数（例：{#FSNAME}、{#IFNAME}、{#SNMPINDEX}）"],
            ["フィルタ", "正規表現で対象を絞り込む（例：{#FSTYPE} が xfs|ext4 のものだけ）"],
            ["上書き（Override）", "特定の条件に一致する要素だけ、更新間隔や閾値を変える"],
            ["アイテムのプロトタイプ", "各要素に対して生成されるアイテムの雛形"],
            ["トリガーのプロトタイプ", "各要素に対して生成されるトリガーの雛形"],
            ["消失したリソースの保持期間", "検出されなくなった要素を何日で削除するか（既定 30 日）"],
        ], [2.4, 5.8], size=8.5)
    D.body(doc, "標準で用意されている主な LLD には、ファイルシステム、ネットワークインタフェース、"
                "CPU コア、SNMP インタフェース、Windows サービス、Docker コンテナなどがある。")

    D.h(doc, 2, "17.4　API による自動化")
    D.body(doc, "Zabbix は JSON-RPC 2.0 形式の API を提供しており、フロントエンドでできる操作の"
                "ほぼ全てを自動化できる。エンドポイントは http://<サーバー>/api_jsonrpc.php である。")
    D.add_code(doc, """# 1. API トークンの発行（推奨）
#   ［ユーザー］→［APIトークン］で作成。トークン文字列は作成時にしか表示されない

# 2. 呼び出し例：API バージョンの確認（認証不要）
curl -s -X POST -H 'Content-Type: application/json-rpc' \\
  -d '{"jsonrpc":"2.0","method":"apiinfo.version","params":{},"id":1}' \\
  http://zbx-srv01.example.local/api_jsonrpc.php

# 3. ホスト一覧の取得
curl -s -X POST -H 'Content-Type: application/json-rpc' \\
  -H 'Authorization: Bearer <APIトークン>' \\
  -d '{
    "jsonrpc":"2.0",
    "method":"host.get",
    "params":{"output":["hostid","host","status"],
              "selectInterfaces":["ip","port"]},
    "id":2
  }' http://zbx-srv01.example.local/api_jsonrpc.php

# 4. ホストの登録
#   method: host.create
#   params: host, groups, interfaces, templates, tags, macros""",
        caption="API 呼び出し例")
    D.add_table(doc,
        ["メソッド", "用途"],
        [
            ["host.create / host.update / host.delete", "ホストの登録・変更・削除"],
            ["hostgroup.get / hostgroup.create", "ホストグループ操作"],
            ["template.get / host.massadd", "テンプレートの適用"],
            ["item.get / item.create", "アイテム操作"],
            ["trigger.get / trigger.update", "トリガー操作"],
            ["maintenance.create", "メンテナンス期間の登録（リリース作業の自動化に有用）"],
            ["problem.get / event.acknowledge", "障害の取得と確認操作"],
            ["history.get / trend.get", "実績値の取り出し（外部レポート作成）"],
            ["configuration.export / configuration.import", "設定のエクスポート・インポート"],
            ["user.login / user.logout", "旧来のセッション認証（API トークンの利用を推奨）"],
        ], [3.2, 5.0], size=8.5, mono_cols=(0,))
    D.add_note(doc, "API 用のアカウントは専用ユーザーとして作り、ロールで「APIのみ許可」"
                    "「フロントエンドへのアクセス禁止」に設定する。"
                    "またトークンには有効期限を設定し、失効管理を運用手順に含める。", "tip")

    D.h(doc, 2, "17.5　設定のコード化")
    D.add_code(doc, """# テンプレートのエクスポート（API）
{"jsonrpc":"2.0","method":"configuration.export",
 "params":{"options":{"templates":["10001"]},"format":"yaml"},"id":1}

# 画面からのエクスポート
#  ［データ収集］→［テンプレート］→ 対象を選択 →［エクスポート］
#   形式：YAML / XML / JSON

# インポート
#  ［データ収集］→［テンプレート］→［インポート］
#   「既存を更新」「新規を作成」「不足分を削除」のチェックで
#   取り込み方法を制御する""", caption="設定のエクスポート／インポート")
    D.body(doc, "エクスポートした YAML を Git で管理すると、監視設定の変更履歴を追跡できる。"
                "ただし ID やタイムスタンプが差分に現れやすいため、"
                "差分を見やすくするには対象を絞ってエクスポートするのがよい。")

    # ============================================================ 第18章
    D.h(doc, 1, "第18章　分散監視と冗長化", page_break=True)

    D.h(doc, 2, "18.1　Zabbix プロキシ")
    D.add_table(doc,
        ["用途", "内容"],
        [
            ["拠点分散", "拠点ごとにプロキシを置き、WAN を越える通信をプロキシ〜サーバー間に集約する"],
            ["NAT / ファイアウォール越え", "対象へはプロキシから接続し、プロキシからサーバーへ 1 本だけ通す"],
            ["サーバー負荷の分散", "収集と前処理をプロキシ側で行い、サーバーの負荷を下げる"],
            ["通信断への耐性", "サーバーと通信できない間、プロキシがデータを蓄積する"],
        ], [2.2, 6.0], size=8.5)
    D.add_table(doc,
        ["モード", "接続の向き", "特徴"],
        [
            ["アクティブプロキシ（既定）", "プロキシ → サーバー", "プロキシ側から接続するため、\nサーバー側の FW 設定が単純"],
            ["パッシブプロキシ", "サーバー → プロキシ", "サーバーからしか接続できない\nネットワーク構成の場合に使う"],
        ], [2.2, 2.0, 4.0], size=8.5)

    D.h(doc, 2, "18.2　プロキシの構築手順")
    D.add_code(doc, """# リポジトリ導入後（第9章 (a) と同じ）
# dnf install zabbix-proxy-mysql zabbix-sql-scripts zabbix-selinux-policy

# データベースの作成
# mysql -uroot -p
mysql> create database zabbix_proxy character set utf8mb4 collate utf8mb4_bin;
mysql> create user zabbix@localhost identified by '<パスワード>';
mysql> grant all privileges on zabbix_proxy.* to zabbix@localhost;
mysql> set global log_bin_trust_function_creators = 1;
mysql> quit;

# cat /usr/share/zabbix-sql-scripts/mysql/proxy.sql | \\
    mysql --default-character-set=utf8mb4 -uzabbix -p zabbix_proxy

# mysql -uroot -p
mysql> set global log_bin_trust_function_creators = 0;
mysql> quit;

# 設定
# vi /etc/zabbix/zabbix_proxy.conf
----------------------------------------
ProxyMode=0                        # 0=アクティブ / 1=パッシブ
Server=192.168.10.11               # Zabbix サーバー
Hostname=zbx-proxy-osaka           # フロントエンドで登録する名前と一致させる
DBName=zabbix_proxy
DBUser=zabbix
DBPassword=<パスワード>
----------------------------------------

# systemctl enable --now zabbix-proxy

# フロントエンド側
#  ［管理］→［プロキシ］→［プロキシの作成］
#   プロキシ名は Hostname と一致させる""", caption="プロキシの構築［17］")
    D.add_table(doc,
        ["パラメータ", "説明", "既定値", "範囲", "備考"],
        [
            _row(PRX, "ProxyMode", "動作モード", "0=アクティブ、1=パッシブ"),
            _row(PRX, "Server", "接続先 Zabbix サーバー", "アクティブモードで必須"),
            _row(PRX, "Hostname", "プロキシ名", "フロントエンドの登録名と一致必須"),
            _row(PRX, "ProxyLocalBuffer", "ローカル保持時間（時間）", "サーバー送信後も保持する時間"),
            _row(PRX, "ProxyOfflineBuffer", "オフライン時の保持時間（時間）", "サーバーと通信できない間の保持期間"),
            _row(PRX, "ProxyBufferMode", "バッファの動作モード", "7.0 の新機能。disk / memory / hybrid［4］"),
            _row(PRX, "ProxyMemoryBufferSize", "メモリバッファのサイズ", "同上"),
            _row(PRX, "ConfigFrequency", "設定取得間隔（秒）", "アクティブモード時"),
            _row(PRX, "DataSenderFrequency", "データ送信間隔（秒）", "アクティブモード時"),
            _row(PRX, "EnableRemoteCommands", "リモートコマンドの許可", ""),
        ], [2.6, 2.3, 1.1, 1.0, 2.2], size=7.5, mono_cols=(0,),
        caption="表18-1　zabbix_proxy.conf の主要パラメータ［14］")

    D.h(doc, 2, "18.3　プロキシグループ（Zabbix 7.0）")
    D.body(doc, "Zabbix 7.0 では、複数のプロキシを「プロキシグループ」にまとめ、"
                "ホストをグループ内のプロキシへ自動的に振り分ける機能が追加された。"
                "プロキシが 1 台停止した場合、そのプロキシが担当していたホストは"
                "グループ内の他のプロキシへ再配分される［4］。")
    D.bullets(doc, [
        "プロキシ単位の障害に対する冗長性が確保できる",
        "プロキシを追加するだけで負荷分散できる（ホストの割り当てを手作業で変えなくてよい）",
        "ホスト側の設定では、個別のプロキシではなくプロキシグループを指定する",
    ])
    D.add_note(doc, "本書ではプロキシグループの実機検証を行っていない。"
                    "採用にあたっては、フェイルオーバー時のデータ欠損の扱いと"
                    "再配分の所要時間を検証環境で確認すること。", "warn")

    D.h(doc, 2, "18.4　サーバーの HA クラスタ")
    D.body(doc, "Zabbix 6.0 以降、Zabbix サーバー自体に HA クラスタ機能が組み込まれている。"
                "複数のサーバーノードが同じデータベースを参照し、常に 1 ノードだけが"
                "アクティブとして動作する［13］。")
    D.add_code(doc, """# 各ノードの zabbix_server.conf に追記
# ノード1
HANodeName=zabbix-node-01
NodeAddress=192.168.10.11:10051

# ノード2
HANodeName=zabbix-node-02
NodeAddress=192.168.10.12:10051

# 全ノードを再起動
# systemctl restart zabbix-server

# クラスタ状態の確認
# zabbix_server -R ha_status

# フェイルオーバー遅延の変更（既定 1 分、10 秒〜15 分の範囲）
# zabbix_server -R ha_set_failover_delay=5m

# ノードの削除
# zabbix_server -R ha_remove_node=zabbix-node-02""", caption="HA クラスタの設定［13］")
    D.add_table(doc,
        ["項目", "内容"],
        [
            ["必須パラメータ", "HANodeName（各ノードで一意）、NodeAddress（address:port 形式）［13］"],
            ["アクティブノード", "常に 1 ノードのみ。待機ノードは最小限のプロセスのみを動かし、\nデータ収集は行わない［13］"],
            ["切り替わり時間", "アクティブノードが停止を正常に報告できた場合は 5 秒以内に別ノードが引き継ぐ。\n"
                       "それ以外はフェイルオーバー遅延（既定 1 分）の経過後［13］"],
            ["フロントエンド", "zabbix.conf.php にサーバーアドレスを固定で書かないこと。\nDB 経由でアクティブノードを自動判別する［13］"],
            ["プロキシ側の設定", "Server パラメータに全ノードを列挙する。\nパッシブはカンマ区切り、アクティブはセミコロン区切り［13］"],
            ["エージェント側の設定", "パッシブチェックでは Server にノード名をカンマ区切りで列挙。\n"
                        "アクティブチェックでは ServerActive でノード間をセミコロン、\n他の宛先との区切りをカンマにする［13］"],
            ["対象外", "データベースの冗長化は含まれない。DB 側は別途 HA 構成が必要"],
        ], [1.8, 6.4], size=8.5)

    D.h(doc, 2, "18.5　データベースの冗長化")
    D.add_table(doc,
        ["方式", "内容", "留意点"],
        [
            ["PostgreSQL ストリーミング\nレプリケーション", "同期／非同期でスタンバイへ転送", "自動フェイルオーバーには\nPatroni 等の別ツールが必要"],
            ["MySQL レプリケーション\n／InnoDB Cluster", "同上", "同上"],
            ["共有ストレージ＋クラスタ", "Pacemaker / Corosync で切り替え", "構成が複雑になる"],
            ["クラウドのマネージド DB", "クラウド事業者のフェイルオーバー機能", "Zabbix の対応バージョン範囲に\n収まっているか確認が必要"],
        ], [2.2, 2.8, 3.2], size=8.5)
    D.add_note(doc, "Zabbix サーバーの HA と DB の HA は別々に設計する必要がある。"
                    "「Zabbix の HA 機能を入れたので冗長化は完了」とはならない点に注意する。", "warn")

    # ============================================================ 第19章
    D.h(doc, 1, "第19章　セキュリティ", page_break=True)

    D.h(doc, 2, "19.1　通信の暗号化")
    D.add_table(doc,
        ["区間", "暗号化方式", "設定箇所"],
        [
            ["サーバー ⇔ エージェント", "PSK または 証明書（TLS）", "エージェント設定（TLSConnect / TLSAccept）と\nホストの［暗号化］タブ［16］"],
            ["サーバー ⇔ プロキシ", "PSK または 証明書（TLS）", "プロキシ設定と［管理］→［プロキシ］の\n［暗号化］タブ"],
            ["サーバー ⇔ データベース", "DB 側の TLS", "zabbix_server.conf の DBTLSConnect 等"],
            ["ブラウザ ⇔ フロントエンド", "HTTPS", "Web サーバーの設定（第10.4 節）"],
            ["フロントエンド ⇔ データベース", "DB 側の TLS", "zabbix.conf.php の設定"],
        ], [2.2, 2.2, 3.8], size=8.5)

    D.h(doc, 2, "19.2　権限管理")
    D.bullets(doc, [
        "スーパー管理者は最小限とし、通常運用は管理者ロールで行う",
        "権限はユーザーグループに付与し、個人ユーザーには付与しない",
        "退職・異動時の削除手順を運用手順書に含める",
        "共有アカウントを作らない（監査ログで個人を特定できなくなる）",
        "ゲストユーザー（guest）は既定で存在するため、不要なら無効化する",
    ])

    D.h(doc, 2, "19.3　API トークンとシークレット管理")
    D.add_table(doc,
        ["対象", "保管場所", "対策"],
        [
            ["DB パスワード", "zabbix_server.conf（平文）", "ファイル権限 640、所有者 root:zabbix。\nVault 連携も選択肢"],
            ["API トークン", "利用側スクリプト", "環境変数または権限を絞ったファイル。\n有効期限を設定して失効管理する"],
            ["PSK", "エージェント側ファイル", "権限 400、所有者 zabbix。ホストごとに別の鍵"],
            ["SNMP コミュニティ名", "ホストマクロ", "マクロのタイプを「シークレットテキスト」にすると\n画面に表示されなくなる"],
            ["Webhook のトークン", "メディアタイプのパラメータ", "同上。値はマクロ経由で渡す"],
            ["外部シークレット管理", "HashiCorp Vault / CyberArk", "ユーザーマクロのタイプに\n「Vault シークレット」を選択できる"],
        ], [1.8, 2.6, 3.8], size=8)

    D.h(doc, 2, "19.4　監査ログ")
    D.add_table(doc,
        ["項目", "内容"],
        [
            ["設定箇所", "［管理］→［監査ログ］"],
            ["記録対象", "ログイン／ログアウト、設定の作成・変更・削除、API 呼び出し"],
            ["保持期間", "ハウスキーピングで設定（既定 365 日）"],
            ["確認画面", "［レポート］→［監査ログ］"],
            ["注意", "API 経由の操作も記録されるため、頻繁に API を呼ぶ自動化を入れると\n監査ログが急増する。保持期間と容量を確認すること"],
        ], [1.8, 6.4], size=8.5)

    D.h(doc, 2, "19.5　OS・DB 側のセキュリティ")
    D.add_table(doc,
        ["対象", "対策"],
        [
            ["OS", "最小構成インストール、不要サービスの停止、SELinux Enforcing、\nfirewalld による最小開放、定期的なセキュリティ更新"],
            ["SSH", "公開鍵認証のみ、root ログイン禁止、接続元制限"],
            ["データベース", "Zabbix 用ロールに必要最小限の権限、接続元 IP の限定、\nscram-sha-256 によるパスワード認証"],
            ["Web サーバー", "HTTPS 強制、セキュリティヘッダ付与、不要なメソッドの禁止、\n管理画面への接続元制限"],
            ["エージェント", "EnableRemoteCommands=0、AllowKey / DenyKey による\nキーの制限、PSK 暗号化"],
        ], [1.6, 6.6], size=8.5)

    D.h(doc, 2, "19.6　脆弱性情報の追跡")
    D.bullets(doc, [
        "Zabbix の脆弱性情報は公式のセキュリティアドバイザリページで公開される",
        "監視サーバーは多数のホストの構成情報と認証情報を集約しているため、優先度の高い更新対象として扱う",
        "マイナーバージョンの更新は DB スキーマ変更を伴わないことが多く、比較的短時間で適用できる（第21.7 節）",
    ])

    # ============================================================ 第20章
    D.h(doc, 1, "第20章　運用手順", page_break=True)

    D.h(doc, 2, "20.1　運用項目一覧")
    D.add_table(doc,
        ["頻度", "作業", "内容・確認方法"],
        [
            ["日次", "障害一覧の確認", "［監視データ］→［障害］で未対応の障害を確認し、対応状況を記録"],
            ["日次", "通知の到達確認", "前日の通知件数とアクションログのエラー有無"],
            ["日次", "サービス稼働確認", "systemctl status zabbix-server / nginx / php-fpm / DB"],
            ["日次", "バックアップ結果の確認", "バックアップジョブの成否とファイルサイズ"],
            ["週次", "キューの確認", "［管理］→［キュー］で滞留が無いこと"],
            ["週次", "ディスク使用量の推移", "DB 領域の増加ペースと残容量"],
            ["週次", "サポートされていないアイテム", "［データ収集］→［ホスト］→［アイテム］で\n状態が「サポートされていません」の項目を是正"],
            ["月次", "Zabbix 自身の性能確認", "内部アイテムによるプロセスビジー率・キャッシュ使用率の推移"],
            ["月次", "通知の妥当性レビュー", "Top triggers を確認し、対応不要な通知を出すトリガーを是正"],
            ["月次", "監視対象の棚卸し", "廃止済みホストの削除、新規ホストの登録漏れ確認"],
            ["月次", "OS・ミドルウェアの更新適用", "検証環境で確認後、計画停止で適用"],
            ["四半期", "リストア試験", "バックアップから実際に復旧できることを検証環境で確認"],
            ["四半期", "閾値の見直し", "誤検知・検知漏れの実績を踏まえて調整"],
            ["年次", "バージョンアップ計画の見直し", "ライフサイクル表に照らして次期移行を計画"],
            ["随時", "監視設定の変更", "変更管理手順に従って実施（第20.8 節）"],
        ], [0.9, 2.4, 4.9], size=8)

    D.h(doc, 2, "20.2　Zabbix 自身の監視")
    D.body(doc, "監視サーバー自身が不調になると、障害に気づけない状態になる。"
                "公式テンプレート「Zabbix server health」を自ホストに適用したうえで、"
                "以下の内部アイテムをダッシュボード化しておく［18］。")
    D.add_table(doc,
        ["アイテムキー", "内容", "監視の勘所"],
        [
            ["zabbix[wcache,values,all]", "DB へ書き込まれた値の総数", "変化率が実測 NVPS になる"],
            ["zabbix[wcache,history,pfree]", "ヒストリキャッシュの空き率", "低下＝DB 書き込みが追いついていない"],
            ["zabbix[wcache,index,pfree]", "ヒストリ索引キャッシュの空き率", "低下＝HistoryIndexCacheSize を増やす"],
            ["zabbix[wcache,trend,pfree]", "トレンドキャッシュの空き率", "低下＝TrendCacheSize を増やす"],
            ["zabbix[rcache,buffer,pfree]", "設定キャッシュの空き率", "25% を切ったら CacheSize を増やす"],
            ["zabbix[vcache,buffer,pfree]", "バリューキャッシュの空き率", "低下＝ValueCacheSize を増やす"],
            ["zabbix[vcache,cache,mode]", "バリューキャッシュの動作モード", "1 になったら低メモリモード。要拡張"],
            ["zabbix[process,<種別>,avg,busy]", "各プロセスのビジー率", "75% を超えたら該当プロセス数を増やす"],
            ["zabbix[queue]", "収集が遅延しているアイテム数", "増加傾向＝収集能力不足"],
            ["zabbix[queue,10m]", "10 分以上遅延しているアイテム数", "0 でない状態が続くなら要対処"],
            ["zabbix[requiredperformance]", "必要な処理能力（NVPS）", "実測 NVPS と比較する"],
            ["zabbix[uptime]", "サーバープロセスの稼働時間", "意図しない再起動の検知"],
            ["zabbix[proxy,<名前>,lastaccess]", "プロキシの最終通信時刻", "プロキシの死活確認"],
        ], [3.0, 2.4, 2.8], size=7.5, mono_cols=(0,),
        caption="表20-1　主な内部アイテム［18］")
    D.add_code(doc, """# プロセス種別の例
zabbix[process,poller,avg,busy]
zabbix[process,history syncer,avg,busy]
zabbix[process,preprocessing worker,avg,busy]
zabbix[process,trapper,avg,busy]
zabbix[process,escalator,avg,busy]
zabbix[process,alerter,avg,busy]
zabbix[process,housekeeper,avg,busy]
zabbix[process,configuration syncer,avg,busy]""", caption="プロセス別ビジー率")

    D.h(doc, 2, "20.3　キューの確認と対処")
    D.add_table(doc,
        ["症状", "確認", "主な原因", "対処"],
        [
            ["キューが増え続ける", "［管理］→［キュー］", "ポーラー不足", "StartPollers を増やす"],
            ["特定ホストのみ滞留", "キューの「ホスト別」表示", "その対象が応答しない", "対象機器側を確認。\n到達不能時の再試行設定を見直す"],
            ["ヒストリキャッシュが枯渇", "zabbix[wcache,history,pfree]", "DB 書き込みが遅い", "DB のチューニング、\nStartDBSyncers を増やす"],
            ["前処理が滞留", "preprocessing worker のビジー率", "重い前処理（JavaScript 等）", "StartPreprocessors を増やす、\n前処理の内容を見直す"],
            ["通知が遅れる", "alerter / escalator のビジー率", "通知先の応答が遅い", "StartAlerters を増やす、\n通知先を見直す"],
        ], [1.6, 2.0, 1.8, 2.8], size=8)

    D.h(doc, 2, "20.4　パフォーマンスチューニングの進め方")
    D.numbered(doc, [
        ("実測する：", "内部アイテムで、どのプロセスがビジーか、どのキャッシュが枯渇しているかを特定する。"
                  "推測で設定値を変えない。"),
        ("1 つずつ変える：", "複数のパラメータを同時に変えると、効果が判別できなくなる。"),
        ("DB を先に疑う：", "多くの性能問題は Zabbix 側ではなく DB 側（I/O、索引、VACUUM、"
                     "バッファ不足）に起因する。"),
        ("収集量を減らすことも検討する：", "パラメータ調整の前に、「本当に必要な監視項目か」"
                             "「この収集間隔でよいか」を見直す方が効果が大きい場合が多い。"),
        ("ハウスキーピングを見直す：", "削除処理が重い場合は TimescaleDB の導入または"
                          "パーティション運用を検討する。"),
    ])

    D.h(doc, 2, "20.5　ハウスキーピング")
    D.add_table(doc,
        ["対象", "設定箇所", "考え方"],
        [
            ["イベントとアラート", "［管理］→［ハウスキーピング］", "障害履歴をどれだけ残すか。監査要件に合わせる"],
            ["サービス", "同上", "SLA 計算に使う期間を確保する"],
            ["ユーザーセッション", "同上", "短くてよい"],
            ["ヒストリ", "同上／アイテム個別", "容量への影響が最大。既定より短くできないか検討"],
            ["トレンド", "同上／アイテム個別", "長期傾向の把握に必要な期間を確保"],
            ["監査ログ", "［管理］→［監査ログ］", "監査要件に合わせる"],
        ], [1.8, 2.4, 4.0], size=8.5)
    D.add_table(doc,
        ["項目", "内容"],
        [
            ["設定可能な範囲", "1 時間〜25 年、または 0（無期限）。1d、1w のような時間接尾辞が使える［19］"],
            ["上書き設定", "「アイテムのヒストリ保持期間を上書き」「同トレンド」を有効にすると、\n"
                     "アイテム個別の設定より全体設定が優先される（「保存しない」設定のアイテムは除く）［19］"],
            ["実行間隔", "既定 1 時間（zabbix_server.conf の HousekeepingFrequency）［19］"],
            ["1 回の削除上限", "MaxHousekeeperDelete（既定 5000 行）［14］"],
            ["イベント削除の順序", "問題に紐づくイベントは削除されない。\n問題を先に削除し、その後イベントを削除する［19］"],
        ], [1.8, 6.4], size=8.5)
    D.add_note(doc, "ハウスキーピングが追いつかないと DB が際限なく増える。"
                    "「削除対象の行数 ＞ 1 時間あたりの削除能力」になっていないかを、"
                    "housekeeper プロセスのビジー率と DB サイズの推移で確認する。"
                    "追いつかない場合は TimescaleDB のパーティション削除への移行が有効である。", "warn")

    D.h(doc, 2, "20.6　バックアップとリストア")
    D.add_table(doc,
        ["対象", "内容", "頻度の例"],
        [
            ["データベース", "設定情報のみ／全体", "設定のみ：日次、全体：週次"],
            ["設定ファイル", "/etc/zabbix/ 配下一式", "変更時＋日次"],
            ["フロントエンド設定", "/etc/zabbix/web/zabbix.conf.php", "変更時"],
            ["Web サーバー設定", "/etc/nginx/ 配下", "変更時"],
            ["カスタムスクリプト", "AlertScriptsPath、ExternalScripts 配下", "変更時"],
            ["テンプレート定義", "configuration.export の結果（YAML）", "変更時（構成管理リポジトリへ）"],
        ], [1.8, 3.4, 3.0], size=8.5)
    D.add_code(doc, """#!/bin/bash
# /usr/local/sbin/zbx_backup.sh
set -euo pipefail
BKDIR=/backup/zabbix
DATE=$(date +%Y%m%d)
mkdir -p "$BKDIR"

# 設定ファイル
tar czf "$BKDIR/etc_zabbix_$DATE.tar.gz" /etc/zabbix /etc/nginx/conf.d

# DB（設定情報のみ：短時間で終わる）
sudo -u postgres pg_dump -Fc \\
  --exclude-table-data='history*' --exclude-table-data='trends*' \\
  zabbix > "$BKDIR/zabbix_conf_$DATE.dump"

# 日曜は全体を取得
if [ "$(date +%u)" -eq 7 ]; then
  sudo -u postgres pg_dump -Fc zabbix > "$BKDIR/zabbix_full_$DATE.dump"
fi

# 世代管理（14 日より古いものを削除）
find "$BKDIR" -type f -mtime +14 -delete""", caption="バックアップスクリプト例")
    D.add_code(doc, """# リストア手順（同一バージョンへ戻す場合）
# 1. Zabbix サーバーとフロントエンドを停止
# systemctl stop zabbix-server nginx php-fpm

# 2. 既存 DB を退避してから再作成
# sudo -u postgres psql -c "ALTER DATABASE zabbix RENAME TO zabbix_old;"
# sudo -u postgres createdb -O zabbix zabbix

# 3. リストア
# sudo -u postgres pg_restore -d zabbix /backup/zabbix/zabbix_full_20260922.dump

# 4. 設定ファイルを戻す
# tar xzf /backup/zabbix/etc_zabbix_20260922.tar.gz -C /

# 5. 起動して確認
# systemctl start zabbix-server nginx php-fpm
# tail -f /var/log/zabbix/zabbix_server.log""", caption="リストア手順")
    D.add_note(doc, "リストア手順は、実際に検証環境で通しで実施して所要時間を計測しておくこと。"
                    "「バックアップは取っていたがリストアできなかった」は監視基盤に限らず"
                    "最も多い失敗である。", "warn")

    D.h(doc, 2, "20.7　監視設定の変更手続き")
    D.add_table(doc,
        ["段階", "作業", "記録"],
        [
            ["申請", "変更内容（対象ホスト、項目、閾値、通知先）と理由を記載", "変更申請書／チケット"],
            ["影響確認", "NVPS の増加量、通知量の増加、権限への影響を確認", "同上"],
            ["承認", "監視基盤管理者が承認", "同上"],
            ["実施", "テンプレート側で変更し、対象ホストへ反映", "変更前後のエクスポート"],
            ["確認", "値が取得できていること、通知が想定どおりであること", "確認結果"],
            ["記録", "監視設計書の更新、監査ログの確認", "設計書改訂"],
        ], [1.0, 4.4, 2.8], size=8.5)

    D.h(doc, 2, "20.8　障害対応フロー")
    D.numbered(doc, [
        ("検知：", "通知を受信する、またはダッシュボードで障害を確認する。"),
        ("確認（Acknowledge）：", "［監視データ］→［障害］で対象を選び、"
                          "「確認する」にチェックしてコメントを登録する。これによりエスカレーションが止まる。"),
        ("一次切り分け：", "同一ホストの他の項目、上位機器の状態、直近の変更作業の有無を確認する。"),
        ("対処：", "手順書に従って対処する。トリガーの説明欄に手順を書いておくと初動が速い。"),
        ("復旧確認：", "障害が「解決済み」になることを確認する。"
                  "手動クローズが必要なトリガー（ログ監視等）は手動で閉じる。"),
        ("記録：", "対応内容をコメントとして残す。障害報告が必要な場合はイベント詳細から情報を取得する。"),
        ("再発防止：", "誤検知であればトリガーを是正する。真の障害であれば恒久対策を検討する。"),
    ])

    # ============================================================ 第21章
    D.h(doc, 1, "第21章　バージョンアップ", page_break=True)

    D.h(doc, 2, "21.1　方針")
    D.bullets(doc, [
        ("マイナーアップデート（7.0.29 → 7.0.30）：", "四半期に 1 回程度、計画的に適用する。"
                                        "DB スキーマ変更を伴わないことが多く短時間で完了する。"),
        ("メジャーアップグレード（6.0 → 7.0）：", "限定サポート期間に入る前に計画する。"
                                    "検証環境での事前検証を必須とする。"),
        ("スキップ：", "7.0 へは 6.4、6.2、6.0、5.4、5.2、5.0、4.4、4.2、4.0、3.4、3.2、3.0、"
                  "2.4、2.2、2.0 から直接アップグレードできる［5］。"),
    ])

    D.h(doc, 2, "21.2　事前準備")
    D.add_table(doc,
        ["No", "作業", "内容"],
        [
            ["1", "リリースノートの確認", "対象バージョンの「Upgrade notes」を読み、\n非互換の変更を洗い出す"],
            ["2", "検証環境での実施", "本番と同じ DB サイズに近い環境で所要時間を計測する"],
            ["3", "バックアップ取得", "DB 全体、設定ファイル、フロントエンドファイル"],
            ["4", "切り戻し手順の準備", "スナップショット取得、リストア手順の確認"],
            ["5", "停止時間の調整", "DB スキーマ更新の時間を見込む。データ量が大きいと長時間かかる［5］"],
            ["6", "関連コンポーネントの確認", "PHP、DB のバージョンが新バージョンの対応範囲内か"],
        ], [0.6, 2.2, 5.4], size=8.5, align_center_cols=(0,))
    D.add_note(doc, "アップグレード後の初回起動時に DB スキーマが自動更新される。"
                    "データベースのサイズによっては長時間かかる［5］。"
                    "この間 Zabbix サーバーは起動を完了せず、監視は停止する。", "warn")

    D.h(doc, 2, "21.3　RHEL 系でのアップグレード手順")
    D.add_code(doc, """# 1. サービスの停止
# systemctl stop zabbix-server
# systemctl stop zabbix-proxy       # プロキシを更新する場合
# systemctl stop zabbix-agent2

# 2. バックアップ
# mkdir -p /opt/zabbix-backup/
# cp /etc/zabbix/zabbix_server.conf /opt/zabbix-backup/
# cp /etc/nginx/conf.d/zabbix.conf  /opt/zabbix-backup/
# cp -R /usr/share/zabbix/   /opt/zabbix-backup/
# cp -R /usr/share/zabbix-*  /opt/zabbix-backup/
# sudo -u postgres pg_dump -Fc zabbix > /opt/zabbix-backup/zabbix_before_upgrade.dump

# 3. リポジトリ定義の更新
# rpm -Uvh https://repo.zabbix.com/zabbix/7.0/rhel/9/x86_64/\\
zabbix-release-latest.el9.noarch.rpm
# dnf clean all

# 4. パッケージの更新
# dnf install zabbix-server-pgsql zabbix-web-pgsql zabbix-selinux-policy \\
              zabbix-sql-scripts zabbix-nginx-conf zabbix-agent2

# 5. 設定ファイルの差分確認（.rpmnew / .rpmsave を確認して反映）
# find /etc/zabbix -name '*.rpmnew' -o -name '*.rpmsave'

# 6. 起動と DB スキーマ更新の確認
# systemctl start zabbix-server
# tail -f /var/log/zabbix/zabbix_server.log
#   → "completed 100% of database upgrade" のような進捗が出る

# 7. フロントエンド・エージェントの再起動
# systemctl restart nginx php-fpm zabbix-agent2""",
        caption="RHEL 系でのアップグレード［20］")

    D.h(doc, 2, "21.4　Ubuntu でのアップグレード手順")
    D.add_code(doc, """# 1. サービス停止
# systemctl stop zabbix-server zabbix-agent2

# 2. バックアップ（RHEL 系と同様）

# 3. リポジトリ定義の更新
# wget https://repo.zabbix.com/zabbix/7.0/ubuntu/pool/main/z/zabbix-release/\\
zabbix-release_latest_7.0+ubuntu24.04_all.deb
# dpkg -i zabbix-release_latest_7.0+ubuntu24.04_all.deb
# apt update

# 4. パッケージの更新
# apt install --only-upgrade zabbix-server-mysql zabbix-frontend-php \\
    zabbix-nginx-conf zabbix-sql-scripts zabbix-agent2

# 5. 設定ファイルの差分（dpkg が問い合わせてくる）

# 6. 起動確認
# systemctl start zabbix-server
# tail -f /var/log/zabbix/zabbix_server.log""",
        caption="Ubuntu でのアップグレード")

    D.h(doc, 2, "21.5　アップグレード後の確認")
    D.add_table(doc,
        ["No", "確認項目", "方法"],
        [
            ["1", "サーバーが正常起動している", "systemctl status / ログにエラーが無いこと"],
            ["2", "DB スキーマ更新が完了している", "ログに完了メッセージが出ていること"],
            ["3", "フロントエンドにログインできる", "ブラウザで確認"],
            ["4", "値が収集されている", "［監視データ］→［最新データ］で更新時刻を確認"],
            ["5", "キューが滞留していない", "［管理］→［キュー］"],
            ["6", "通知が送れる", "メディアタイプのテスト送信"],
            ["7", "プロキシと通信できている", "［管理］→［プロキシ］の最終通信時刻"],
            ["8", "サポートされていないアイテムが増えていない", "アイテム一覧の状態でフィルタ"],
        ], [0.6, 4.0, 3.6], size=8.5, align_center_cols=(0,))

    D.h(doc, 2, "21.6　切り戻し")
    D.body(doc, "Zabbix はダウングレードをサポートしていない。DB スキーマが新しい形式に"
                "更新された後は、旧バージョンのサーバーでは起動できない。"
                "したがって切り戻しは「アップグレード前のバックアップからの復元」または"
                "「仮想マシンスナップショットへの復帰」となる。この点を踏まえ、"
                "作業前のバックアップ取得は省略できない。")

    D.h(doc, 2, "21.7　マイナーアップデート")
    D.add_code(doc, """# 適用可能な更新の確認
# dnf check-update 'zabbix*'

# 適用
# systemctl stop zabbix-server
# dnf update 'zabbix*'
# systemctl start zabbix-server
# tail -50 /var/log/zabbix/zabbix_server.log

# エージェントのみ更新する場合（サーバー停止不要）
# dnf update zabbix-agent2 && systemctl restart zabbix-agent2""",
        caption="マイナーアップデート")

    # ============================================================ 第22章
    D.h(doc, 1, "第22章　トラブルシューティング", page_break=True)

    D.h(doc, 2, "22.1　切り分けの基本")
    D.numbered(doc, [
        ("どこまで動いているかを特定する：", "「値が取れない」のか「トリガーが上がらない」のか"
                              "「通知が来ない」のかで調査箇所が全く異なる。"),
        ("サーバーのログを見る：", "/var/log/zabbix/zabbix_server.log。ほとんどの原因はここに出ている。"),
        ("対象への疎通を手動で確認する：", "zabbix_get、snmpwalk、curl などでサーバーから直接叩く。"),
        ("設定キャッシュを疑う：", "設定変更が反映されていないように見える場合、"
                        "CacheUpdateFrequency（既定 10 秒）の経過を待つか強制リロードする。"),
        ("時刻を疑う：", "サーバーと対象の時刻ずれは、グラフのずれや nodata トリガーの誤検知を招く。"),
    ])

    D.h(doc, 2, "22.2　症状別の対処")
    D.add_table(doc,
        ["症状", "確認箇所", "主な原因と対処"],
        [
            ["サーバーが起動しない", "zabbix_server.log", "DB 接続不可（DBPassword、pg_hba.conf）、\nスキーマ未投入、ポート競合"],
            ["フロントエンドが真っ白", "php-fpm と nginx のエラーログ", "PHP 拡張の不足、権限、SELinux の拒否"],
            ["「Zabbix サーバーが\n起動していません」と表示", "zabbix.conf.php の設定", "サーバーアドレス／ポートの設定誤り、\nサーバー停止、SELinux の httpd 接続拒否"],
            ["エージェントの値が取れない", "zabbix_get で手動取得", "FW で 10050 が閉じている、Server パラメータに\nサーバー IP が無い、エージェント停止"],
            ["アクティブチェックが動かない", "エージェントのログ", "Hostname と Zabbix ホスト名の不一致、\nServerActive の未設定、10051 が閉じている"],
            ["アイテムが「サポートされて\nいません」", "アイテムのエラーメッセージ", "キーの引数誤り、対象に該当リソースが無い、\n権限不足、タイムアウト"],
            ["トリガーが上がらない", "最新データと条件式", "条件式の誤り、値が来ていない、\nトリガーが無効、依存関係で抑止されている"],
            ["通知が来ない", "［レポート］→［アクションログ］", "アクション条件の不一致、ユーザーのメディア設定\n（時間帯・深刻度）、メディアタイプの設定誤り"],
            ["グラフが途切れる", "最新データの更新時刻", "収集の遅延（キュー確認）、\nハウスキーピングによる削除、対象の停止"],
            ["画面が重い", "DB の負荷", "索引の断片化、統計情報の未更新、\nヒストリの肥大化、work_mem 不足"],
            ["DB が肥大化し続ける", "テーブルサイズの確認", "ハウスキーピングが追いついていない、\n保持期間が長すぎる、ログ監視の量が多い"],
            ["プロキシからデータが来ない", "プロキシのログと最終通信時刻", "Hostname の不一致、10051 の疎通、\nプロキシ側 DB の異常"],
        ], [1.8, 2.2, 4.2], size=7.5)

    D.h(doc, 2, "22.3　ログの読み方")
    D.add_table(doc,
        ["DebugLevel", "内容", "用途"],
        [
            ["0", "基本情報のみ", "通常は使わない"],
            ["1", "致命的な情報", ""],
            ["2", "エラー情報", ""],
            ["3", "警告（既定）", "通常運用"],
            ["4", "デバッグ", "調査時のみ。ログ量が非常に多い"],
            ["5", "拡張デバッグ", "開発者向け。長時間は有効にしない"],
        ], [1.2, 3.0, 4.0], size=8.5, align_center_cols=(0,))
    D.add_code(doc, """# 再起動せずにログレベルを上げる／下げる
# zabbix_server -R log_level_increase
# zabbix_server -R log_level_decrease

# 特定プロセスのみ対象にする
# zabbix_server -R log_level_increase="poller"
# zabbix_server -R log_level_increase="history syncer,1"

# 現在の実行時状態を確認
# zabbix_server -R diaginfo

# 設定キャッシュの強制リロード
# zabbix_server -R config_cache_reload

# ハウスキーピングの即時実行
# zabbix_server -R housekeeper_execute""", caption="実行時制御コマンド")

    D.h(doc, 2, "22.4　よく使う確認コマンド")
    D.add_code(doc, """# サービス状態
# systemctl status zabbix-server zabbix-agent2 nginx php-fpm postgresql

# ログ
# tail -f /var/log/zabbix/zabbix_server.log
# journalctl -u zabbix-server -f
# tail -f /var/log/zabbix/zabbix_agent2.log

# ポート
# ss -ltnp | grep -E '10050|10051|8080|5432'

# プロセス
# ps -ef | grep zabbix_server | head -20

# 疎通
# zabbix_get -s <対象IP> -k agent.ping
# snmpwalk -v2c -c <community> <対象IP> system

# DB のサイズ確認（PostgreSQL）
# sudo -u postgres psql zabbix -c "
  SELECT relname, pg_size_pretty(pg_total_relation_size(relid)) AS size
  FROM pg_catalog.pg_statio_user_tables
  ORDER BY pg_total_relation_size(relid) DESC LIMIT 15;"

# 設定ファイルの構文確認
# nginx -t
# zabbix_server -c /etc/zabbix/zabbix_server.conf -V""", caption="確認コマンド集")

    # ============================================================ 付録
    D.h(doc, 1, "付録A　用語集", page_break=True)
    D.add_table(doc,
        ["用語", "説明"],
        [
            ["NVPS", "New Values Per Second。1 秒あたりに Zabbix が受け取る新しい値の数。サイジングの基準"],
            ["アイテム", "収集する個々の値の定義。キーで収集内容を指定する"],
            ["キー", "アイテムが何を収集するかを表す識別子。例：system.cpu.util[,idle]"],
            ["トリガー", "アイテムの値を評価し、障害かどうかを判定する条件式"],
            ["イベント", "トリガーの状態変化などを記録したもの。アクションの起点"],
            ["アクション", "イベント発生時に実行する処理（通知、リモートコマンド等）の定義"],
            ["メディアタイプ", "通知の送信方法（メール、Webhook、スクリプト等）の定義"],
            ["エスカレーション", "一定時間解決しない障害について、通知先を段階的に広げる仕組み"],
            ["テンプレート", "アイテム・トリガー・グラフ等の定義をまとめ、ホストに適用する雛形"],
            ["LLD", "Low-Level Discovery。ファイルシステムやインタフェースなどを自動検出し、\nアイテム・トリガーを自動生成する仕組み"],
            ["ヒストリ", "収集した生の値。保持期間を超えると削除される"],
            ["トレンド", "1 時間ごとの最小・最大・平均・件数。長期保持に用いる"],
            ["ハウスキーピング", "保持期間を過ぎたデータを削除する定期処理"],
            ["前処理", "収集した値をアイテムに保存する前に加工する処理"],
            ["マクロ", "{$NAME} 形式の変数。グローバル／テンプレート／ホストの階層で上書きできる"],
            ["プロキシ", "サーバーに代わって収集を行う中継コンポーネント"],
            ["PSK", "Pre-Shared Key。共有鍵による通信暗号化方式"],
            ["設定キャッシュ", "サーバーがメモリ上に保持する監視設定。CacheSize で制御"],
            ["バリューキャッシュ", "トリガー評価用に値をメモリ保持する仕組み。ValueCacheSize で制御"],
            ["メンテナンス期間", "計画停止中に通知やデータ収集を抑止する期間定義"],
        ], [1.6, 6.6], size=8.5)

    D.h(doc, 1, "付録B　構築チェックシート", page_break=True)
    D.add_table(doc,
        ["工程", "No", "確認項目", "判定", "確認日／確認者"],
        [
            ["OS", "1", "ホスト名・タイムゾーン・時刻同期が設定されている", "□", ""],
            ["OS", "2", "固定 IP と名前解決が設定されている", "□", ""],
            ["OS", "3", "OS が最新まで更新されている", "□", ""],
            ["OS", "4", "SELinux が Enforcing、firewalld が有効", "□", ""],
            ["OS", "5", "SSH がハードニングされている", "□", ""],
            ["OS", "6", "ディスクが設計どおり分割されている", "□", ""],
            ["DB", "7", "DB が起動し自動起動が有効", "□", ""],
            ["DB", "8", "文字コードが UTF-8", "□", ""],
            ["DB", "9", "Zabbix 用 DB とユーザーが作成されている", "□", ""],
            ["DB", "10", "初期スキーマが投入されている", "□", ""],
            ["DB", "11", "主要パラメータがチューニングされている", "□", ""],
            ["DB", "12", "接続制御（pg_hba.conf 等）が設定されている", "□", ""],
            ["Zabbix", "13", "zabbix-server が起動しログにエラーが無い", "□", ""],
            ["Zabbix", "14", "DB 接続設定とファイル権限が正しい", "□", ""],
            ["Zabbix", "15", "フロントエンドにアクセスできる", "□", ""],
            ["Zabbix", "16", "HTTPS 化されている", "□", ""],
            ["Zabbix", "17", "管理者の初期パスワードを変更した", "□", ""],
            ["Zabbix", "18", "言語とタイムゾーンを設定した", "□", ""],
            ["Zabbix", "19", "エージェントが導入され値が取得できる", "□", ""],
            ["Zabbix", "20", "PSK 暗号化を設定した", "□", ""],
            ["監視", "21", "テンプレートが適用され値が収集されている", "□", ""],
            ["監視", "22", "トリガーが設計どおり設定されている", "□", ""],
            ["監視", "23", "メディアタイプのテスト送信が成功する", "□", ""],
            ["監視", "24", "アクションが設定され通知が届く", "□", ""],
            ["監視", "25", "エスカレーションが設定されている", "□", ""],
            ["監視", "26", "ダッシュボードが作成されている", "□", ""],
            ["運用", "27", "Zabbix 自身の監視が設定されている", "□", ""],
            ["運用", "28", "ハウスキーピングの保持期間を決めた", "□", ""],
            ["運用", "29", "バックアップジョブが動作している", "□", ""],
            ["運用", "30", "リストア手順を検証した", "□", ""],
            ["運用", "31", "運用手順書・監視設計書を作成した", "□", ""],
            ["運用", "32", "再起動後に全サービスが自動起動する", "□", ""],
        ], [0.9, 0.5, 4.4, 0.6, 1.6], size=8, align_center_cols=(1, 3))

    D.h(doc, 1, "付録C　運用チェックシート（日次・週次・月次）", page_break=True)
    D.add_table(doc,
        ["頻度", "No", "確認項目", "判定", "備考"],
        [
            ["日次", "1", "未対応の障害が無いか（対応中のものは状況を記録）", "□", ""],
            ["日次", "2", "アクションログにエラーが無いか", "□", ""],
            ["日次", "3", "Zabbix サーバー・DB・Web の各サービスが稼働", "□", ""],
            ["日次", "4", "バックアップが正常終了している", "□", ""],
            ["日次", "5", "DB 領域の空き容量に問題が無い", "□", ""],
            ["週次", "6", "キューに滞留が無い", "□", ""],
            ["週次", "7", "サポートされていないアイテムが無い", "□", ""],
            ["週次", "8", "プロキシの最終通信時刻が正常", "□", ""],
            ["週次", "9", "DB サイズの増加ペースが想定内", "□", ""],
            ["月次", "10", "各プロセスのビジー率が 75% 未満", "□", ""],
            ["月次", "11", "各キャッシュの空き率が 25% 以上", "□", ""],
            ["月次", "12", "NVPS が想定内", "□", ""],
            ["月次", "13", "Top triggers を確認し誤検知を是正した", "□", ""],
            ["月次", "14", "監視対象の棚卸しを実施した", "□", ""],
            ["月次", "15", "OS・ミドルウェアの更新を確認・適用した", "□", ""],
            ["四半期", "16", "リストア試験を実施した", "□", ""],
            ["四半期", "17", "閾値の妥当性を見直した", "□", ""],
            ["四半期", "18", "ユーザー・権限の棚卸しを実施した", "□", ""],
            ["年次", "19", "バージョンアップ計画を見直した", "□", ""],
            ["年次", "20", "監視設計書・運用手順書を更新した", "□", ""],
        ], [0.9, 0.5, 4.4, 0.6, 1.6], size=8, align_center_cols=(1, 3))

    D.h(doc, 1, "付録D　出典一覧", page_break=True)
    D.body(doc, "本書中の［n］は下表の番号に対応する。URL は 2026年9月22日に参照した。", first_indent=False)
    D.add_table(doc,
        ["No", "内容", "URL"],
        [
            ["1", "Zabbix リリースノート一覧（各バージョンの公開日）", "https://www.zabbix.com/release_notes"],
            ["2", "Zabbix ライフサイクルおよびリリースポリシー", "https://www.zabbix.com/life_cycle_and_release_policy"],
            ["3", "Zabbix 7.0 ドキュメント：要件", "https://www.zabbix.com/documentation/7.0/en/manual/\ninstallation/requirements"],
            ["4", "Zabbix 7.0 ドキュメント：7.0 の新機能", "https://www.zabbix.com/documentation/7.0/en/manual/\nintroduction/whatsnew700"],
            ["5", "Zabbix 7.0 ドキュメント：アップグレード概要", "https://www.zabbix.com/documentation/7.0/en/manual/\ninstallation/upgrade"],
            ["6", "Zabbix 7.0 ドキュメント：データベース作成スクリプト", "https://www.zabbix.com/documentation/7.0/en/manual/\nappendix/install/db_scripts"],
            ["7", "Red Hat Enterprise Linux ライフサイクル", "https://access.redhat.com/support/policy/updates/errata"],
            ["8", "Ubuntu リリースサイクル", "https://ubuntu.com/about/release-cycle"],
            ["9", "Zabbix 7.4 ドキュメント：パッケージからのインストール", "https://www.zabbix.com/documentation/current/en/manual/\ninstallation/install_from_packages"],
            ["10", "Zabbix ダウンロードページ（RHEL/AlmaLinux 9、\nPostgreSQL、nginx を選択した際の手順）",
             "https://www.zabbix.com/download"],
            ["11", "Zabbix 7.0 ドキュメント：TimescaleDB", "https://www.zabbix.com/documentation/7.0/en/manual/\nappendix/install/timescaledb"],
            ["12", "Zabbix ダウンロードページ（Ubuntu 24.04、MySQL、\nnginx を選択した際の手順）", "https://www.zabbix.com/download"],
            ["13", "Zabbix 7.0 ドキュメント：高可用性クラスタ", "https://www.zabbix.com/documentation/7.0/en/manual/\nconcepts/server/ha"],
            ["14", "Zabbix 7.0 系の配布設定ファイル\n（conf/zabbix_server.conf、zabbix_proxy.conf、\nzabbix_agentd.conf）",
             "https://raw.githubusercontent.com/zabbix/zabbix/\nrelease/7.0/conf/zabbix_server.conf"],
            ["15", "Zabbix 7.0 ドキュメント：Zabbix エージェント 2", "https://www.zabbix.com/documentation/7.0/en/manual/\nconcepts/agent2"],
            ["16", "Zabbix 7.0 ドキュメント：事前共有鍵（PSK）の使用", "https://www.zabbix.com/documentation/7.0/en/manual/\nencryption/using_pre_shared_keys"],
            ["17", "Zabbix ダウンロードページ（Proxy を選択した際の手順）", "https://www.zabbix.com/download"],
            ["18", "Zabbix 7.0 ドキュメント：内部チェック", "https://www.zabbix.com/documentation/7.0/en/manual/\nconfig/items/itemtypes/internal"],
            ["19", "Zabbix 7.0 ドキュメント：ハウスキーピング", "https://www.zabbix.com/documentation/7.0/en/manual/\nweb_interface/frontend_sections/administration/housekeeping"],
            ["20", "Zabbix 7.0 ドキュメント：RHEL でのアップグレード", "https://www.zabbix.com/documentation/7.0/en/manual/\ninstallation/upgrade/packages/rhel"],
            ["21", "公式テンプレート定義\n「Website certificate by Zabbix agent 2」\n（証明書監視の実装を確認）",
             "https://raw.githubusercontent.com/zabbix/zabbix/\nrelease/7.0/templates/app/certificate_agent2/\ntemplate_app_certificate_agent2.yaml"],
            ["22", "公式テンプレート定義「Linux by Zabbix agent」\n（アイテムキーの実装を確認）",
             "https://raw.githubusercontent.com/zabbix/zabbix/\nrelease/7.0/templates/os/linux/template_os_linux.yaml"],
        ], [0.5, 3.4, 4.3], size=7.5, align_center_cols=(0,))

    D.add_note(doc, "出典番号を付していない設定値・手順は、公式ドキュメントに明示された値ではなく、"
                    "一般的な構築・運用の慣行として記載したものである。"
                    "本書の記載のうち、実機で動作確認を行っていない項目"
                    "（キックスタート、定期レポート、プロキシグループ、Teams 連携など）については"
                    "本文中にその旨を明記した。", "note")
