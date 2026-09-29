# -*- coding: utf-8 -*-
"""成果物1：Linuxサーバー構築およびZabbix構築・設定・運用手順書"""
import os
import sys
from docx.enum.section import WD_SECTION

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docxlib as D
import doc1_p1
import doc1_p2
import doc1_p3

TITLE = "Linux サーバー構築および Zabbix 構築・設定・運用手順書"
DOCNO = "ZBX-OPS-2026-001"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                   "Linuxサーバー構築とZabbix構築・設定・運用手順書.docx")


def main():
    doc = D.new_document(base_size=10)

    # ---- 表紙（セクション1：ヘッダー／フッターなし）
    D.setup_section(doc.sections[0])
    D.cover(
        doc,
        ["Linux サーバー構築および", "Zabbix 構築・設定・運用手順書"],
        "監視基盤の設計・構築・監視設計・運用・バージョンアップまで",
        [
            ("文書番号", DOCNO),
            ("版数", "1.0"),
            ("作成日", "2026年9月22日"),
            ("対象製品", "Zabbix 7.0 LTS"),
            ("対象OS", "RHEL 9 系 / Ubuntu 24.04 LTS"),
            ("対象データベース", "PostgreSQL 16 / MySQL 8.0"),
            ("作成", "導入推進担当"),
        ],
        DOCNO,
        "本書の記載内容は 2026年9月22日時点の公開情報に基づく",
    )

    # ---- 改訂履歴・本書の読み方（セクション1 内、目次には載せない）
    D.section_title(doc, "改訂履歴")
    D.add_table(doc, ["版数", "改訂日", "改訂内容", "改訂者"],
                [["1.0", "2026-09-22", "初版作成", "導入推進担当"],
                 ["", "", "", ""],
                 ["", "", "", ""]],
                [0.8, 1.4, 4.6, 1.2], size=9)

    D.section_title(doc, "本書の読み方")
    D.body(doc, "本書は通読を前提としていない。目的に応じて次のように読み進めることを想定している。",
           first_indent=False)
    D.add_table(doc, ["目的", "読む章"],
                [["これから新規に監視基盤を構築する", "第1章 → 第4章 → 第5章〜第12章（順に実施）→ 第13章〜第15章"],
                 ["既存環境の運用を引き継ぐ", "第2章 → 第11章 → 第20章 → 第22章"],
                 ["監視項目・通知を設計する", "第13章 → 第14章 → 第15章"],
                 ["サイジングを検討する", "第4章 → 第11.3 節 → 第20.4 節"],
                 ["バージョンアップを計画する", "第3章 → 第21章"],
                 ["障害を調査する", "第22章 → 第20.2 節"]],
                [2.4, 5.8], size=9)
    D.add_note(doc, "本書に記載したコマンドをそのまま本番環境で実行しないこと。"
                    "必ず検証環境で動作を確認し、自組織の標準手順との整合を取ったうえで適用する。", "warn")

    # ---- 目次
    D.section_title(doc, "目次")
    D.add_toc(doc, "1-2")

    # ---- 本文（セクション2：ヘッダー／フッターあり、ページ番号1から）
    s2 = doc.add_section(WD_SECTION.NEW_PAGE)
    D.setup_section(s2, header_text=(TITLE, DOCNO),
                    footer_text=DOCNO, restart_page_number=1)

    doc1_p1.build(doc)
    doc1_p2.build(doc)
    doc1_p3.build(doc)

    D.fix_settings(doc)
    D.enable_update_fields(doc)

    core = doc.core_properties
    core.title = TITLE
    core.subject = "Zabbix 7.0 LTS 構築・設定・運用"
    core.category = DOCNO
    core.comments = "2026-09-22 作成"

    out = os.path.abspath(OUT)
    doc.save(out)
    print("saved:", out)
    return out


if __name__ == "__main__":
    main()
