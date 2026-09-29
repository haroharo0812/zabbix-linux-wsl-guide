# -*- coding: utf-8 -*-
"""成果物2：【学習用】WSL構築とWSL上のZabbix構築・設定・運用手順書"""
import os
import sys
from docx.enum.section import WD_SECTION

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docxlib as D
import doc2_p1
import doc2_p2

TITLE = "【学習用】WSL 構築と WSL 上の Zabbix 構築・設定・運用手順書"
DOCNO = "ZBX-LAB-2026-001"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                   "【学習用】WSL構築とWSL上のZabbix構築・設定・運用手順書.docx")


def main():
    doc = D.new_document(base_size=10)

    D.setup_section(doc.sections[0])
    D.cover(
        doc,
        ["【学習用】", "WSL 構築と WSL 上の", "Zabbix 構築・設定・運用手順書"],
        "Windows 11 端末 1 台で監視基盤を手を動かして学ぶ",
        [
            ("文書番号", DOCNO),
            ("版数", "1.0"),
            ("作成日", "2026年9月22日"),
            ("対象端末", "Windows 11 Pro 10.0.26300"),
            ("実行基盤", "WSL 2 ／ AlmaLinux 9.5"),
            ("対象製品", "Zabbix 7.0 LTS ／ PostgreSQL 16"),
            ("関連文書", "Linux サーバー構築および Zabbix\n構築・設定・運用手順書（ZBX-OPS-2026-001）"),
            ("作成", "導入推進担当"),
        ],
        DOCNO,
        "本書の記載内容は 2026年9月22日時点の環境確認結果と公開情報に基づく",
    )

    D.section_title(doc, "改訂履歴")
    D.add_table(doc, ["版数", "改訂日", "改訂内容", "改訂者"],
                [["1.0", "2026-09-22", "初版作成", "導入推進担当"],
                 ["", "", "", ""],
                 ["", "", "", ""]],
                [0.8, 1.4, 4.6, 1.2], size=9)

    D.section_title(doc, "学習の進め方")
    D.body(doc, "本書は前から順に実施することを想定している。"
                "第11章の学習シナリオが本書の中心であり、"
                "第1章〜第10章はそこへ到達するための準備である。", first_indent=False)
    D.add_table(doc, ["読み方", "対象の章", "目安時間"],
                [["WSL の仕組みを理解する", "第1章〜第3章", "1 時間"],
                 ["WSL を用意して設定する", "第4章〜第8章", "2 時間"],
                 ["Zabbix を構築して画面を開く", "第9章〜第10章", "2 時間"],
                 ["監視設定から通知までを体験する", "第11章（シナリオ 1〜14）", "6 時間程度"],
                 ["壊して戻す・維持する", "第12章〜第13章", "1 時間"],
                 ["詰まったときに引く", "第14章、付録A", "－"]],
                [3.2, 2.8, 1.4], size=9, align_center_cols=(2,))
    D.add_note(doc, "本書で構築するのは学習環境である。"
                    "業務の監視基盤を構築する場合は、関連文書"
                    "「Linux サーバー構築および Zabbix 構築・設定・運用手順書"
                    "（ZBX-OPS-2026-001）」を使用すること。", "note")

    D.section_title(doc, "目次")
    D.add_toc(doc, "1-2")

    s2 = doc.add_section(WD_SECTION.NEW_PAGE)
    D.setup_section(s2, header_text=(TITLE, DOCNO),
                    footer_text=DOCNO, restart_page_number=1)

    doc2_p1.build(doc)
    doc2_p2.build(doc)

    D.fix_settings(doc)
    D.enable_update_fields(doc)

    core = doc.core_properties
    core.title = TITLE
    core.subject = "WSL 2 上での Zabbix 7.0 LTS 学習環境の構築"
    core.category = DOCNO
    core.comments = "2026-09-22 作成"

    out = os.path.abspath(OUT)
    doc.save(out)
    print("saved:", out)
    return out


if __name__ == "__main__":
    main()
