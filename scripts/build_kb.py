#!/usr/bin/env python3
"""
构建结构化 Markdown 知识库 (/Users/feic/Desktop/WB/docs/) 及站点数据清单 (data/manifest.json)
整合：
- Sphinm/buffett-letters (1956–2025 98 篇中文全文 + 索引)
- gptwang/WarrenBuffett (MIT, 1957–2024 83 篇英文原文 Markdown)
- berkshirehathaway.com 官方 2025–2026 终章一手文献（英文原文 + 完整中文翻译）
- data/chronicle.json (1956–2026 逐年时代档案与官方业绩)
"""
import json
import os
import re
import shutil

ROOT = "/Users/feic/Desktop/WB"
SRC_SPHINM = os.path.join(ROOT, "_sources/sphinm")
SRC_GPTWANG = os.path.join(ROOT, "_sources/gptwang")
SRC_OFFICIAL = os.path.join(ROOT, "_sources/official_txt")
DOCS_DIR = os.path.join(ROOT, "docs")
DATA_DIR = os.path.join(ROOT, "data")

# 2026 三份终章一手文献的忠实中文全译
ZH_2026_SEP18 = """# 2026年9月18日 退任董事长致股东信

> **发布日期**：2026年9月18日（内布拉斯加州奥马哈）  
> **官方出处**：Berkshire Hathaway Inc. News Release (`sep1826.pdf`)

---

## 伯克希尔·哈撒韦公司新闻稿

伯克希尔·哈撒韦公司今日宣布，为表彰沃伦·E·巴菲特（Warren E. Buffett）对公司及股东所作出的非凡贡献，任命其为**名誉董事长（Chairman Emeritus）**，即时生效。作为名誉董事长，巴菲特先生将继续担任董事会成员，并继续提供其宝贵的判断与见解。依照公司长期以来的接班计划，董事会选举自 1993 年起担任伯克希尔董事的**霍华德·G·巴菲特（Howard G. Buffett）**出任董事会主席。苏珊·L·德克尔（Susan L. Decker）继续担任首席独立董事。

首席执行官格雷格·阿贝尔（Greg Abel）代表全体董事会成员表示：“沃伦对伯克希尔及其股东的影响，在美国商业史上无与伦比。沃伦建立的企业文化和他所倡导的价值观将继续作为伯克希尔的核心，而霍华德将成为这些文化与价值观的守护者。”

---

## 沃伦·巴菲特致各位股东的信

致各位股东：

伯克希尔拥有一个非凡的股东群体。从一开始，查理和我就一直在寻找以“数十年”而非“季度”为单位思考问题的所有者，而我们非常幸运地找到了你们当中的许多人。

最近，我与家人和朋友一起庆祝了我的 96 岁生日，其中包括我的一位刚刚满周岁的曾孙。如今，他走起路来可比我快多了。

我自 1965 年起为伯克希尔效力。六十余年过去了，我依然拥有着全世界最棒的工作。在我这个年纪，没多少人能说出这样的话，而且我对公司的未来从未像现在这样充满信心。

这其中很大一部分原因在于格雷格（格雷格·阿贝尔）。从一开始我对他的期望就高入云霄，而他超越了我的所有期待。他在方方面面都已全面担起首席执行官的重任。相当长一段时间以来，所有重要决策都由他作出，而我对其中任何一项都无需再作第二次思量。

因此，现在正是完成交棒的合适时机。我将改任名誉董事长，并继续留任董事。我的儿子霍华德将接替我出任董事长。

霍华德已经担任了 33 年的伯克希尔董事。这比我 34 岁接掌帅印前的学徒期还要长。**格雷格负责经营公司；霍华德负责守护公司的文化与价值观——这两者的价值，远超我们资产负债表上的任何一项资产。** 请把霍华德看作股东们拥有的一份保险单，我们都希望永远不需要动用它。

霍华德深爱伯克希尔，我们的全体董事也是如此。过去没有、将来也不会有任何一家公司比伯克希尔更以股东利益为重。

担任你们的董事长是我一生的荣幸，我从未将你们的信任视为理所当然。**时间老人总是赢家。不过，他对我格外宽厚。** 他给了我机会，让我亲眼见证伯克希尔走到今天这个我对未来无比笃定的时刻。公司已托付给极其可靠的人，我期待继续作为一名股东，与你们并肩同行。

**沃伦·E·巴菲特**  
2026年9月18日
"""

