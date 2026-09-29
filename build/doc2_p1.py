# -*- coding: utf-8 -*-
"""学習用WSL編 第1章〜第8章"""
import docxlib as D


def build(doc):
    # ============================================================ 第1章
    D.h(doc, 1, "第1章　本書の目的と学習の進め方", page_break=True)

    D.h(doc, 2, "1.1　目的")
    D.body(doc, "本書は、Windows 11 の WSL（Windows Subsystem for Linux）上に学習用の Linux 環境を用意し、"
                "そこへ Zabbix を構築して、監視設定から運用までを一通り手元で試せるようにするための手順書である。")
    D.body(doc, "監視基盤は、実際に値が取れて、閾値を超えて、通知が飛ぶところまでを一度自分で通さないと"
                "理解が定着しにくい。一方で、そのために検証用サーバーを用意するのは手間がかかる。"
                "WSL は Windows 端末 1 台で完結し、壊しても数分で作り直せるため、この用途に適している。")

    D.h(doc, 2, "1.2　学習ゴール")
    D.add_table(doc,
        ["段階", "到達目標", "対応する章"],
        [
            ["Step 0", "WSL の仕組みと制約を説明できる", "第2章"],
            ["Step 1", "WSL とディストリビューションを導入し、設定ファイルで挙動を制御できる", "第4章〜第6章"],
            ["Step 2", "WSL と Windows の間のネットワーク・ファイル連携を理解している", "第7章"],
            ["Step 3", "WSL 上に Zabbix サーバー一式を構築し、ブラウザからログインできる", "第8章〜第10章"],
            ["Step 4", "アイテム・トリガーを自分で作り、意図的に障害を起こして検知できる", "第11章（シナリオ 1〜4）"],
            ["Step 5", "通知を飛ばし、通知文面を設計できる", "第11章（シナリオ 5）"],
            ["Step 6", "Windows 端末自身をエージェント経由で監視できる", "第11章（シナリオ 6）"],
            ["Step 7", "テンプレート・LLD・API を操作できる", "第11章（シナリオ 7〜9）"],
            ["Step 8", "環境をスナップショットし、壊してから復元できる", "第12章"],
        ], [0.9, 5.3, 2.0], size=8.5)

    D.h(doc, 2, "1.3　本書の位置付け")
    D.add_table(doc,
        ["観点", "本書（学習編）", "本編（Linux サーバー構築および\nZabbix 構築・設定・運用手順書）"],
        [
            ["目的", "手元で動かして理解する", "業務環境を構築・運用する"],
            ["実行基盤", "WSL 2 上のディストリビューション", "物理サーバー／仮想マシン／IaaS"],
            ["冗長化・性能", "扱わない", "扱う"],
            ["セキュリティ", "最低限（学習環境のため）", "本格的に設計する"],
            ["壊れたとき", "作り直す", "バックアップから復旧する"],
        ], [1.4, 3.0, 3.8], size=8.5)
    D.add_note(doc, "本書で構築する環境は学習専用である。WSL 上の Zabbix を業務の監視基盤として"
                    "使うことは想定していない（Windows のログオフ・再起動・WSL の停止で監視が止まるため）。", "warn")

    D.h(doc, 2, "1.4　記載内容の確からしさについて")
    D.body(doc, "本書の記載には、実際にこの端末で実行して確認した内容と、"
                "公開ドキュメントに基づいて記載した手順が混在する。区別のため次の印を付す。")
    D.add_table(doc,
        ["印", "意味"],
        [
            ["【実測】", "2026年9月22日にこの端末（Windows 11 Pro 10.0.26300）で実際に実行し、\n結果を確認したもの"],
            ["【文献】", "Microsoft Learn または Zabbix 公式ドキュメントの記載に基づくもの。\nこの端末では未実行"],
            ["【一般】", "一般的な手順・慣行として記載したもの。出典を特定していない"],
        ], [1.2, 7.0], size=8.5)
    D.add_note(doc, "第9章（WSL 上への Zabbix の構築）は、2026年9月22日にこの端末で実際に通して"
                    "確認した【実測】である。実測の結果は第9.11 節にまとめ、"
                    "途中で判明した誤りは本文を修正したうえで、つまずいた箇所を"
                    "第9.6 節の注記と第14章に反映してある。\n"
                    "第11章の学習シナリオは、フロントエンドへのログインを伴う操作であり"
                    "未実施の【文献】である。", "note")

    D.h(doc, 2, "1.5　表記規約")
    D.add_table(doc,
        ["表記", "意味"],
        [
            ["PS>", "Windows の PowerShell で実行（管理者権限が必要な場合は明記）"],
            ["$", "WSL 内で一般ユーザーとして実行"],
            ["#", "WSL 内で root として実行（sudo -i または sudo を付ける）"],
            ["<山括弧>", "環境に応じて読み替える値"],
            ["［n］", "付録D 出典一覧の番号"],
        ], [1.4, 6.8], size=8.5)

    # ============================================================ 第2章
    D.h(doc, 1, "第2章　WSL の基礎知識", page_break=True)

    D.h(doc, 2, "2.1　WSL とは")
    D.body(doc, "WSL（Windows Subsystem for Linux）は、Windows 上で Linux ディストリビューションを"
                "動かすための仕組みである。Linux アプリケーションを変更せずにそのまま実行でき、"
                "デュアルブートや従来型の仮想マシンほどの手間がかからない［1］。")

    D.h(doc, 2, "2.2　WSL 1 と WSL 2")
    D.add_table(doc,
        ["観点", "WSL 1", "WSL 2"],
        [
            ["実装方式", "Linux システムコールを Windows カーネルへ変換", "軽量ユーティリティ VM 上で\n本物の Linux カーネルを実行"],
            ["Linux カーネル", "無い（互換レイヤー）", "Microsoft がビルドしたカーネル"],
            ["システムコール互換性", "一部非対応", "完全"],
            ["systemd", "使えない", "使える（設定で有効化）"],
            ["Docker", "実質使えない", "使える"],
            ["Linux 側ファイルの性能", "劣る", "優れる"],
            ["/mnt/c（Windows 側）の性能", "優れる", "劣る（9P / VirtioFS 経由）"],
            ["ネットワーク", "Windows と同一", "既定では NAT（別 IP）"],
            ["本書での前提", "対象外", "対象"],
        ], [1.8, 3.0, 3.4], size=8.5)
    D.add_note(doc, "Zabbix を動かすには systemd が必要になるため、本書は WSL 2 のみを対象とする。"
                    "既定のバージョンは PS> wsl --set-default-version 2 で設定できる［1］。", "note")

    D.h(doc, 2, "2.3　構成要素")
    D.add_table(doc,
        ["要素", "内容"],
        [
            ["WSL 本体", "wsl.exe とサービス。Microsoft Store 経由で更新される版（Store 版）と、\nWindows に同梱される版（インボックス版）がある［1］"],
            ["軽量ユーティリティ VM", "Hyper-V の仕組みを使った仮想マシン。全ディストリビューションで共有される"],
            ["Linux カーネル", "Microsoft がビルドして配布するカーネル。wsl --update で更新される"],
            ["ディストリビューション", "AlmaLinux、Ubuntu などの Linux 環境。それぞれ独立した仮想ディスク\n（ext4.vhdx）を持つ"],
            ["システムディストリビューション", "WSLg（GUI アプリ表示）などを担う内部用ディストリビューション"],
            ["wsl.conf", "ディストリビューションごとの設定ファイル（/etc/wsl.conf）［2］"],
            [".wslconfig", "WSL 2 全体の設定ファイル（%UserProfile%\\.wslconfig）［2］"],
        ], [2.4, 5.8], size=8.5)

    D.h(doc, 2, "2.4　WSL でできること・できないこと")
    D.add_table(doc,
        ["区分", "内容"],
        [
            ["できる", "・systemd によるサービス管理（設定で有効化）\n"
                    "・Linux 向けパッケージの導入と実行\n"
                    "・Windows 側から localhost 経由で WSL 内のサービスへアクセス\n"
                    "・WSL 内から Windows の実行ファイルの起動（notepad.exe など）\n"
                    "・ディストリビューションの丸ごとエクスポート／インポート\n"
                    "・GUI アプリの表示（WSLg）"],
            ["できない・制約がある", "・SELinux は動作しない（カーネルが対応していない）\n"
                            "・Windows のログオフ・シャットダウンで WSL も停止する\n"
                            "・既定ではアイドル状態が続くと自動停止する\n"
                            "・NAT モードでは WSL の IP アドレスが起動のたびに変わる\n"
                            "・仮想ディスクは自動では縮小しない（削除しても Windows 側の容量が戻らない）\n"
                            "・ハードウェア依存の監視（IPMI、物理ディスクの SMART 等）は試せない"],
        ], [1.6, 6.6], size=8.5)

    D.h(doc, 2, "2.5　学習環境として WSL を使う利点と限界")
    D.add_table(doc,
        ["観点", "利点", "限界"],
        [
            ["準備", "コマンド 1 つで Linux が手に入る", "Windows 11／10 2004 以降が必要［1］"],
            ["やり直し", "エクスポート／インポートで数分で復元できる", "－"],
            ["費用", "追加費用なし", "端末のメモリとディスクを消費する"],
            ["再現性", "本番と同じパッケージ・同じ手順を試せる", "systemd の挙動やネットワークが本番と異なる"],
            ["監視対象", "Windows 端末自身をエージェントで監視できる", "ネットワーク機器や複数台構成は試しにくい"],
            ["常時稼働", "－", "端末の電源状態に依存するため常時監視はできない"],
        ], [1.2, 3.5, 3.5], size=8.5)

    # ============================================================ 第3章
    D.h(doc, 1, "第3章　この端末の環境確認（実測）", page_break=True)
    D.body(doc, "手順に入る前に、この端末の現状を確認した結果を示す。"
                "以下は 2026年9月22日に実際に実行して得た値である【実測】。")

    D.h(doc, 2, "3.1　Windows 側の状態")
    D.add_table(doc,
        ["項目", "確認結果", "確認コマンド"],
        [
            ["Windows のバージョン", "Windows 11 Pro 10.0.26300.9457", "wsl --version の出力に含まれる"],
            ["WSL のバージョン", "2.4.11.0", "wsl --version"],
            ["Linux カーネル", "5.15.167.4-microsoft-standard-WSL2", "wsl --version"],
            ["WSLg", "1.0.65", "wsl --version"],
            ["論理プロセッサ数", "4", "(Get-CimInstance Win32_ComputerSystem)\n.NumberOfLogicalProcessors"],
            ["物理メモリ", "15.8 GB", "(Get-CimInstance Win32_ComputerSystem)\n.TotalPhysicalMemory"],
            [".wslconfig", "存在する（[wsl2] debugConsole=true のみ）", "Get-Content $env:USERPROFILE\\.wslconfig"],
        ], [1.9, 3.0, 3.3], size=8)

    D.h(doc, 2, "3.2　導入済みディストリビューション")
    D.add_table(doc,
        ["名前", "状態", "WSL 版", "インストール先", "備考"],
        [
            ["OracleLinux_9_1", "Stopped", "2", "AppData\\Local\\Packages\\\n3810OracleAmericaInc...", "既定のディストリビューション"],
            ["AlmaLinux-9", "Stopped", "2", "AppData\\Local\\Packages\\\nAlmaLinuxOSFoundation.AlmaLinux9...", "本書で使用する"],
            ["docker-desktop", "Stopped", "2", "AppData\\Local\\Docker\\wsl\\main", "Docker Desktop が使用。\n手を入れないこと"],
        ], [1.6, 0.9, 0.7, 3.0, 2.0], size=8, align_center_cols=(1, 2))

    D.h(doc, 2, "3.3　AlmaLinux-9 の状態")
    D.add_table(doc,
        ["項目", "確認結果", "評価"],
        [
            ["OS", "AlmaLinux 9.5 (Teal Serval)", "RHEL 9 互換。本編と同じ手順が使える"],
            ["カーネル", "5.15.167.4-microsoft-standard-WSL2", "WSL 提供のカーネル"],
            ["PID 1", "systemd", "systemd が有効になっている"],
            ["/etc/wsl.conf", "[boot]\nsystemd=true", "既に systemd が有効化済み"],
            ["既定ユーザー", "root（一般ユーザー未作成）", "第5.3 節で一般ユーザーを作成する"],
            ["割り当てメモリ", "7,834 MB（約 7.65 GiB）", "物理 15.8GB の約 50%。\n.wslconfig の memory 既定値と一致［2］"],
            ["ルートファイルシステム", "/dev/sdc　1,007 GB（使用 976 MB）", "既定の仮想ディスク上限 1TB と一致［2］。\n実使用分だけ Windows 側の容量を消費する"],
        ], [1.8, 3.0, 3.4], size=8)
    D.add_note(doc, "メモリ 7,834MB とディスク 1,007GB は、Microsoft のドキュメントに記載された"
                    "既定値（memory＝Windows の物理メモリの 50%、defaultVhdSize＝1TB）と"
                    "整合していた［2］。すなわち、この端末では .wslconfig による上書きが"
                    "実質的に行われていない状態である。", "note")

    D.h(doc, 2, "3.4　確認に使ったコマンド")
    D.add_code(doc, """PS> wsl --version
PS> wsl --status
PS> wsl --list --verbose
PS> wsl --list --online
PS> Get-Content "$env:USERPROFILE\\.wslconfig"
PS> Get-ChildItem "HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Lxss" |
      ForEach-Object { Get-ItemProperty $_.PSPath } |
      Select-Object DistributionName, BasePath, Version

PS> wsl -d AlmaLinux-9 -- sh -c "cat /etc/os-release | head -4; uname -r; \\
      ps -p 1 -o comm=; cat /etc/wsl.conf; free -m; df -h /" """,
        caption="環境確認コマンド【実測】")

    D.h(doc, 2, "3.5　本書での方針")
    D.add_table(doc,
        ["項目", "方針", "理由"],
        [
            ["使用ディストリビューション", "AlmaLinux-9（導入済みのもの）", "RHEL 9 互換であり、本編（業務用手順書）と\n同じコマンドで学習できる"],
            ["WSL のバージョン", "2.7 系への更新を推奨", "この端末は 2.4.11.0。2026-09-22 時点の\n最新安定版は 2.7.14（2026-09-11 公開）［3］"],
            ["docker-desktop", "触らない", "Docker Desktop が管理している内部用の\nディストリビューションであるため"],
            ["OracleLinux_9_1", "触らない", "既定ディストリビューションだが本書では使わない。\n既定の切り替えは第5.5 節"],
            ["作り直しの方針", "作業前に wsl --export でバックアップを取る", "学習では壊すことが前提。第12章"],
        ], [2.0, 2.6, 3.6], size=8)

    # ============================================================ 第4章
    D.h(doc, 1, "第4章　WSL の導入", page_break=True)
    D.body(doc, "この端末には既に WSL が導入済みであるため、本章の 4.2〜4.4 は"
                "新しい端末で一から用意する場合の手順である。"
                "この端末で必要な作業は 4.5（更新）と 4.6（確認）である。")

    D.h(doc, 2, "4.1　前提条件")
    D.add_table(doc,
        ["項目", "要件", "この端末"],
        [
            ["OS", "Windows 10 バージョン 2004（ビルド 19041）以降、\nまたは Windows 11［1］", "Windows 11 Pro 10.0.26300 → 充足"],
            ["仮想化", "BIOS/UEFI で仮想化支援機能が有効", "WSL 2 が動作しているため有効"],
            ["Windows の機能", "「Linux 用 Windows サブシステム」と\n「仮想マシン プラットフォーム」", "有効（WSL 2 稼働中）"],
            ["権限", "初回導入時のみ管理者権限が必要［1］", "－"],
        ], [1.4, 3.8, 3.0], size=8.5)

    D.h(doc, 2, "4.2　一括導入（新規端末の場合）")
    D.add_code(doc, """rem 管理者として PowerShell を開いて実行する
PS> wsl --install

rem 完了後、Windows を再起動する""", caption="WSL の導入［1］")
    D.body(doc, "このコマンドは、WSL の実行に必要な Windows の機能を有効化し、"
                "既定のディストリビューション（Ubuntu）を導入する［1］。")
    D.add_note(doc, "既に WSL が導入されている端末で wsl --install を実行すると、"
                    "インストールではなくヘルプが表示される。その場合は "
                    "wsl --list --online で一覧を確認し、wsl --install -d <名前> で"
                    "ディストリビューションを追加する［1］。"
                    "進捗が 0.0% から進まない場合は wsl --install --web-download -d <名前> を使う［1］。", "tip")

    D.h(doc, 2, "4.3　機能を個別に有効化する場合")
    D.add_code(doc, """rem 管理者 PowerShell
PS> dism.exe /online /enable-feature ^
      /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
PS> dism.exe /online /enable-feature ^
      /featurename:VirtualMachinePlatform /all /norestart

rem 再起動後、既定を WSL 2 にする
PS> wsl --set-default-version 2""", caption="個別有効化【文献】")

    D.h(doc, 2, "4.4　WSL の更新")
    D.add_code(doc, """PS> wsl --version          rem 現在のバージョンを確認
PS> wsl --update           rem 最新の安定版へ更新
PS> wsl --update --pre-release   rem プレビュー版を試す場合［1］
PS> wsl --shutdown         rem 更新後に一度落として反映させる
PS> wsl --version          rem 再確認""", caption="WSL の更新")
    D.add_table(doc,
        ["項目", "内容"],
        [
            ["この端末の版", "2.4.11.0【実測】"],
            ["最新の安定版", "2.7.14（2026-09-11 公開）［3］"],
            ["更新を勧める理由", "・ミラーモードなど新しいネットワーク機能の安定性向上\n"
                        "・.wslconfig の [general] セクション（instanceIdleTimeout 等）は\n"
                        "　新しい版でのみ利用できる［2］\n"
                        "・不具合修正とセキュリティ修正"],
            ["注意", "Docker Desktop が同居しているため、更新後に Docker Desktop の\n動作も併せて確認すること"],
        ], [1.8, 6.4], size=8.5)

    D.h(doc, 2, "4.5　導入確認")
    D.add_code(doc, """PS> wsl --version
PS> wsl --status
PS> wsl --list --verbose
PS> wsl --list --running       rem 起動中のものだけ表示""", caption="確認コマンド")

    # ============================================================ 第5章
    D.h(doc, 1, "第5章　ディストリビューションの導入", page_break=True)

    D.h(doc, 2, "5.1　選定")
    D.body(doc, "この端末には AlmaLinux-9 が導入済みであるため、本書ではこれを使う。"
                "新規に用意する場合の選択肢は次のとおり。")
    D.add_table(doc,
        ["名前", "内容", "Zabbix 学習での適性"],
        [
            ["AlmaLinux-9", "RHEL 9 互換", "本編と同じ dnf / SELinux 前提の手順が使える。推奨"],
            ["AlmaLinux-10", "RHEL 10 互換", "新しい。Zabbix のパッケージ有無を要確認"],
            ["Ubuntu-24.04", "Ubuntu 24.04 LTS", "apt 系の手順を学びたい場合"],
            ["Ubuntu-26.04", "Ubuntu 26.04 LTS", "新しい。Zabbix 公式リポジトリの対応を要確認"],
            ["OracleLinux_9_5", "Oracle Linux 9.5", "RHEL 互換。この端末には 9.1 が導入済み"],
        ], [1.6, 2.4, 4.2], size=8.5)
    D.add_note(doc, "wsl --list --online で表示される一覧は端末・時期によって変わる。"
                    "この端末では 2026年9月22日時点で AlmaLinux-8/9/10/Kitten-10、Debian、"
                    "Fedora 43/44、SUSE、Ubuntu / 22.04 / 24.04 / 26.04、archlinux、eLxr、"
                    "kali-linux、openSUSE、OracleLinux 7.9/8.10/9.5 が表示された【実測】。", "note")

    D.h(doc, 2, "5.2　導入（新規の場合）")
    D.add_code(doc, """PS> wsl --list --online                 rem 導入できる一覧
PS> wsl --install -d AlmaLinux-9        rem 導入
PS> wsl --install --web-download -d AlmaLinux-9   rem 進まない場合［1］""",
        caption="ディストリビューションの導入［1］")

    D.h(doc, 2, "5.3　一般ユーザーの作成")
    D.body(doc, "この端末の AlmaLinux-9 は root のみで一般ユーザーが作成されていない【実測】。"
                "学習であっても、sudo を使う流れを本番と揃えるため一般ユーザーを作っておく。")
    D.add_code(doc, """PS> wsl -d AlmaLinux-9 -u root

# useradd -m -G wheel zbxadmin
# passwd zbxadmin
# id zbxadmin

# 既定ユーザーとして設定する
# vi /etc/wsl.conf
----------------------------------------
[boot]
systemd=true

[user]
default=zbxadmin
----------------------------------------
# exit

PS> wsl --terminate AlmaLinux-9
PS> wsl -d AlmaLinux-9
$ whoami                # zbxadmin になっていることを確認
$ sudo -l""", caption="一般ユーザーの作成")
    D.add_note(doc, "wsl.conf の [user] default は、Build 18980 以降で利用できる［2］。"
                    "変更を反映するにはディストリビューションを完全に停止する必要がある（第6.3 節）。", "note")

    D.h(doc, 2, "5.4　tar ファイルからの導入")
    D.add_code(doc, """rem エクスポート済みの tar から新しいディストリビューションを作る
PS> wsl --import <新しい名前> <配置先フォルダ> <tarファイル>

rem 例：学習用のコピーを別名で作る
PS> mkdir D:\\wsl\\zbx-lab
PS> wsl --export AlmaLinux-9 D:\\wsl\\alma9-base.tar
PS> wsl --import ZbxLab D:\\wsl\\zbx-lab D:\\wsl\\alma9-base.tar

rem 既定ユーザーを指定して起動
PS> wsl -d ZbxLab -u zbxadmin""", caption="tar からの導入")
    D.add_note(doc, "この方法を使うと、既存の AlmaLinux-9 に手を入れずに"
                    "「Zabbix 学習専用のコピー」を作ることができる。"
                    "既存環境を壊したくない場合はこの手順を勧める。", "tip")

    D.h(doc, 2, "5.5　複数ディストリビューションの扱い")
    D.add_code(doc, """PS> wsl --list --verbose             rem 一覧と状態（* が既定）
PS> wsl --set-default AlmaLinux-9    rem 既定を変更
PS> wsl -d AlmaLinux-9               rem 一時的に指定して起動
PS> wsl -d AlmaLinux-9 -u root       rem ユーザーを指定して起動
PS> wsl --terminate AlmaLinux-9      rem 個別に停止
PS> wsl --shutdown                   rem 全て停止（VM ごと落とす）
PS> wsl --unregister <名前>          rem 登録解除（データは消える）""",
        caption="ディストリビューションの操作")
    D.add_note(doc, "wsl --unregister は仮想ディスクごと削除する。取り消しできないため、"
                    "実行前に wsl --export でバックアップを取ること（第12章）。", "warn")

    # ============================================================ 第6章
    D.h(doc, 1, "第6章　WSL の設定", page_break=True)

    D.h(doc, 2, "6.1　2 つの設定ファイル")
    D.add_table(doc,
        ["項目", "/etc/wsl.conf", "%UserProfile%\\.wslconfig"],
        [
            ["適用範囲", "そのディストリビューションのみ", "WSL 2 全体（全ディストリビューション）"],
            ["置き場所", "ディストリビューションの中", "Windows 側のユーザープロファイル"],
            ["対象", "WSL 1 / WSL 2 の両方", "WSL 2 のみ"],
            ["設定できること", "起動時の動作、ドライブの自動マウント、\nネットワーク、相互運用、既定ユーザー、systemd",
             "VM のメモリ・CPU・スワップ、ネットワークモード、\nカーネル、機能の有効化"],
        ], [1.4, 3.4, 3.4], size=8.5, caption="表6-1　設定ファイルの違い［2］")

    D.h(doc, 2, "6.2　/etc/wsl.conf の主な設定")
    D.add_table(doc,
        ["セクション", "キー", "既定", "内容"],
        [
            ["[boot]", "systemd", "false", "systemd を init プロセスとして有効化する。\nWSL 2 のみ。Windows 11 / Server 2022 で利用可"],
            ["[boot]", "command", "なし", "起動時に root で実行するコマンド"],
            ["[boot]", "initTimeout", "10000", "systemd の初期化を待つミリ秒数"],
            ["[boot]", "protectBinfmt", "true", "systemd 有効時に WSL がユニットを生成しないようにする"],
            ["[user]", "default", "初回作成ユーザー", "既定で使用するユーザー"],
            ["[automount]", "enabled", "true", "C: などを /mnt 配下へ自動マウントする"],
            ["[automount]", "root", "/mnt/", "マウント先のディレクトリ"],
            ["[automount]", "options", "なし", "DrvFs のマウントオプション（uid、gid、umask、\nmetadata、case など）"],
            ["[automount]", "mountFsTab", "true", "/etc/fstab を処理する"],
            ["[automount]", "cgroups", "v2", "マウントする cgroup 階層（v1 / v2）"],
            ["[network]", "generateHosts", "true", "/etc/hosts を自動生成する"],
            ["[network]", "generateResolvConf", "true", "/etc/resolv.conf を自動生成する"],
            ["[network]", "hostname", "Windows のホスト名", "WSL 内でのホスト名"],
            ["[interop]", "enabled", "true", "WSL から Windows の実行ファイルを起動できるようにする"],
            ["[interop]", "appendWindowsPath", "true", "$PATH に Windows のパスを追加する"],
            ["[time]", "useWindowsTimezone", "true", "Windows のタイムゾーンに同期する"],
            ["[gpu]", "enabled", "true", "GPU へのアクセスを許可する"],
        ], [1.3, 1.8, 1.2, 4.0], size=7.5, mono_cols=(1,),
        caption="表6-2　wsl.conf の設定項目［2］")

    D.h(doc, 2, "6.3　「8 秒ルール」")
    D.add_note(doc, "設定ファイルを変更しても、そのディストリビューションが完全に停止して"
                    "再起動するまで反映されない。全てのシェルを閉じてから停止まで概ね 8 秒かかる［2］。"
                    "確実に反映させるには PS> wsl --shutdown（全停止）または "
                    "PS> wsl --terminate <名前>（個別停止）を実行してから起動し直す。"
                    "PS> wsl --list --running で「実行中のディストリビューションはありません」と"
                    "表示されれば停止済みである［2］。", "warn")

    D.h(doc, 2, "6.4　%UserProfile%\\.wslconfig の主な設定")
    D.add_table(doc,
        ["セクション", "キー", "既定", "内容"],
        [
            ["[wsl2]", "memory", "Windows の物理メモリの 50%", "VM に割り当てるメモリ量"],
            ["[wsl2]", "processors", "Windows の論理プロセッサ数と同数", "VM に割り当てる論理プロセッサ数"],
            ["[wsl2]", "swap", "メモリの 25%（GB 単位に切り上げ）", "スワップ容量。0 で無効"],
            ["[wsl2]", "swapFile", "%Temp%\\swap.vhdx", "スワップ用仮想ディスクのパス"],
            ["[wsl2]", "localhostForwarding", "true", "WSL 内のポートを Windows の localhost から\n接続できるようにする。ミラーモードでは無視される"],
            ["[wsl2]", "networkingMode", "NAT", "none / nat / bridged（非推奨）/ mirrored / consomme"],
            ["[wsl2]", "firewall", "true", "Windows ファイアウォールの規則を WSL の通信にも適用"],
            ["[wsl2]", "dnsTunneling", "true", "DNS 要求のプロキシ方法を変更"],
            ["[wsl2]", "autoProxy", "true", "Windows の HTTP プロキシ設定を WSL へ反映"],
            ["[wsl2]", "nestedVirtualization", "true", "WSL 2 の中で入れ子の VM を動かす"],
            ["[wsl2]", "vmIdleTimeout", "60000", "VM がアイドル状態になってから停止するまでのミリ秒"],
            ["[wsl2]", "defaultVhdSize", "1TB", "仮想ディスクの上限サイズ"],
            ["[wsl2]", "guiApplications", "true", "WSLg による GUI アプリ表示"],
            ["[wsl2]", "debugConsole", "false", "起動時に dmesg を表示するコンソールを開く"],
            ["[general]", "instanceIdleTimeout", "15000", "ディストリビューションがアイドル状態になってから\n停止するまでのミリ秒。-1 で自動停止を無効化"],
            ["[general]", "distributionInstallPath", "%LocalAppData%\\wsl", "新規導入先の既定フォルダ"],
            ["[experimental]", "autoMemoryReclaim", "dropCache", "未使用メモリの回収方法\n（disabled / gradual / dropCache）"],
            ["[experimental]", "sparseVhd", "false", "新規作成する仮想ディスクをスパースにする"],
            ["[experimental]", "hostAddressLoopback", "false", "ミラーモード時、ホストの IP 経由での\n相互接続を許可する"],
            ["[experimental]", "ignoredPorts", "なし", "ミラーモード時、Windows 側で使用中でも\nLinux 側でバインドを許可するポート"],
        ], [1.5, 2.2, 1.9, 3.8], size=7.5, mono_cols=(1,),
        caption="表6-3　.wslconfig の設定項目［2］")
    D.add_note(doc, "memory や swap などのサイズは既定の単位がバイトであり、"
                    "8GB のように単位を付けて書く［2］。パスを書くキーでは"
                    "バックスラッシュを 2 つ重ねる（C:\\\\temp\\\\swap.vhdx）。"
                    "[wsl2] の一部の項目は Windows 11 でのみ利用できる［2］。", "note")

    D.h(doc, 2, "6.5　この端末向けの設定例")
    D.add_code(doc, """# %UserProfile%\\.wslconfig
# 物理 16GB・4 論理プロセッサの端末で、Zabbix 学習環境を動かす想定
[wsl2]
memory=6GB              # 既定は約 7.8GB。Windows 側に余裕を残す
processors=3            # 既定は 4。Windows 側に 1 つ残す
swap=2GB
localhostForwarding=true
debugConsole=true       # 既存の設定を維持（起動時の dmesg を確認できる）

[general]
instanceIdleTimeout=-1  # 学習中に勝手に停止しないようにする（新しい WSL が必要）

[experimental]
autoMemoryReclaim=gradual
sparseVhd=true""", caption="設定例【一般】")
    D.add_code(doc, """# WSL 内：/etc/wsl.conf
[boot]
systemd=true

[user]
default=zbxadmin

[network]
hostname=zbx-lab

[interop]
enabled=true
appendWindowsPath=true""", caption="wsl.conf の例【一般】")
    D.add_code(doc, """PS> wsl --shutdown
PS> wsl --list --running        rem 停止していることを確認
PS> wsl -d AlmaLinux-9
$ free -m                       rem メモリ割り当てが変わったことを確認
$ nproc
$ hostname""", caption="反映と確認")
    D.add_note(doc, "instanceIdleTimeout は新しい WSL の [general] セクションの項目である［2］。"
                    "この端末の WSL 2.4.11.0 で利用できるかは未確認であり、"
                    "設定しても効かない場合は wsl --update を実行すること。"
                    "なお、認識されないキーがあっても WSL は無視して起動する［2］。", "warn")

    # ============================================================ 第7章
    D.h(doc, 1, "第7章　ネットワークとファイルの連携", page_break=True)

    D.h(doc, 2, "7.1　ネットワークモード")
    D.add_table(doc,
        ["モード", "内容", "WSL の IP", "利点／注意"],
        [
            ["NAT（既定）", "WSL 用の仮想ネットワークを作り、\nNAT で外部へ出る", "Windows と別（起動のたびに変わる）",
             "既定で安定。localhostForwarding により\nWindows から localhost で接続できる"],
            ["mirrored", "Windows のネットワーク\nインタフェースを WSL へ複製する", "Windows と同じ",
             "社内 LAN から WSL へ直接届く。IPv6 も使える。\nWindows 11 22H2 以降が必要［2］"],
            ["consomme", "ユーザー空間のネットワーク\nスタックを使う", "－", "NAT が失敗した場合の代替として\n自動的に使われることがある［2］"],
            ["none", "ネットワークを接続しない", "－", "オフライン検証用"],
            ["bridged", "既存の仮想スイッチへブリッジ", "LAN のアドレス", "WSL 2.4.5 以降は非推奨［2］"],
        ], [1.2, 2.6, 1.8, 2.6], size=8, caption="表7-1　networkingMode［2］")

    D.h(doc, 2, "7.2　Windows から WSL のサービスへ接続する")
    D.body(doc, "NAT モードでは localhostForwarding（既定 true）により、"
                "WSL 内で待ち受けているポートへ Windows 側から localhost で接続できる［2］。"
                "第9章で Zabbix のフロントエンドを 8080 で動かすと、"
                "Windows のブラウザから http://localhost:8080/ でアクセスできる。")
    D.add_code(doc, """rem WSL の IP アドレスを確認する（NAT モードでは毎回変わる）
PS> wsl -d AlmaLinux-9 -- ip -br addr show eth0

rem Windows 側から待ち受けを確認
PS> Test-NetConnection -ComputerName localhost -Port 8080

rem WSL 内で待ち受け状況を確認
$ ss -ltnp""", caption="接続確認")
    D.add_note(doc, "localhostForwarding が効くのは「WSL 内でワイルドカード（0.0.0.0）または "
                    "localhost にバインドされたポート」である［2］。"
                    "サービスが 127.0.0.1 のみで待ち受けている場合でも転送されるが、"
                    "特定の IP にだけバインドしている場合は届かない。"
                    "nginx の listen を 8080;（アドレス指定なし）にしておくこと。", "tip")

    D.h(doc, 2, "7.3　他の PC から WSL のサービスへ接続する")
    D.add_table(doc,
        ["方法", "手順", "注意"],
        [
            ["ミラーモードを使う", ".wslconfig に networkingMode=mirrored を設定", "Windows 11 22H2 以降が必要［2］。\nWindows 側と同じポートが使えなくなる場合がある"],
            ["ポートプロキシを設定する", "netsh interface portproxy でWindows のポートを\nWSL の IP へ転送する",
             "NAT モードでは WSL の IP が変わるため、\n起動のたびに設定し直す必要がある"],
            ["何もしない", "学習用途では Windows 端末内からのみ使う", "本書ではこれを前提とする"],
        ], [1.8, 3.4, 3.0], size=8.5)
    D.add_code(doc, """rem ポートプロキシの例（管理者 PowerShell）【一般】
PS> $ip = (wsl -d AlmaLinux-9 -- hostname -I).Trim().Split()[0]
PS> netsh interface portproxy add v4tov4 `
      listenport=8080 listenaddress=0.0.0.0 `
      connectport=8080 connectaddress=$ip
PS> netsh advfirewall firewall add rule name="WSL Zabbix 8080" `
      dir=in action=allow protocol=TCP localport=8080

rem 確認と削除
PS> netsh interface portproxy show v4tov4
PS> netsh interface portproxy delete v4tov4 listenport=8080 listenaddress=0.0.0.0""",
        caption="ポートプロキシ")

    D.h(doc, 2, "7.4　WSL から Windows へ")
    D.add_code(doc, """$ notepad.exe                 # Windows のアプリを起動できる
$ explorer.exe .              # 現在のディレクトリをエクスプローラーで開く
$ powershell.exe -c "Get-Date"
$ cmd.exe /c ver

# Windows 側のホスト名・IP
$ cat /etc/resolv.conf        # NAT モードではホスト側の DNS が書かれる""",
        caption="相互運用")

    D.h(doc, 2, "7.5　ファイルシステムの連携")
    D.add_table(doc,
        ["経路", "書き方", "性能", "用途"],
        [
            ["WSL → Windows", "/mnt/c/Users/<ユーザー>/...", "遅い（DrvFs 経由）", "Windows 側のファイルを参照するとき"],
            ["Windows → WSL", "\\\\wsl$\\AlmaLinux-9\\home\\...\nまたは \\\\wsl.localhost\\...", "遅い",
             "Windows 側のエディタで WSL 内のファイルを編集するとき"],
            ["WSL 内のみ", "/home/... /var/... など", "速い", "Zabbix のデータ・DB はここに置く"],
        ], [1.6, 3.2, 1.4, 2.6], size=8.5)
    D.add_note(doc, "PostgreSQL のデータディレクトリを /mnt/c 配下に置いてはいけない。"
                    "性能が大きく劣るうえ、パーミッションの扱いが Linux と異なるため"
                    "データベースが正常に動作しない。WSL 内のファイルシステムに置くこと。", "warn")

    # ============================================================ 第8章
    D.h(doc, 1, "第8章　Linux 側の初期設定", page_break=True)
    D.body(doc, "本章は WSL 上の AlmaLinux 9 に対する設定である。"
                "通常のサーバー構築（本編 第7章）と比べて、WSL では不要になる作業と"
                "WSL 固有の作業がある。")

    D.h(doc, 2, "8.1　通常のサーバー構築との違い")
    D.add_table(doc,
        ["作業", "通常のサーバー", "WSL", "理由"],
        [
            ["ディスク分割", "必要", "不要", "仮想ディスク 1 つで動作する"],
            ["固定 IP の設定", "必要", "不要（できない）", "WSL が管理する。NAT モードでは毎回変わる"],
            ["ホスト名", "hostnamectl", "wsl.conf の [network] hostname", "hostnamectl は再起動で戻る"],
            ["時刻同期（chrony）", "必要", "不要", "Windows のタイムゾーン・時刻に同期される［2］"],
            ["SELinux", "Enforcing で運用", "動作しない", "WSL のカーネルが SELinux を有効にしていない"],
            ["firewalld", "必要", "原則不要", "外部から直接到達しない。導入すると\n通信が通らず学習の妨げになりやすい"],
            ["SSH の設定", "必要", "不要", "wsl コマンドで直接入れる"],
            ["systemd", "既定で有効", "wsl.conf で有効化が必要", "既定は無効［2］。この端末では有効化済み【実測】"],
        ], [1.5, 1.9, 2.1, 2.7], size=8)

    D.h(doc, 2, "8.2　systemd の確認")
    D.add_code(doc, """$ cat /etc/wsl.conf
[boot]
systemd=true

$ ps -p 1 -o comm=
systemd

$ systemctl list-unit-files --type=service | head
$ systemctl is-system-running        # running または degraded""",
        caption="systemd の確認【実測】")
    D.add_note(doc, "systemctl is-system-running が degraded を返すことがある。"
                    "WSL では一部のユニット（ハードウェア関連、ネットワーク管理）が"
                    "起動に失敗するためで、Zabbix の動作に影響しないことが多い。"
                    "失敗しているユニットは systemctl --failed で確認できる。", "note")

    D.h(doc, 2, "8.3　パッケージの更新と基本ツール")
    D.add_code(doc, """# dnf -y update
# dnf install -y vim-enhanced tar wget curl bash-completion procps-ng \\
                 iproute net-tools lsof

# 確認
$ cat /etc/os-release
$ uname -r""", caption="更新と基本ツール")

    D.h(doc, 2, "8.4　ロケールとタイムゾーン")
    D.add_code(doc, """# 日本語ロケールを使う場合
# dnf install -y glibc-langpack-ja
# localectl set-locale LANG=ja_JP.UTF-8

# タイムゾーンの確認（WSL は Windows に同期する）
$ date
$ timedatectl

# Windows と切り離して固定したい場合は wsl.conf に次を書く
# [time]
# useWindowsTimezone=false
# その後 timedatectl set-timezone Asia/Tokyo""", caption="ロケールとタイムゾーン［2］")

    D.h(doc, 2, "8.5　SELinux の扱い")
    D.add_code(doc, """$ getenforce
# → "Disabled" と返るか、コマンド自体が存在しない

$ sestatus 2>/dev/null || echo "SELinux は利用できません" """,
        caption="SELinux の確認")
    D.add_note(doc, "WSL では SELinux が動作しないため、本編で扱った "
                    "「SELinux の拒否ログを見る」「ポリシーを追加する」といった作業は学習できない。"
                    "zabbix-selinux-policy パッケージを導入しても効果は無いが、害も無い。"
                    "本書では導入対象から外す。SELinux の挙動を学びたい場合は、"
                    "仮想マシン（Hyper-V、VirtualBox 等）に AlmaLinux を入れる必要がある。", "warn")

    D.h(doc, 2, "8.6　ファイアウォール")
    D.body(doc, "WSL の中は Windows 端末の内側であり、学習環境では firewalld を導入しない方が"
                "切り分けが簡単になる。もし導入済みで通信が通らない場合は、"
                "一時的に停止して切り分ける。")
    D.add_code(doc, """# 導入されているか確認
$ systemctl status firewalld 2>/dev/null || echo "未導入"

# 導入済みで学習の妨げになる場合
# systemctl disable --now firewalld""", caption="firewalld の確認")

    D.h(doc, 2, "8.7　WSL 起動時に自動でサービスを開始する")
    D.add_table(doc,
        ["方法", "内容", "備考"],
        [
            ["systemd の enable", "systemctl enable <サービス>", "WSL のディストリビューションが起動すれば\n自動的に開始される"],
            ["wsl.conf の [boot] command", "起動時に root で任意のコマンドを実行［2］", "systemd を使わない場合の代替"],
            ["Windows のタスクスケジューラ", "ログオン時に wsl -d <名前> -u root /bin/true を実行",
             "Windows 起動後に WSL を自動で立ち上げたい場合【一般】"],
            ["instanceIdleTimeout=-1", "アイドルによる自動停止を無効化［2］", "学習中に勝手に止まるのを防ぐ"],
        ], [2.2, 3.2, 2.8], size=8.5)
    D.add_code(doc, """rem タスクスケジューラ用のコマンド例【一般】
rem プログラム: C:\\Windows\\System32\\wsl.exe
rem 引数      : -d AlmaLinux-9 -u root /bin/true
rem トリガー  : ログオン時

rem 手動で確認する場合
PS> wsl -d AlmaLinux-9 -u root /bin/true
PS> wsl --list --running""", caption="自動起動")
