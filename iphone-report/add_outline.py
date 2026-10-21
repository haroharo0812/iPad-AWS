"""Add a PDF outline (bookmarks) for the 25 sections and report internal link count.
Usage: python add_outline.py in.pdf out.pdf
"""
import re
import sys

import pypdfium2 as pdfium
from pypdf import PdfReader, PdfWriter

TITLES = {
    1: "表紙",
    2: "結論: 差分は「送信元が VPN プール IP」と「iPad 向け設定」だけ",
    3: "事象と構成: 確認済みの事実と、未確認の点",
    4: "そもそも論①: 社内 PC は何を通って AWS に届いているか",
    5: "そもそも論②: iPad はどこが違うか ― 5 つの関門",
    6: "接続が成立する 3 つの条件と、崩れたときの見え方",
    7: "Safari の文言で、失敗した層を見分ける",
    8: "15 分で要因の所在を確定する切り分けフロー",
    9: "名前解決の経路と、iPad だけ失敗する落とし穴",
    10: "復路(EC2 → iPad)が通るための 5 つの関門",
    11: "要因ランキング",
    12: "GlobalProtect / 社内 FW 側: 確認と設定の箇所",
    13: "AWS 側: 確認と設定の箇所",
    14: "iPad / MDM 側: VPN プロファイルの種別と Safari Domains",
    15: "ACM の役割: 別アプリの構成の推定と注意点",
    16: "推奨構成(案)",
    17: "追加リソースの月額試算(東京)",
    18: "算出根拠と前提",
    19: "次のアクション(担当別)",
    20: "参考 URL(1/6): GlobalProtect の経路・DNS・ゾーン",
    21: "参考 URL(2/6): GlobalProtect の CLI・IP Pool・MDM 配布",
    22: "参考 URL(3/6): HIP・Apple / MDM の VPN 仕様・Direct Connect",
    23: "参考 URL(4/6): VPC ルーティング・SG / NACL・診断ツール",
    24: "参考 URL(5/6): DNS・Apple の証明書と Safari",
    25: "参考 URL(6/6): ACM・料金ページ・Price List・Safari 文言",
}

src, dst = sys.argv[1], sys.argv[2]
doc = pdfium.PdfDocument(src)
first_page = {1: 0}
toc_page = None
for i in range(len(doc)):
    text = doc[i].get_textpage().get_text_range()
    head = text[:200]
    if toc_page is None and "目次" in head and "構成" in head:
        toc_page = i
    for m in re.finditer(r"(\d{2}) / 25", text):
        n = int(m.group(1))
        if 2 <= n <= 25 and n not in first_page:
            first_page[n] = i
doc.close()

reader = PdfReader(src)
writer = PdfWriter(clone_from=reader)
writer.add_outline_item("表紙", 0)
if toc_page is not None:
    writer.add_outline_item("目次", toc_page)
for n in range(2, 26):
    if n in first_page:
        writer.add_outline_item(f"{n:02d}. {TITLES[n]}", first_page[n])
writer.add_metadata({"/Title": "iPad→AWS Webアプリ接続 調査報告(iPhone 閲覧用)", "/Author": "調査報告 2026-10-21"})
with open(dst, "wb") as f:
    writer.write(f)

links = 0
for page in PdfReader(dst).pages:
    for a in page.get("/Annots", []) or []:
        obj = a.get_object()
        if obj.get("/Subtype") == "/Link":
            links += 1
missing = [n for n in range(2, 26) if n not in first_page]
print("pages:", len(reader.pages), "toc_page:", toc_page, "sections found:", len(first_page), "missing:", missing, "link annots:", links)
print("section->page:", {n: p + 1 for n, p in sorted(first_page.items())})