ZH_2026_NOV16 = """# 2026年11月16日 最后的感恩节信

> **发布日期**：2026年11月16日（内布拉斯加州奥马哈，距逝世仅 15 天）  
> **官方出处**：Berkshire Hathaway Inc. News Release (`nov1626.pdf`)

---

## 伯克希尔·哈撒韦公司新闻稿

今日，名誉董事长沃伦·E·巴菲特（Warren E. Buffett）将 6,150 股 A 类股转换为 9,225,000 股 B 类股，并将其捐赠给四家家族基金会：苏珊·汤普森·巴菲特基金会获赠 3,690,000 股，舍伍德基金会、霍华德·G·巴菲特基金会及诺沃基金会各获赠 1,845,000 股。完成此次捐赠后，巴菲特先生仍持有 182,140 股 A 类股及 1,162 股 B 类股。

---

## 巴菲特先生的感恩节寄语

“今天的捐赠与我此前阐述的计划完全一致。我持有的全部伯克希尔股份都将捐给这四家基金会，目标是让每年的慈善拨款逐年增长。这一目标的实现，将在很大程度上取决于从现在到目标日期之间的股市状况。几十年来，我的孩子们一直深思熟虑地将资金投入值得支持的事业，我对他们的能力与忠诚百分之百信任。

今年九月，大家已经听我充分表达过对伯克希尔的信心。这份信心一如既往地坚定，因此我将今年的感恩节寄语写得简短一些，只强调去年提到过的一个想法。

**去年感恩节我写过，善良无需成本，却也无价。一年之后，我只想补充一句：善良会不断复利，而且它的回报率比查理和我买过的任何东西都要高。**

查理和我都曾从几位良师益友那里获得过无法估量、不求回报的恩惠，比如本·格雷厄姆（Ben Graham）、乔·罗森菲尔德（Joe Rosenfield）和汤姆·墨菲（Tom Murphy）。正因如此，我们不仅收获了巨大的繁荣，也得以将所受的恩惠传递给更多人。

我一生中的许多好运，都来自那些对我心怀善意、却不求任何回报的人。我由衷感激他们中的每一个人。

**这个感恩节，请去感谢你生命中那样一位无私付出的人吧。更好的做法是：让自己也成为别人生命中的那样一位恩人。**”
"""

ZH_2026_DEC01 = """# 2026年12月1日 官方讣告与悼文：《沃伦·巴菲特：伟大的美国人》

> **发布日期**：2026年12月1日（内布拉斯加州奥马哈）  
> **官方出处**：Berkshire Hathaway Inc. News Release (`dec0126.pdf`)

---

## 伯克希尔·哈撒韦公司官方公告

伯克希尔·哈撒韦公司沉痛宣布，公司名誉董事长沃伦·E·巴菲特（Warren E. Buffett）于今日安详辞世，享年 96 岁。我们谨代表伯克希尔董事会及管理团队，向巴菲特家族全体成员、沃伦遍布世界各地的挚友与同仁，以及受他启发和鼓舞的千百万人，致以最深切的哀悼。

伯克希尔董事会主席霍华德·巴菲特（Howard Buffett）表示：“今天，我们的家庭失去了一位父亲、祖父和曾祖父，他的教诲、幽默与沉稳的陪伴塑造了我们的生命，其意义远超他的公众成就。伯克希尔和整个世界失去了一位对无数人意义非凡的伟人。在家人和朋友之外，父亲最热爱的莫过于伯克希尔，他深深挂念着公司在他离开后能否继续蓬勃发展。正如父亲在 2026 年 9 月退任董事长时所说，公司已经托付给了最可靠的人。”

---

## 格雷格·阿贝尔悼文：沃伦·巴菲特，伟大的美国人

历史会将沃伦铭记为有史以来最伟大的投资者。而那些亲身认识他、或通过他的信件走近他的人，则会铭记一种更为稀罕的品质：一个从未停止学习、也从未停止教导他人的人。他的人生，是一个典型的美国故事。

1930 年，美国步入大萧条，沃伦出生于奥马哈。在他两岁生日前，道琼斯工业平均指数一度跌至 41 点。年少时，他买了三股城市服务公司（Cities Service）的股票却卖得太早。那是他终生难忘的一堂耐心课，也第一次显露出：他的性情修养，将比他过人的才智更加珍贵。14 岁那年，靠着送报和最初的投资，他的收入已足够第一次申报所得税——而且他还把自己的自行车费用作为经营成本做了抵扣。

年轻时，他用亲友的资金创办了一家投资合伙企业，不久后便在奥马哈买下了那栋朴素的房子，此生再未搬离。1965 年，他接管了伯克希尔·哈撒韦——当时那只是一家苦苦挣扎的新英格兰纺织厂。从那样一个毫无前景的起点出发，他缔造了美国最伟大的企业之一。

他成就这一切的岁月里，美国历经了战争、衰退与危机，也在健康、科技与机遇上取得了非凡进步。他亲眼见证道琼斯指数突破 50,000 点——正如他常说的，这本身就是“永远不要做空美国”的充分理由。穿越这一切风浪，凭借常识、诚信与历久弥新的乐观主义，他把那家多年未曾缴纳过一分钱所得税的纺织厂，变成了一家缴纳美国历史上最高额企业所得税的巨擘。

沃伦有很多朋友，但商业合伙人只有一个：查理·芒格（Charlie Munger）。他们的友谊跨越了六十余载。沃伦称查理是今日伯克希尔的建筑师，而谦称自己只是总承包商。查理则把功劳归还给沃伦，他在伯克希尔 50 周年纪念信中写道，伯克希尔之所以能建成，是“长期高度信赖一位深思熟虑的领导者，而他不断自我精进，并汇聚了更多与他志同道合的人”。

沃伦总会被卓越的人吸引，卓越的人也同样被他吸引。本·格雷厄姆、乔·罗森菲尔德、汤姆·墨菲、唐·基奥、桑迪·戈特斯曼和小沃尔特·斯科特，只是他众多挚友中的寥寥几位。沃伦选择与自己信任并敬佩的人共事，并且总是毫不吝啬地把功劳归于他人。没有人比他的父亲霍华德获得过他更多的赞誉。在 2025 年股东大会上，沃伦称父亲是“一位了不起的老师”，并分享了他从所有良师身上悟出的道理：“珍惜你遇到的每一个能让你变得更好的人。”

他用一生去偿还这份恩情。曾有人问他希望被后人如何铭记，沃伦选了和他评价父亲时一模一样的词：**老师（Teacher）**。他是一位极其伟大的老师。在一个大多数人都对秘诀守口如瓶的行业里，沃伦却倾囊相授。通过干货满满的致股东信、在股东大会上耗费数小时耐心解答每一个问题，以及他的身体力行，沃伦把自己学到的一切毫无保留地传递给了世界。

他的课堂远比他自己谦称的要广阔得多。每年春天，成千上万人奔赴奥马哈，其中并不全是股东；许多人带着孩子，还有人省吃俭用许久只为买下一股股票。沃伦认真倾听他们的提问，从不显露一丝倦意。2008 年，当人们对美国商业的信心动摇时，他撰文宣布正用个人账户买入美股——此前那个账户里只有政府债券。人们愿意倾听，因为他们早已深知，他所分享的一切都值得信赖。

我有幸与沃伦并肩工作了 27 年，从他身上学到的很多东西，不是来自我的提问，而是来自**他的提问**。在最近一次股东大会上，有人问我沃伦教会了我什么。我讲起了 1999 年我们初次见面的那个周六，当时沃伦正在考虑收购中美能源控股公司。我本以为他会只盯着企业业绩，但他却接连追问那些可能威胁企业的底层风险，确保自己彻底理解它们。不久后，在 2000 年能源危机期间，一些公司赚取了暴利，他问我我们是否也赚了大钱。我告诉他我们并没有赚取那种意外之财——正是那一刻，他确认我们是在踏实经营一家企业，而不是在赌博。

沃伦热爱他的工作。2020 年，他在一个周日迎来了 90 岁生日。我们在奥马哈办公室里喝着樱桃可乐、吃着冰雪皇后（Dairy Queen）甜点为他庆生，而那时伯克希尔正准备宣布投资五家日本商社。祝寿电话响了一整天，沃伦却一次次把话题拉回到眼前的业务上；对他而言，世上没有比这更让他心安的地方。2023 年春，我和沃伦飞赴东京会见那五家公司的掌门人。在那些会谈中，92 岁的他依然是房间里好奇心最旺盛的人，一个问题接着一个问题。就在今年，他还写道自己依然拥有“全世界最棒的工作”。**就在上周，我们还一边吃着冰雪皇后的巧克力脆皮雪糕（Dilly Bar），一边聊着生意。**

我们深知，他的离去对他的家人而言是最深的痛。他珍爱他们，他们是他一生源源不断的骄傲与喜悦。他决定将伯克希尔的股份托付给子女苏茜、霍华德与彼得，体现了他的笃信：他们必将用这份财富造福人类。

在他最后的感恩节寄语中，沃伦只选择强调了一个念头：**善良**——在不被亏欠、也不求回报时施予的善意。他写道，善良“会不断复利，而且它的回报率比查理和我买过的任何东西都要高”。他写的是他自己的老师们，是那些从未向他寄过账单却赐予他无尽馈赠的人。他嘱咐读者去感谢自己生命中的这样一位恩人，更好的做法是，自己也成为别人的那位恩人。

这个国家给了沃伦机遇，而他用一生去教导他人追寻自己的机遇，并以世间罕有的尺度回馈社会。无论从哪个意义上说，他都是一位伟大的美国人。

伯克希尔的每一个人，都会深深怀念他。

**格雷格·E·阿贝尔（Gregory E. Abel）**  
首席执行官  
2026年12月1日
"""


def clean_sphinm_md(text):
    """清理 sphinm 源文件顶部的重复标题与 source 头，保留干净正文"""
    lines = text.replace("\r\n", "\n").split("\n")
    # 跳过前几行的 # Title / > Source / > Type / ---
    i = 0
    while i < len(lines) and i < 10:
        s = lines[i].strip()
        if s.startswith("# ") or s.startswith("> **Source**") or s.startswith("> **Type**") or s == "" or s == "---":
            i += 1
        else:
            break
    body = "\n".join(lines[i:]).strip()
    return body


def map_gptwang_en(category, filename, year):
    """根据分类与文件名匹配 gptwang/letters/ 中的英文原文"""
    en_dir = os.path.join(SRC_GPTWANG, "letters")
    if category == "berkshire":
        p = os.path.join(en_dir, f"{year}.md")
        if os.path.exists(p):
            return p
        return None
    if category == "partnership":
        # 匹配合伙人信
        candidates = []
        if "年中" in filename:
            candidates = [f"{year}_h.md"]
        elif "11月" in filename:
            candidates = [f"{year}_p.md", f"{year}_m2.md"]
        elif "12月26日" in filename:
            candidates = [f"{year}_m3.md"]
        elif "12月" in filename:
            candidates = [f"{year}_m2.md", f"{year}_p.md"]
        elif "10月" in filename:
            candidates = [f"{year}_p.md", f"{year}_m.md"]
        elif "5月" in filename:
            candidates = [f"{year}_m.md"]
        elif "1970年2月" in filename:
            candidates = ["1970_m.md"]
        else:
            # 年度合伙人信（注意 1965-1969 gptwang 里 年度文件可能是伯克希尔，仅1957-1964是合伙人）
            if year <= 1964:
                candidates = [f"{year}.md"]
        for c in candidates:
            p = os.path.join(en_dir, c)
            if os.path.exists(p):
                return p
    return None


def get_era_id(category, year):
    if category == "partnership":
        return "vol01"
    if year <= 1976:
        return "vol02"
    if year <= 1989:
        return "vol03"
    if year <= 2000:
        return "vol04"
    if year <= 2010:
        return "vol05"
    if year <= 2020:
        return "vol06"
    return "vol07"


def sort_key_partnership(fn):
    m = re.match(r"(\d{4})", fn)
    y = int(m.group(1)) if m else 1956
    order = 1
    if "有限合伙" in fn:
        order = 0
    elif "年2月" in fn:
        order = 2
    elif "年5月" in fn:
        order = 3
    elif "年中" in fn:
        order = 4
    elif "10月" in fn:
        order = 5
    elif "11月" in fn:
        order = 6
    elif "12月26日" in fn:
        order = 8
    elif "12月" in fn:
        order = 7
    return (y, order, fn)


def build_era_card_md(y_info, category):
    y = y_info["year"]
    age = y_info["age"]
    perf_str = ""
    if category == "partnership" and "bpl_pct" in y_info:
        b, d = y_info["bpl_pct"], y_info["dow_pct"]
        diff = round(b - d, 1)
        perf_str = f"巴菲特合伙公司 **{b:+.1f}%** vs. 道琼斯指数 **{d:+.1f}%**（超额 {diff:+.1f}%）"
    elif "brk_pct" in y_info:
        b, s = y_info["brk_pct"], y_info["sp500_pct"]
        diff = round(b - s, 1)
        perf_str = f"伯克希尔股价 **{b:+.1f}%** vs. 标普500 **{s:+.1f}%**（超额 {diff:+.1f}%）"
    else:
        perf_str = "（历史节点文献）"

    themes = " · ".join(f"`{t}`" for t in y_info["themes"])
    return f"""> ### 时代档案 · {y} 年（巴菲特 {age} 岁）
>
> - **当年成绩单**：{perf_str}
> - **时代气候**：{y_info["macro"]}
> - **关键动作**：{y_info["moves"]}
> - **核心关键词**：{themes}
> - **年度金句**：「{y_info["quote"]}」
> - **史官回看**：{y_info["hindsight"]}
"""


def main():
    with open(os.path.join(DATA_DIR, "chronicle.json"), "r", encoding="utf-8") as f:
        chronicle = json.load(f)

    eras_by_id = {e["id"]: e for e in chronicle["eras"]}
    years_data = chronicle["years"]

    # 清理并重建 docs 目录
    if os.path.exists(DOCS_DIR):
        shutil.rmtree(DOCS_DIR)
    os.makedirs(DOCS_DIR, exist_ok=True)
    for e in chronicle["eras"]:
        os.makedirs(os.path.join(DOCS_DIR, e["dir"]), exist_ok=True)
    idx_dir = os.path.join(DOCS_DIR, "索引")
    os.makedirs(idx_dir, exist_ok=True)

    records = []

    def add_letter(doc_id, era_id, category, year, title, slug_fn, zh_body, en_body, source_note):
        era = eras_by_id[era_id]
        y_info = years_data[str(year)]
        rel_path = os.path.join(era["dir"], slug_fn)
        abs_path = os.path.join(DOCS_DIR, rel_path)

        era_card = build_era_card_md(y_info, category)
        tags_yaml = ", ".join(f'"{t}"' for t in y_info["themes"])
        frontmatter = f"""---
id: "{doc_id}"
title: "{title}"
year: {year}
age: {y_info["age"]}
era: "{era["num"]} · {era["title"]}"
category: "{category}"
has_english: {"true" if en_body else "false"}
tags: [{tags_yaml}]
source: "{source_note}"
---
"""
        md_parts = [
            frontmatter,
            f"# {title}\n",
            era_card,
            "\n---\n\n## 中文全文\n",
            zh_body.strip(),
        ]
        if en_body:
            md_parts.append("\n\n---\n\n<details>\n<summary><strong>点击展开英文原文（English Original）</strong></summary>\n\n" + en_body.strip() + "\n\n</details>\n")

        with open(abs_path, "w", encoding="utf-8") as f:
            f.write("\n".join(md_parts))

        records.append({
            "id": doc_id,
            "era_id": era_id,
            "era_num": era["num"],
            "era_title": era["title"],
            "category": category,
            "year": year,
            "age": y_info["age"],
            "title": title,
            "rel_path": rel_path,
            "zh_chars": len(zh_body),
            "has_en": bool(en_body),
            "source_note": source_note,
            "zh_body": zh_body.strip(),
            "en_body": en_body.strip() if en_body else ""
        })

    # 1. 合伙人信 (1956-1970, 35 篇)
    p_dir = os.path.join(SRC_SPHINM, "letters/partnership")
    p_files = sorted([f for f in os.listdir(p_dir) if f.endswith(".md")], key=sort_key_partnership)
    for idx, fn in enumerate(p_files, 1):
        m = re.match(r"(\d{4})", fn)
        year = int(m.group(1))
        title = fn.replace(".md", "")
        with open(os.path.join(p_dir, fn), "r", encoding="utf-8") as f:
            zh_body = clean_sphinm_md(f.read())
        en_path = map_gptwang_en("partnership", fn, year)
        en_body = ""
        if en_path:
            with open(en_path, "r", encoding="utf-8") as f:
                en_body = f.read().strip()
        safe_fn = f"{idx:02d}-{title.replace(' ', '-')}.md"
        add_letter(
            doc_id=f"p-{idx:02d}-{year}",
            era_id="vol01",
            category="partnership",
            year=year,
            title=title,
            slug_fn=safe_fn,
            zh_body=zh_body,
            en_body=en_body,
            source_note="Sphinm/buffett-letters" + (" + gptwang/WarrenBuffett (MIT)" if en_body else "")
        )

    # 2. 伯克希尔历年股东信 (1965-2024, 60 篇)
    b_dir = os.path.join(SRC_SPHINM, "letters/berkshire")
    b_files = sorted([f for f in os.listdir(b_dir) if f.endswith(".md")])
    for fn in b_files:
        m = re.match(r"(\d{4})", fn)
        year = int(m.group(1))
        title = fn.replace(".md", "")
        era_id = get_era_id("berkshire", year)
        with open(os.path.join(b_dir, fn), "r", encoding="utf-8") as f:
            zh_body = clean_sphinm_md(f.read())
        en_path = map_gptwang_en("berkshire", fn, year)
        en_body = ""
        if en_path:
            with open(en_path, "r", encoding="utf-8") as f:
                en_body = f.read().strip()
        safe_fn = f"{year}-伯克希尔致股东信.md"
        add_letter(
            doc_id=f"brk-{year}",
            era_id=era_id,
            category="berkshire",
            year=year,
            title=f"{year} 年伯克希尔致股东信",
            slug_fn=safe_fn,
            zh_body=zh_body,
            en_body=en_body,
            source_note="Sphinm/buffett-letters" + (" + gptwang/WarrenBuffett (MIT)" if en_body else "")
        )

        # 2014 年 50 周年特别附篇紧随 2014 股东信之后
        if year == 2014:
            for sp_fn, sp_id, sp_title, out_fn in [
                ("2014 伯克希尔的过去现在与未来.md", "sp-2014-buffett", "2014 年 50 周年特别篇：伯克希尔的过去、现在与未来（巴菲特）", "2014-特别篇-伯克希尔的过去现在与未来.md"),
                ("2014 副董事长的思考.md", "sp-2014-munger", "2014 年 50 周年特别篇：副董事长的思考（查理·芒格）", "2014-特别篇-副董事长的思考-查理芒格.md"),
            ]:
                sp_path = os.path.join(SRC_SPHINM, "letters/special", sp_fn)
                if os.path.exists(sp_path):
                    with open(sp_path, "r", encoding="utf-8") as f:
                        sp_zh = clean_sphinm_md(f.read())
                    add_letter(
                        doc_id=sp_id,
                        era_id="vol06",
                        category="special",
                        year=2014,
                        title=sp_title,
                        slug_fn=out_fn,
                        zh_body=sp_zh,
                        en_body="",
                        source_note="Sphinm/buffett-letters"
                    )

    # 3. 终章特别文献 (2025-2026, 4 篇)
    # 3a. 2025年11月10日 感恩节告别信 ("I'm going quiet")
    sp25_path = os.path.join(SRC_SPHINM, "letters/special/2025 感恩节致辞.md")
    with open(sp25_path, "r", encoding="utf-8") as f:
        zh_2025 = clean_sphinm_md(f.read())
    with open(os.path.join(SRC_OFFICIAL, "nov1025.txt"), "r", encoding="utf-8") as f:
        en_2025 = f.read().strip()
    add_letter(
        doc_id="ep-2025-nov10",
        era_id="vol07",
        category="epilogue",
        year=2025,
        title="2025 年 11 月 10 日 感恩节告别信（归于静默）",
        slug_fn="2025-11-10-感恩节告别信-归于静默.md",
        zh_body=zh_2025,
        en_body=en_2025,
        source_note="berkshirehathaway.com (nov1025.pdf) + Sphinm/buffett-letters"
    )

    # 3b. 2026年9月18日 退任董事长致股东信
    with open(os.path.join(SRC_OFFICIAL, "sep1826.txt"), "r", encoding="utf-8") as f:
        en_sep18 = f.read().strip()
    add_letter(
        doc_id="ep-2026-sep18",
        era_id="vol07",
        category="epilogue",
        year=2026,
        title="2026 年 9 月 18 日 退任董事长致股东信",
        slug_fn="2026-09-18-退任董事长致股东信.md",
        zh_body=ZH_2026_SEP18.split("\n", 1)[1].strip(),
        en_body=en_sep18,
        source_note="berkshirehathaway.com (sep1826.pdf) · 本合集忠实全译"
    )

    # 3c. 2026年11月16日 最后的感恩节信
    with open(os.path.join(SRC_OFFICIAL, "nov1626.txt"), "r", encoding="utf-8") as f:
        en_nov16 = f.read().strip()
    add_letter(
        doc_id="ep-2026-nov16",
        era_id="vol07",
        category="epilogue",
        year=2026,
        title="2026 年 11 月 16 日 最后的感恩节信（善良的复利）",
        slug_fn="2026-11-16-最后的感恩节信-善良的复利.md",
        zh_body=ZH_2026_NOV16.split("\n", 1)[1].strip(),
        en_body=en_nov16,
        source_note="berkshirehathaway.com (nov1626.pdf) · 本合集忠实全译"
    )

    # 3d. 2026年12月1日 官方讣告与格雷格·阿贝尔悼文
    with open(os.path.join(SRC_OFFICIAL, "dec0126.txt"), "r", encoding="utf-8") as f:
        en_dec01 = f.read().strip()
    add_letter(
        doc_id="ep-2026-dec01",
        era_id="vol07",
        category="epilogue",
        year=2026,
        title="2026 年 12 月 1 日 官方讣告与悼文：《沃伦·巴菲特：伟大的美国人》",
        slug_fn="2026-12-01-官方讣告与悼文-伟大的美国人.md",
        zh_body=ZH_2026_DEC01.split("\n", 1)[1].strip(),
        en_body=en_dec01,
        source_note="berkshirehathaway.com (dec0126.pdf) · 本合集忠实全译"
    )

    # 4. 复制主题索引到 docs/索引/
    for idx_fn in ["核心思想图谱.md", "公司索引.md", "人物索引.md"]:
        src_p = os.path.join(SRC_SPHINM, "data", idx_fn)
        if os.path.exists(src_p):
            shutil.copy2(src_p, os.path.join(idx_dir, idx_fn))

    # 5. 生成 docs/00-总目录与复利年表.md
    toc_lines = [
        "# 沃伦·巴菲特致股东与合伙人信全集（1956–2026）",
        "",
        "> **生卒**：1930年8月30日 — 2026年12月1日（享年 96 岁）  ",
        "> **伯克希尔 61 年 CEO 任期（1965–2025）**：累计涨幅 **6,099,294%**（年化 **19.7%**） vs. 标普 500 **46,061%**（年化 **10.5%**）  ",
        f"> **收录规模**：共 **{len(records)} 篇**完整历史文献（中文全译 + 英文原文对照 + 71 年逐年时代档案）",
        "",
        "---",
        "",
        "## 七大时代分卷总目",
        ""
    ]
    for era in chronicle["eras"]:
        era_recs = [r for r in records if r["era_id"] == era["id"]]
        toc_lines.append(f"### {era['num']} · {era['title']}（{era['years']}）")
        toc_lines.append(f"*{era['summary']}*\n")
        for r in era_recs:
            y_info = years_data[str(r["year"])]
            badge = ""
            if r["category"] == "partnership" and "bpl_pct" in y_info:
                badge = f" · 合伙 {y_info['bpl_pct']:+.1f}% vs 道指 {y_info['dow_pct']:+.1f}%"
            elif "brk_pct" in y_info:
                badge = f" · BRK {y_info['brk_pct']:+.1f}% vs S&P {y_info['sp500_pct']:+.1f}%"
            toc_lines.append(f"- [{r['title']}]({r['rel_path']})（{r['age']}岁{badge}）")
        toc_lines.append("")

    toc_lines.extend([
        "---",
        "",
        "## 伯克希尔 61 年官方复利年表（1965–2025）",
        "",
        "| 年份 | 巴菲特年龄 | 伯克希尔股价变化 | 标普500（含息） | 超额收益 | 时代坐标关键词 |",
        "| :---: | :---: | :---: | :---: | :---: | :--- |"
    ])
    for row in chronicle["compounding_brk"][1:]:
        y = row["year"]
        b, s = row["brk_pct"], row["sp500_pct"]
        diff = round(b - s, 1)
        kw = " / ".join(years_data[str(y)]["themes"][:2])
        toc_lines.append(f"| {y} | {y-1930} | {b:+.1f}% | {s:+.1f}% | {diff:+.1f}% | {kw} |")
    toc_lines.append("| **1965–2025 年化** | — | **19.7%** | **10.5%** | **+9.2%** | **61 年 CEO 传奇** |")
    toc_lines.append("| **1964–2025 累计** | — | **6,099,294%** | **46,061%** | — | **60,993 倍 vs 461 倍** |")

    with open(os.path.join(DOCS_DIR, "00-总目录与复利年表.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(toc_lines))

    # 6. 生成根目录 README.md
    readme = f"""# 沃伦·巴菲特致股东与合伙人信全集（1956–2026）

> **谨以此编年史全集，纪念沃伦·爱德华·巴菲特（1930.08.30 – 2026.12.01）。**
>
> *“去年感恩节我写过，善良无需成本，却也无价。一年之后，我只想补充一句：善良会不断复利，而且它的回报率比查理和我买过的任何东西都要高。”*  
> —— 沃伦·巴菲特，2026年11月16日（生前最后一封感恩节信）

---

## 本纪念合集包含什么？

1. **完整 101 篇中英文文献（1956–2026）**
   - **序章（1956–1970）**：35 篇巴菲特合伙公司致合伙人信（含 1956 年有限合伙协议）。
   - **伯克希尔 60 载年度股东信（1965–2024）**：完整 60 篇，外加 2014 年 50 周年巴菲特与查理·芒格双杰长文。
   - **终章告别（2025–2026）**：2025 年 11 月 10 日封笔信（*I'm going quiet*）、2026 年 9 月 18 日退任董事长信、2026 年 11 月 16 日绝笔感恩节信，以及 2026 年 12 月 1 日伯克希尔官方讣告与格雷格·阿贝尔悼文《伟大的美国人》。
2. **每封信佐以“时代档案”**
   - 涵盖 1956–2026 全部 71 个年份的宏观历史气候、伯克希尔 vs. 标普 500（及合伙时期 vs. 道指）官方年度成绩单、当年关键交易与人事决策、年度金句与史官回看。
3. **双形态永久珍藏**
   - **Markdown 知识库**（`docs/`）：可直接导入 Obsidian / Notion 或任意本地编辑器阅读、做批注。详见 [总目录与复利年表](docs/00-总目录与复利年表.md)。
   - **本地交互式纪念网页**（`site/index.html`）：纯静态、零外部依赖，双击即可在浏览器离线打开，内置交互式复利曲线、七卷时间轴、双语对照切换与毫秒级全文检索。

---

## 快速打开

- **纪念网页版**：直接双击打开 `site/index.html`（完全离线可用）。
- **Markdown 知识库**：从 `docs/00-总目录与复利年表.md` 开始浏览，或将 `docs/` 文件夹作为 Obsidian Vault 打开。

---

## 致谢与资料来源

本纪念合集站在开源社区与官方文献的肩膀上整理而成，特此致谢：
- **Berkshire Hathaway Inc. 官方网站**（`berkshirehathaway.com`）：历年股东信、2025 年报官方复利业绩表及 2025–2026 终章官方公告 PDF。
- **[`Sphinm/buffett-letters`](https://github.com/Sphinm/buffett-letters)**：提供 1956–2025 年结构化中文信件底稿与概念/人物/公司索引。
- **[`gptwang/WarrenBuffett`](https://github.com/gptwang/WarrenBuffett)**（MIT License）：提供 1957–2024 年规范化英文原文 Markdown。
"""
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)

    # 7. 保存完整 manifest.json（供站点生成器使用）
    manifest = {
        "total": len(records),
        "records": records
    }
    with open(os.path.join(DATA_DIR, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False)

    total_zh = sum(r["zh_chars"] for r in records)
    en_count = sum(1 for r in records if r["has_en"])
    print(f"Built Markdown Knowledge Base successfully!")
    print(f"Total documents: {len(records)} | With English original: {en_count} | Total Chinese chars: {total_zh:,}")

if __name__ == "__main__":
    main()
