#!/usr/bin/env python3
"""
构建纯静态、零外部依赖、双击即可离线运行的本地交互式纪念网页 (/Users/feic/Desktop/WB/site/)
输出：
- site/data/index.js       (编年史元数据 + 101 篇文献索引)
- site/data/vol01.js..07.js (按卷分包的中英文全文，支持 file:// 动态按需加载，无 CORS 限制)
- site/style.css           (纸质书刊典藏美学 + 深色模式)
- site/app.js              (交互式复利 SVG 图表 + 双语对照阅读器 + 137万字全文检索)
- site/index.html          (单页纪念馆入口)
"""
import json
import os

ROOT = "/Users/feic/Desktop/WB"
DATA_DIR = os.path.join(ROOT, "data")
SITE_DIR = os.path.join(ROOT, "site")
SITE_DATA_DIR = os.path.join(SITE_DIR, "data")


def build_data_bundles():
    os.makedirs(SITE_DATA_DIR, exist_ok=True)
    with open(os.path.join(DATA_DIR, "chronicle.json"), "r", encoding="utf-8") as f:
        chronicle = json.load(f)
    with open(os.path.join(DATA_DIR, "manifest.json"), "r", encoding="utf-8") as f:
        manifest = json.load(f)

    # 轻量索引（不含大段正文，首屏毫秒加载）
    index_items = []
    vol_buckets = {}
    for r in manifest["records"]:
        index_items.append({
            "id": r["id"],
            "era_id": r["era_id"],
            "era_num": r["era_num"],
            "era_title": r["era_title"],
            "category": r["category"],
            "year": r["year"],
            "age": r["age"],
            "title": r["title"],
            "rel_path": r["rel_path"],
            "zh_chars": r["zh_chars"],
            "has_en": r["has_en"],
            "source_note": r["source_note"],
        })
        vol_buckets.setdefault(r["era_id"], {})[r["id"]] = {
            "zh": r["zh_body"],
            "en": r["en_body"]
        }

    index_js = (
        "window.WB_CHRONICLE = " + json.dumps(chronicle, ensure_ascii=False) + ";\n"
        "window.WB_INDEX = " + json.dumps(index_items, ensure_ascii=False) + ";\n"
        "window.WB_VOLUMES = window.WB_VOLUMES || {};\n"
    )
    with open(os.path.join(SITE_DATA_DIR, "index.js"), "w", encoding="utf-8") as f:
        f.write(index_js)

    for vol_id, bucket in vol_buckets.items():
        vol_js = f"window.WB_VOLUMES = window.WB_VOLUMES || {{}};\nwindow.WB_VOLUMES[{json.dumps(vol_id)}] = " + json.dumps(bucket, ensure_ascii=False) + ";\n"
        with open(os.path.join(SITE_DATA_DIR, f"{vol_id}.js"), "w", encoding="utf-8") as f:
            f.write(vol_js)

    print(f"Generated site/data/index.js and {len(vol_buckets)} volume JS bundles.")


STYLE_CSS = r""":root {
  --bg: #F9F6F0;
  --bg-elev: #FFFFFF;
  --bg-soft: #F1ECE1;
  --bg-card: #FDFBF7;
  --ink: #1F1C18;
  --ink-muted: #5F584D;
  --ink-faint: #8C8375;
  --border: #E5DEC9;
  --border-strong: #D3C8AE;
  --accent: #7C2332;
  --accent-soft: rgba(124, 35, 50, 0.08);
  --gold: #9A7B4F;
  --gold-soft: rgba(154, 123, 79, 0.12);
  --pos: #1E6B45;
  --neg: #9E2A2B;
  --shadow: 0 4px 20px rgba(31, 28, 24, 0.05);
  --font-serif: "Songti SC", "Noto Serif SC", "Source Han Serif SC", "STSong", Georgia, "Times New Roman", serif;
  --font-sans: -apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", "Microsoft YaHei", sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  --reader-size: 17px;
}

[data-theme="dark"] {
  --bg: #151412;
  --bg-elev: #1E1C19;
  --bg-soft: #26231F;
  --bg-card: #1B1916;
  --ink: #E8E2D5;
  --ink-muted: #ACA393;
  --ink-faint: #776F63;
  --border: #322D26;
  --border-strong: #463F35;
  --accent: #D06373;
  --accent-soft: rgba(208, 99, 115, 0.14);
  --gold: #C7A775;
  --gold-soft: rgba(199, 167, 117, 0.14);
  --pos: #4EB883;
  --neg: #E06C75;
  --shadow: 0 6px 24px rgba(0, 0, 0, 0.35);
}

* { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0;
  background: var(--bg);
  color: var(--ink);
  font-family: var(--font-sans);
  line-height: 1.65;
  -webkit-font-smoothing: antialiased;
}

/* 顶部导航 */
.topbar {
  position: sticky; top: 0; z-index: 50;
  height: 58px;
  background: var(--bg-elev);
  border-bottom: 1px solid var(--border);
  display: flex; align-items: center; justify-content: space-between;
  padding: 0 20px;
  gap: 12px;
}
.brand {
  display: flex; align-items: center; gap: 12px;
  cursor: pointer; user-select: none;
}
.brand-seal {
  width: 32px; height: 32px; border-radius: 6px;
  background: var(--accent); color: #FFF;
  font-family: var(--font-serif); font-weight: 700; font-size: 16px;
  display: flex; align-items: center; justify-content: center;
  letter-spacing: -1px;
}
.brand-title {
  font-family: var(--font-serif); font-weight: 700; font-size: 16px;
  color: var(--ink);
}
.brand-sub {
  font-size: 12px; color: var(--ink-faint); margin-left: 6px;
}
.topbar-actions {
  display: flex; align-items: center; gap: 8px;
}
.btn {
  background: var(--bg-soft); color: var(--ink);
  border: 1px solid var(--border); border-radius: 6px;
  padding: 6px 12px; font-size: 13px; cursor: pointer;
  display: inline-flex; align-items: center; gap: 6px;
  transition: all 0.15s ease;
}
.btn:hover { border-color: var(--gold); background: var(--bg-card); }
.btn.active, .btn-primary {
  background: var(--accent); color: #FFF; border-color: var(--accent);
}
.btn-primary:hover { opacity: 0.92; }
.search-trigger {
  min-width: 210px; justify-content: space-between; color: var(--ink-muted);
}
.kbd {
  font-family: var(--font-mono); font-size: 11px;
  padding: 1px 5px; border-radius: 4px;
  border: 1px solid var(--border-strong); color: var(--ink-faint);
}

/* 主布局 */
.layout {
  display: grid;
  grid-template-columns: 310px 1fr;
  min-height: calc(100vh - 58px);
}
.sidebar {
  background: var(--bg-card);
  border-right: 1px solid var(--border);
  height: calc(100vh - 58px);
  position: sticky; top: 58px;
  display: flex; flex-direction: column;
  overflow: hidden;
}
.sidebar-head {
  padding: 12px 14px;
  border-bottom: 1px solid var(--border);
}
.sidebar-filter {
  width: 100%; padding: 8px 10px;
  border: 1px solid var(--border); border-radius: 6px;
  background: var(--bg-elev); color: var(--ink);
  font-size: 13px; outline: none;
}
.sidebar-filter:focus { border-color: var(--gold); }
.sidebar-list {
  flex: 1; overflow-y: auto; padding: 8px 0 32px;
}
.era-group { margin-bottom: 4px; }
.era-header {
  padding: 9px 14px;
  display: flex; align-items: center; justify-content: space-between;
  cursor: pointer; user-select: none;
  font-size: 13px; font-weight: 600; color: var(--ink);
  background: var(--bg-soft);
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
}
.era-header:hover { color: var(--accent); }
.era-meta { font-size: 11px; color: var(--ink-faint); font-weight: 400; }
.era-items { display: block; }
.era-group.collapsed .era-items { display: none; }
.nav-item {
  padding: 7px 14px 7px 18px;
  cursor: pointer;
  display: flex; align-items: center; justify-content: space-between; gap: 8px;
  font-size: 13px; color: var(--ink-muted);
  border-left: 3px solid transparent;
  transition: background 0.12s;
}
.nav-item:hover { background: var(--bg-soft); color: var(--ink); }
.nav-item.active {
  background: var(--accent-soft);
  color: var(--accent); font-weight: 600;
  border-left-color: var(--accent);
}
.nav-item-title {
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.nav-badge {
  font-family: var(--font-mono); font-size: 11px; flex-shrink: 0;
  font-variant-numeric: tabular-nums;
}
.nav-badge.pos { color: var(--pos); }
.nav-badge.neg { color: var(--neg); }

/* 主内容区 */
.main {
  padding: 36px 48px 80px;
  max-width: 1120px;
  width: 100%;
  margin: 0 auto;
}

/* 纪念首页 */
.hero {
  text-align: center;
  padding: 44px 32px 38px;
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: 12px;
  box-shadow: var(--shadow);
  margin-bottom: 28px;
  position: relative;
}
.hero::before {
  content: ""; position: absolute; top: 0; left: 24px; right: 24px; height: 3px;
  background: linear-gradient(90deg, transparent, var(--gold), var(--accent), var(--gold), transparent);
}
.hero-dates {
  font-family: var(--font-mono); font-size: 13px; letter-spacing: 3px;
  color: var(--gold); text-transform: uppercase; margin-bottom: 10px;
}
.hero h1 {
  font-family: var(--font-serif); font-size: 34px; margin: 0 0 12px;
  font-weight: 700; letter-spacing: 1px;
}
.hero-quote {
  max-width: 720px; margin: 16px auto 0;
  font-family: var(--font-serif); font-size: 17px; line-height: 1.85;
  color: var(--ink-muted); font-style: italic;
}
.hero-quote-attr {
  display: block; margin-top: 8px; font-size: 13px; font-style: normal; color: var(--ink-faint);
}

.stats-grid {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px;
  margin-bottom: 28px;
}
.stat-card {
  background: var(--bg-elev); border: 1px solid var(--border);
  border-radius: 10px; padding: 18px 20px; box-shadow: var(--shadow);
}
.stat-label { font-size: 12px; color: var(--ink-faint); margin-bottom: 6px; }
.stat-value {
  font-family: var(--font-serif); font-size: 26px; font-weight: 700;
  color: var(--accent); font-variant-numeric: tabular-nums;
}
.stat-sub { font-size: 12px; color: var(--ink-muted); margin-top: 4px; }

/* 图表卡片 */
.panel {
  background: var(--bg-elev); border: 1px solid var(--border);
  border-radius: 12px; padding: 24px 26px; box-shadow: var(--shadow);
  margin-bottom: 28px;
}
.panel-head {
  display: flex; align-items: center; justify-content: space-between;
  flex-wrap: wrap; gap: 12px; margin-bottom: 16px;
}
.panel-title {
  font-family: var(--font-serif); font-size: 20px; font-weight: 700; margin: 0;
}
.panel-sub { font-size: 13px; color: var(--ink-faint); margin-top: 2px; }
.chart-wrap { position: relative; width: 100%; overflow-x: auto; }
.chart-svg { width: 100%; height: 320px; display: block; }
.chart-tooltip {
  position: absolute; pointer-events: none;
  background: var(--bg-elev); border: 1px solid var(--border-strong);
  border-radius: 8px; padding: 10px 14px; font-size: 12px;
  box-shadow: 0 8px 28px rgba(0,0,0,0.16);
  min-width: 220px; max-width: 300px; z-index: 20;
  display: none;
}

/* 终章纪念直达 */
.epilogue-grid {
  display: grid; grid-template-columns: repeat(2, 1fr); gap: 14px;
}
.ep-card {
  background: var(--bg-card); border: 1px solid var(--border);
  border-left: 4px solid var(--accent);
  border-radius: 8px; padding: 16px 18px; cursor: pointer;
  transition: transform 0.15s, border-color 0.15s;
}
.ep-card:hover { transform: translateY(-2px); border-color: var(--accent); }
.ep-date { font-family: var(--font-mono); font-size: 12px; color: var(--gold); }
.ep-title { font-family: var(--font-serif); font-size: 16px; font-weight: 700; margin: 4px 0 6px; }
.ep-desc { font-size: 13px; color: var(--ink-muted); margin: 0; }

/* 七卷导览 */
.era-grid {
  display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px;
}
.era-card {
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: 10px; padding: 18px 20px; cursor: pointer;
  transition: border-color 0.15s, transform 0.15s;
}
.era-card:hover { border-color: var(--gold); transform: translateY(-2px); }
.era-card-top {
  display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 6px;
}
.era-card-num { font-size: 12px; font-weight: 600; color: var(--accent); letter-spacing: 1px; }
.era-card-years { font-family: var(--font-mono); font-size: 12px; color: var(--ink-faint); }
.era-card h3 { font-family: var(--font-serif); font-size: 18px; margin: 0 0 8px; }
.era-card p { font-size: 13px; color: var(--ink-muted); margin: 0; line-height: 1.7; }

/* 阅读器视图 */
.reader-top {
  display: flex; align-items: center; justify-content: space-between;
  flex-wrap: wrap; gap: 12px; margin-bottom: 18px;
  padding-bottom: 14px; border-bottom: 1px solid var(--border);
}
.breadcrumb { font-size: 13px; color: var(--ink-faint); }
.breadcrumb a { color: var(--accent); cursor: pointer; text-decoration: none; }
.reader-controls { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.letter-title {
  font-family: var(--font-serif); font-size: 30px; font-weight: 700;
  margin: 0 0 18px; line-height: 1.35;
}

/* 时代档案卡片 */
.era-dossier {
  background: var(--bg-elev);
  border: 1px solid var(--border-strong);
  border-top: 4px solid var(--gold);
  border-radius: 10px;
  padding: 22px 24px;
  margin-bottom: 28px;
  box-shadow: var(--shadow);
}
.dossier-head {
  display: flex; align-items: center; justify-content: space-between;
  flex-wrap: wrap; gap: 10px; margin-bottom: 14px;
  padding-bottom: 12px; border-bottom: 1px dashed var(--border);
}
.dossier-title {
  font-family: var(--font-serif); font-size: 17px; font-weight: 700; color: var(--gold);
}
.perf-pills { display: flex; gap: 8px; flex-wrap: wrap; }
.pill {
  font-family: var(--font-mono); font-size: 12px; font-weight: 600;
  padding: 3px 10px; border-radius: 99px;
  background: var(--bg-soft); border: 1px solid var(--border);
  font-variant-numeric: tabular-nums;
}
.pill.pos { color: var(--pos); border-color: rgba(30,107,69,0.28); }
.pill.neg { color: var(--neg); border-color: rgba(158,42,43,0.28); }
.dossier-grid {
  display: grid; grid-template-columns: 1fr 1fr; gap: 14px 24px;
  font-size: 14px;
}
.dossier-item strong { color: var(--ink); display: block; margin-bottom: 3px; font-size: 13px; }
.dossier-item p { margin: 0; color: var(--ink-muted); line-height: 1.7; }
.dossier-quote {
  margin-top: 14px; padding: 12px 16px;
  background: var(--gold-soft); border-left: 3px solid var(--gold);
  border-radius: 0 6px 6px 0;
  font-family: var(--font-serif); font-size: 15px; color: var(--ink);
}
.dossier-tags {
  margin-top: 12px; display: flex; gap: 6px; flex-wrap: wrap;
}
.tag {
  font-size: 12px; padding: 2px 9px; border-radius: 4px;
  background: var(--bg-soft); color: var(--ink-muted); border: 1px solid var(--border);
}

/* 正文排版 */
.prose-wrap {
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 34px 42px;
  box-shadow: var(--shadow);
}
.prose-wrap.bilingual {
  display: grid; grid-template-columns: 1fr 1fr; gap: 32px;
  padding: 28px 30px;
}
.prose {
  font-family: var(--font-serif);
  font-size: var(--reader-size);
  line-height: 1.9;
  color: var(--ink);
  word-break: break-word;
}
.prose.en { font-family: Georgia, "Times New Roman", serif; line-height: 1.75; }
.prose h1, .prose h2, .prose h3 {
  font-family: var(--font-serif); margin: 1.6em 0 0.7em; line-height: 1.35;
  color: var(--ink);
}
.prose h2 { font-size: 1.32em; border-bottom: 1px solid var(--border); padding-bottom: 6px; }
.prose h3 { font-size: 1.12em; color: var(--accent); }
.prose p { margin: 0 0 1.05em; }
.prose blockquote {
  margin: 1.2em 0; padding: 10px 18px;
  border-left: 3px solid var(--accent); background: var(--bg-soft);
  color: var(--ink-muted); border-radius: 0 6px 6px 0;
}
.prose hr { border: none; border-top: 1px solid var(--border); margin: 2em 0; }
.prose table {
  width: 100%; border-collapse: collapse; margin: 1.2em 0;
  font-family: var(--font-sans); font-size: 13px;
}
.prose th, .prose td {
  border: 1px solid var(--border); padding: 7px 10px; text-align: left;
}
.prose th { background: var(--bg-soft); font-weight: 600; }
.prose ul, .prose ol { padding-left: 1.5em; margin: 0.8em 0 1.1em; }
.prose li { margin-bottom: 0.4em; }

.reader-footer {
  margin-top: 28px; display: flex; justify-content: space-between; gap: 16px;
}
.footer-nav {
  flex: 1; background: var(--bg-elev); border: 1px solid var(--border);
  border-radius: 8px; padding: 14px 18px; cursor: pointer;
  transition: border-color 0.15s;
}
.footer-nav:hover { border-color: var(--accent); }
.footer-nav.right { text-align: right; }
.footer-nav-label { font-size: 12px; color: var(--ink-faint); }
.footer-nav-title { font-family: var(--font-serif); font-size: 15px; font-weight: 600; margin-top: 4px; }

/* 搜索弹窗 */
.modal-backdrop {
  position: fixed; inset: 0; background: rgba(0,0,0,0.52);
  z-index: 100; display: none; align-items: flex-start; justify-content: center;
  padding-top: 8vh;
}
.modal-backdrop.open { display: flex; }
.modal {
  width: min(760px, 92vw); max-height: 78vh;
  background: var(--bg-elev); border: 1px solid var(--border-strong);
  border-radius: 12px; box-shadow: 0 20px 60px rgba(0,0,0,0.3);
  display: flex; flex-direction: column; overflow: hidden;
}
.modal-head {
  padding: 14px 18px; border-bottom: 1px solid var(--border);
  display: flex; align-items: center; gap: 10px;
}
.modal-input {
  flex: 1; border: none; background: transparent; color: var(--ink);
  font-size: 16px; outline: none;
}
.modal-bar {
  padding: 8px 18px; background: var(--bg-soft);
  border-bottom: 1px solid var(--border);
  display: flex; align-items: center; justify-content: space-between;
  font-size: 12px; color: var(--ink-muted);
}
.modal-results {
  overflow-y: auto; padding: 8px 0; flex: 1;
}
.search-hit {
  padding: 11px 18px; cursor: pointer;
  border-bottom: 1px solid var(--border);
}
.search-hit:hover { background: var(--bg-soft); }
.search-hit-title { font-weight: 600; font-size: 14px; color: var(--ink); }
.search-hit-meta { font-size: 12px; color: var(--ink-faint); margin-top: 2px; }
.search-hit-snippet { font-size: 13px; color: var(--ink-muted); margin-top: 5px; line-height: 1.55; }
mark { background: rgba(154,123,79,0.28); color: var(--ink); padding: 0 2px; border-radius: 2px; }

.source-credit {
  margin-top: 18px; font-size: 12px; color: var(--ink-faint); text-align: right;
}

@media (max-width: 960px) {
  .layout { grid-template-columns: 1fr; }
  .sidebar { display: none; }
  .sidebar.mobile-open {
    display: flex; position: fixed; left: 0; top: 58px; bottom: 0; width: 300px; z-index: 60;
    box-shadow: 10px 0 30px rgba(0,0,0,0.25);
  }
  .main { padding: 20px 16px 60px; }
  .stats-grid { grid-template-columns: repeat(2, 1fr); }
  .era-grid, .epilogue-grid, .dossier-grid, .prose-wrap.bilingual { grid-template-columns: 1fr; }
  .prose-wrap { padding: 22px 18px; }
  .brand-sub { display: none; }
}
"""

APP_JS = r"""(function () {
  const CHRONICLE = window.WB_CHRONICLE;
  const INDEX = window.WB_INDEX;
  const BY_ID = Object.fromEntries(INDEX.map(x => [x.id, x]));
  const YEARS = CHRONICLE.years;
  const ERAS = CHRONICLE.eras;

  const state = {
    view: "home", // "home" | "letter"
    currentId: null,
    lang: "zh",   // "zh" | "en" | "bi"
    chartMode: "nav", // "nav" | "annual"
    fontSize: 17,
    fullSearchLoaded: false,
    loadingVols: {}
  };

  // 动态按需加载分卷 JS（兼容 file:// 离线协议，零 CORS 问题）
  function loadVolume(eraId) {
    if (window.WB_VOLUMES && window.WB_VOLUMES[eraId]) {
      return Promise.resolve(window.WB_VOLUMES[eraId]);
    }
    if (state.loadingVols[eraId]) return state.loadingVols[eraId];
    state.loadingVols[eraId] = new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = `data/${eraId}.js`;
      s.onload = () => resolve(window.WB_VOLUMES[eraId]);
      s.onerror = reject;
      document.body.appendChild(s);
    });
    return state.loadingVols[eraId];
  }

  function loadAllVolumes() {
    return Promise.all(ERAS.map(e => loadVolume(e.id))).then(() => {
      state.fullSearchLoaded = true;
    });
  }

  function escHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  // 轻量高质 Markdown 渲染器
  function renderMarkdown(md) {
    if (!md) return "<p style='color:var(--ink-faint)'>（本篇暂无此语言版本）</p>";
    const lines = md.replace(/\r\n/g, "\n").split("\n");
    let html = [];
    let inUl = false, inOl = false, inTable = false, tableRows = [];

    function flushList() {
      if (inUl) { html.push("</ul>"); inUl = false; }
      if (inOl) { html.push("</ol>"); inOl = false; }
    }
    function flushTable() {
      if (!inTable) return;
      inTable = false;
      if (tableRows.length < 2) {
        tableRows.forEach(r => html.push(`<p>${inline(r)}</p>`));
        tableRows = [];
        return;
      }
      const parseRow = r => r.replace(/^\||\|$/g, "").split("|").map(c => c.trim());
      const headers = parseRow(tableRows[0]);
      let t = "<table><thead><tr>" + headers.map(h => `<th>${inline(h)}</th>`).join("") + "</tr></thead><tbody>";
      for (let i = 2; i < tableRows.length; i++) {
        const cols = parseRow(tableRows[i]);
        t += "<tr>" + cols.map(c => `<td>${inline(c)}</td>`).join("") + "</tr>";
      }
      t += "</tbody></table>";
      html.push(t);
      tableRows = [];
    }
    function inline(text) {
      let s = escHtml(text);
      s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
      s = s.replace(/\*([^*]+)\*/g, "<em>$1</em>");
      s = s.replace(/`([^`]+)`/g, "<code>$1</code>");
      return s;
    }

    for (let raw of lines) {
      const line = raw.trim();
      if (line.startsWith("|") && line.endsWith("|")) {
        flushList();
        inTable = true;
        tableRows.push(line);
        continue;
      } else if (inTable) {
        flushTable();
      }

      if (!line) {
        flushList();
        continue;
      }
      if (/^(\*\s*){3,}$/.test(line) || /^---+$/.test(line)) {
        flushList();
        html.push("<hr>");
        continue;
      }
      if (line.startsWith("### ")) {
        flushList();
        html.push(`<h3>${inline(line.slice(4))}</h3>`);
      } else if (line.startsWith("## ")) {
        flushList();
        html.push(`<h2>${inline(line.slice(3))}</h2>`);
      } else if (line.startsWith("# ")) {
        flushList();
        html.push(`<h2>${inline(line.slice(2))}</h2>`);
      } else if (line.startsWith("> ")) {
        flushList();
        html.push(`<blockquote>${inline(line.slice(2))}</blockquote>`);
      } else if (/^[-*•]\s+/.test(line)) {
        if (inOl) { html.push("</ol>"); inOl = false; }
        if (!inUl) { html.push("<ul>"); inUl = true; }
        html.push(`<li>${inline(line.replace(/^[-*•]\s+/, ""))}</li>`);
      } else if (/^\d+\.\s+/.test(line)) {
        if (inUl) { html.push("</ul>"); inUl = false; }
        if (!inOl) { html.push("<ol>"); inOl = true; }
        html.push(`<li>${inline(line.replace(/^\d+\.\s+/, ""))}</li>`);
      } else {
        flushList();
        html.push(`<p>${inline(line)}</p>`);
      }
    }
    flushList();
    flushTable();
    return html.join("\n");
  }

  // 渲染左侧边栏
  function renderSidebar(filterText = "") {
    const q = filterText.trim().toLowerCase();
    const container = document.getElementById("sidebarList");
    let out = "";
    ERAS.forEach(era => {
      const items = INDEX.filter(it => {
        if (it.era_id !== era.id) return false;
        if (!q) return true;
        const yInfo = YEARS[String(it.year)];
        const hay = `${it.year} ${it.title} ${yInfo.themes.join(" ")} ${yInfo.macro}`.toLowerCase();
        return hay.includes(q);
      });
      if (q && items.length === 0) return;

      out += `<div class="era-group" data-era="${era.id}">
        <div class="era-header" onclick="this.parentElement.classList.toggle('collapsed')">
          <span>${era.num} · ${era.title}</span>
          <span class="era-meta">${era.years} (${items.length})</span>
        </div>
        <div class="era-items">`;
      items.forEach(it => {
        const yInfo = YEARS[String(it.year)];
        let badge = "";
        if (it.category === "partnership" && yInfo.bpl_pct != null) {
          const cls = yInfo.bpl_pct >= 0 ? "pos" : "neg";
          badge = `<span class="nav-badge ${cls}">${yInfo.bpl_pct >= 0 ? "+" : ""}${yInfo.bpl_pct.toFixed(1)}%</span>`;
        } else if (it.category === "berkshire" && yInfo.brk_pct != null) {
          const cls = yInfo.brk_pct >= 0 ? "pos" : "neg";
          badge = `<span class="nav-badge ${cls}">${yInfo.brk_pct >= 0 ? "+" : ""}${yInfo.brk_pct.toFixed(1)}%</span>`;
        }
        const active = state.currentId === it.id ? "active" : "";
        out += `<div class="nav-item ${active}" data-id="${it.id}" onclick="window.WBApp.openLetter('${it.id}')">
          <span class="nav-item-title" title="${escHtml(it.title)}">${escHtml(it.title)}</span>
          ${badge}
        </div>`;
      });
      out += `</div></div>`;
    });
    container.innerHTML = out || `<div style="padding:20px;text-align:center;color:var(--ink-faint);font-size:13px">无匹配信件</div>`;
  }

  // 渲染首页
  function renderHome() {
    state.view = "home";
    state.currentId = null;
    renderSidebar(document.getElementById("sidebarFilter").value);

    const epilogues = INDEX.filter(x => x.category === "epilogue");
    const main = document.getElementById("mainContent");
    main.innerHTML = `
      <section class="hero">
        <div class="hero-dates">WARREN EDWARD BUFFETT · ${CHRONICLE.meta.lifespan}</div>
        <h1>沃伦·巴菲特致股东与合伙人信全集</h1>
        <div style="font-size:14px;color:var(--ink-faint)">1956 – 2026 · 奥马哈七十年商业史与人生编年史</div>
        <div class="hero-quote">
          “去年感恩节我写过，善良无需成本，却也无价。一年之后，我只想补充一句：善良会不断复利，而且它的回报率比查理和我买过的任何东西都要高。”
          <span class="hero-quote-attr">—— 沃伦·巴菲特 · 2026年11月16日（生前最后一封感恩节信）</span>
        </div>
      </section>

      <section class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">伯克希尔 61 年累计涨幅 (1964–2025)</div>
          <div class="stat-value">6,099,294%</div>
          <div class="stat-sub">同期标普 500：46,061%（60,993倍 vs 461倍）</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">伯克希尔年化复利 (1965–2025)</div>
          <div class="stat-value">19.7%</div>
          <div class="stat-sub">同期标普 500：10.5% · 合伙人时代年化近 30%</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">本合集收录完整文献</div>
          <div class="stat-value">${INDEX.length} 篇</div>
          <div class="stat-sub">中文约 137.5 万字 · 91 篇附英文原文对照</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">逐年时代编年档案</div>
          <div class="stat-value">71 年</div>
          <div class="stat-sub">1956–2026 宏观气候 · 关键动作 · 史官回看</div>
        </div>
      </section>

      <section class="panel">
        <div class="panel-head">
          <div>
            <h2 class="panel-title">伯克希尔 61 年复利传奇（1965–2025）</h2>
            <div class="panel-sub">悬停查看当年业绩与时代坐标 · 点击任意年份直达该年股东信</div>
          </div>
          <div style="display:flex;gap:6px">
            <button class="btn ${state.chartMode === 'nav' ? 'active' : ''}" onclick="window.WBApp.setChartMode('nav')">对数复利曲线</button>
            <button class="btn ${state.chartMode === 'annual' ? 'active' : ''}" onclick="window.WBApp.setChartMode('annual')">年度涨幅对比</button>
          </div>
        </div>
        <div class="chart-wrap">
          <svg id="compoundingSvg" class="chart-svg" viewBox="0 0 960 320"></svg>
          <div id="chartTooltip" class="chart-tooltip"></div>
        </div>
      </section>

      <section class="panel">
        <div class="panel-head">
          <div>
            <h2 class="panel-title">终章纪念 · 2025–2026 告别文献</h2>
            <div class="panel-sub">从“归于静默”到“善良的复利”，为七十年通信画上完整句号</div>
          </div>
        </div>
        <div class="epilogue-grid">
          ${epilogues.map(ep => `
            <div class="ep-card" onclick="window.WBApp.openLetter('${ep.id}')">
              <div class="ep-date">${ep.year} · 终章一手文献（中英对照）</div>
              <div class="ep-title">${escHtml(ep.title)}</div>
              <p class="ep-desc">${escHtml(YEARS[String(ep.year)].quote)}</p>
            </div>
          `).join("")}
        </div>
      </section>

      <section class="panel">
        <div class="panel-head">
          <div>
            <h2 class="panel-title">七大时代分卷总览</h2>
            <div class="panel-sub">点击任一时代分卷，从该卷第一封信开始品读</div>
          </div>
        </div>
        <div class="era-grid">
          ${ERAS.map(era => {
            const first = INDEX.find(x => x.era_id === era.id);
            const cnt = INDEX.filter(x => x.era_id === era.id).length;
            return `<div class="era-card" onclick="window.WBApp.openLetter('${first.id}')">
              <div class="era-card-top">
                <span class="era-card-num">${era.num} · 共 ${cnt} 篇</span>
                <span class="era-card-years">${era.years}</span>
              </div>
              <h3>${era.title}</h3>
              <p>${era.summary}</p>
            </div>`;
          }).join("")}
        </div>
      </section>
    `;
    renderChart();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  // 渲染交互式 SVG 复利图表
  function renderChart() {
    const svg = document.getElementById("compoundingSvg");
    const tip = document.getElementById("chartTooltip");
    if (!svg) return;
    const data = CHRONICLE.compounding_brk; // 1964..2025 (62 points)
    const W = 960, H = 320, padL = 62, padR = 24, padT = 24, padB = 36;
    const plotW = W - padL - padR, plotH = H - padT - padB;

    let parts = [];
    if (state.chartMode === "nav") {
      // 对数坐标：log10(1) = 0 到 log10(100000) = 5
      const maxLog = 5.0;
      const xOf = i => padL + (i / (data.length - 1)) * plotW;
      const yOf = val => padT + plotH - (Math.log10(Math.max(val, 1)) / maxLog) * plotH;

      // 网格线
      [1, 10, 100, 1000, 10000, 100000].forEach(v => {
        const y = yOf(v);
        parts.push(`<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="var(--border)" stroke-dasharray="3,3"/>`);
        parts.push(`<text x="${padL - 8}" y="${y + 4}" text-anchor="end" fill="var(--ink-faint)" font-size="11" font-family="var(--font-mono)">${v >= 1000 ? (v/1000) + 'k×' : v + '×'}</text>`);
      });

      // X 轴年份刻度
      data.forEach((d, i) => {
        if (d.year % 10 === 0 || d.year === 1965 || d.year === 2025) {
          const x = xOf(i);
          parts.push(`<text x="${x}" y="${H - 12}" text-anchor="middle" fill="var(--ink-faint)" font-size="11" font-family="var(--font-mono)">${d.year}</text>`);
        }
      });

      const brkPts = data.map((d, i) => `${xOf(i).toFixed(1)},${yOf(d.brk_nav).toFixed(1)}`).join(" ");
      const spPts = data.map((d, i) => `${xOf(i).toFixed(1)},${yOf(d.sp500_nav).toFixed(1)}`).join(" ");

      parts.push(`<polyline fill="none" stroke="var(--gold)" stroke-width="2.2" stroke-dasharray="5,3" points="${spPts}"/>`);
      parts.push(`<polyline fill="none" stroke="var(--accent)" stroke-width="2.8" points="${brkPts}"/>`);

      // 图例
      parts.push(`<rect x="${padL + 12}" y="${padT + 4}" width="14" height="3" fill="var(--accent)"/>`);
      parts.push(`<text x="${padL + 32}" y="${padT + 9}" fill="var(--ink)" font-size="12" font-weight="600">伯克希尔（60,889×）</text>`);
      parts.push(`<rect x="${padL + 175}" y="${padT + 4}" width="14" height="3" fill="var(--gold)"/>`);
      parts.push(`<text x="${padL + 195}" y="${padT + 9}" fill="var(--ink-muted)" font-size="12">标普 500 含息（455×）</text>`);

      // 交互热点
      data.forEach((d, i) => {
        if (d.year === 1964) return;
        const x = xOf(i), y = yOf(d.brk_nav);
        parts.push(`<circle cx="${x}" cy="${y}" r="4.5" fill="var(--accent)" opacity="0" class="chart-dot" data-idx="${i}" style="cursor:pointer"/>`);
        parts.push(`<rect x="${x - 7}" y="${padT}" width="14" height="${plotH}" fill="transparent" class="chart-hit" data-idx="${i}" style="cursor:pointer"/>`);
      });
    } else {
      // 年度涨幅对比柱状图 (-60% ~ +135%)
      const annual = data.slice(1);
      const minV = -55, maxV = 135;
      const yOf = v => padT + plotH - ((v - minV) / (maxV - minV)) * plotH;
      const zeroY = yOf(0);
      const step = plotW / annual.length;

      [-40, 0, 40, 80, 120].forEach(v => {
        const y = yOf(v);
        parts.push(`<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="${v === 0 ? 'var(--border-strong)' : 'var(--border)'}" stroke-dasharray="${v === 0 ? '' : '3,3'}"/>`);
        parts.push(`<text x="${padL - 8}" y="${y + 4}" text-anchor="end" fill="var(--ink-faint)" font-size="11" font-family="var(--font-mono)">${v}%</text>`);
      });

      annual.forEach((d, i) => {
        const x = padL + i * step;
        const bY = d.brk_pct >= 0 ? yOf(d.brk_pct) : zeroY;
        const bH = Math.abs(yOf(d.brk_pct) - zeroY);
        const sY = d.sp500_pct >= 0 ? yOf(d.sp500_pct) : zeroY;
        const sH = Math.abs(yOf(d.sp500_pct) - zeroY);
        parts.push(`<rect x="${x + 1}" y="${bY}" width="${Math.max(step * 0.48, 3)}" height="${Math.max(bH, 1)}" fill="${d.brk_pct >= 0 ? 'var(--accent)' : 'var(--neg)'}" opacity="0.9"/>`);
        parts.push(`<rect x="${x + step * 0.52}" y="${sY}" width="${Math.max(step * 0.36, 2)}" height="${Math.max(sH, 1)}" fill="var(--gold)" opacity="0.65"/>`);
        if (d.year % 10 === 0 || d.year === 1965 || d.year === 2025) {
          parts.push(`<text x="${x + step/2}" y="${H - 12}" text-anchor="middle" fill="var(--ink-faint)" font-size="11" font-family="var(--font-mono)">${d.year}</text>`);
        }
        parts.push(`<rect x="${x}" y="${padT}" width="${step}" height="${plotH}" fill="transparent" class="chart-hit" data-idx="${i + 1}" style="cursor:pointer"/>`);
      });
    }

    svg.innerHTML = parts.join("");
    svg.querySelectorAll(".chart-hit").forEach(el => {
      el.addEventListener("mouseenter", e => {
        const idx = Number(el.dataset.idx);
        const d = data[idx];
        const yInfo = YEARS[String(d.year)];
        const diff = (d.brk_pct - d.sp500_pct).toFixed(1);
        tip.innerHTML = `
          <div style="font-weight:700;font-family:var(--font-serif);font-size:14px;margin-bottom:4px">${d.year} 年（巴菲特 ${yInfo.age} 岁）</div>
          <div style="font-family:var(--font-mono);margin-bottom:4px">
            伯克希尔：<strong style="color:${d.brk_pct>=0?'var(--pos)':'var(--neg)'}">${d.brk_pct>=0?'+':''}${d.brk_pct}%</strong>
            &nbsp;|&nbsp; 标普500：${d.sp500_pct>=0?'+':''}${d.sp500_pct}%
          </div>
          <div style="font-size:11px;color:var(--ink-faint);margin-bottom:6px">超额 ${diff>=0?'+':''}${diff}% · 累计净值 ${d.brk_nav.toLocaleString()}× vs ${d.sp500_nav.toLocaleString()}×</div>
          <div style="color:var(--ink-muted)">${escHtml(yInfo.themes.join(" · "))}</div>
          <div style="margin-top:5px;font-size:11px;color:var(--accent)">点击阅读 ${d.year} 年信件 →</div>
        `;
        tip.style.display = "block";
        const rect = svg.getBoundingClientRect();
        const relX = e.clientX - rect.left;
        tip.style.left = (relX > rect.width * 0.62 ? relX - 250 : relX + 14) + "px";
        tip.style.top = "18px";
      });
      el.addEventListener("mouseleave", () => { tip.style.display = "none"; });
      el.addEventListener("click", () => {
        const d = data[Number(el.dataset.idx)];
        const target = INDEX.find(x => x.year === d.year && (x.category === "berkshire" || x.category === "epilogue"));
        if (target) openLetter(target.id);
      });
    });
  }

  // 打开指定信件
  async function openLetter(id) {
    const item = BY_ID[id];
    if (!item) return;
    state.view = "letter";
    state.currentId = id;
    document.getElementById("sidebar").classList.remove("mobile-open");
    renderSidebar(document.getElementById("sidebarFilter").value);

    const main = document.getElementById("mainContent");
    main.innerHTML = `<div style="padding:60px;text-align:center;color:var(--ink-faint)">正在加载 ${escHtml(item.title)} ...</div>`;

    const vol = await loadVolume(item.era_id);
    const content = vol[id] || { zh: "", en: "" };
    const yInfo = YEARS[String(item.year)];
    const idxPos = INDEX.findIndex(x => x.id === id);
    const prev = idxPos > 0 ? INDEX[idxPos - 1] : null;
    const next = idxPos < INDEX.length - 1 ? INDEX[idxPos + 1] : null;

    if (state.lang !== "zh" && !item.has_en) state.lang = "zh";

    let perfPills = `<span class="pill">巴菲特 ${yInfo.age} 岁</span>`;
    if (item.category === "partnership" && yInfo.bpl_pct != null) {
      perfPills += `<span class="pill ${yInfo.bpl_pct>=0?'pos':'neg'}">合伙基金 ${yInfo.bpl_pct>=0?'+':''}${yInfo.bpl_pct}%</span>`;
      perfPills += `<span class="pill">道琼斯 ${yInfo.dow_pct>=0?'+':''}${yInfo.dow_pct}%</span>`;
    } else if (yInfo.brk_pct != null) {
      perfPills += `<span class="pill ${yInfo.brk_pct>=0?'pos':'neg'}">伯克希尔 ${yInfo.brk_pct>=0?'+':''}${yInfo.brk_pct}%</span>`;
      perfPills += `<span class="pill">标普500 ${yInfo.sp500_pct>=0?'+':''}${yInfo.sp500_pct}%</span>`;
    }

    let proseHtml = "";
    if (state.lang === "bi" && item.has_en) {
      proseHtml = `<div class="prose-wrap bilingual">
        <div class="prose">${renderMarkdown(content.zh)}</div>
        <div class="prose en">${renderMarkdown(content.en)}</div>
      </div>`;
    } else if (state.lang === "en" && item.has_en) {
      proseHtml = `<div class="prose-wrap"><div class="prose en">${renderMarkdown(content.en)}</div></div>`;
    } else {
      proseHtml = `<div class="prose-wrap"><div class="prose">${renderMarkdown(content.zh)}</div></div>`;
    }

    main.innerHTML = `
      <div class="reader-top">
        <div class="breadcrumb">
          <a onclick="window.WBApp.renderHome()">纪念总览</a> / ${item.era_num} · ${item.era_title} / ${item.year}
        </div>
        <div class="reader-controls">
          <button class="btn ${state.lang==='zh'?'active':''}" onclick="window.WBApp.setLang('zh')">中文全文</button>
          ${item.has_en ? `
            <button class="btn ${state.lang==='en'?'active':''}" onclick="window.WBApp.setLang('en')">English</button>
            <button class="btn ${state.lang==='bi'?'active':''}" onclick="window.WBApp.setLang('bi')">中英对照</button>
          ` : ""}
          <button class="btn" onclick="window.WBApp.bumpFont(-1)" title="减小字号">A-</button>
          <button class="btn" onclick="window.WBApp.bumpFont(1)" title="增大字号">A+</button>
        </div>
      </div>

      <h1 class="letter-title">${escHtml(item.title)}</h1>

      <section class="era-dossier">
        <div class="dossier-head">
          <div class="dossier-title">时代档案 · ${item.year} 年历史坐标</div>
          <div class="perf-pills">${perfPills}</div>
        </div>
        <div class="dossier-grid">
          <div class="dossier-item">
            <strong>宏观与市场气候</strong>
            <p>${escHtml(yInfo.macro)}</p>
          </div>
          <div class="dossier-item">
            <strong>巴菲特与伯克希尔当年动作</strong>
            <p>${escHtml(yInfo.moves)}</p>
          </div>
          <div class="dossier-item" style="grid-column: 1 / -1">
            <strong>史官回看（事后印证）</strong>
            <p>${escHtml(yInfo.hindsight)}</p>
          </div>
        </div>
        <div class="dossier-quote">「${escHtml(yInfo.quote)}」</div>
        <div class="dossier-tags">
          ${yInfo.themes.map(t => `<span class="tag"># ${escHtml(t)}</span>`).join("")}
        </div>
      </section>

      ${proseHtml}

      <div class="source-credit">
        中文约 ${item.zh_chars.toLocaleString()} 字 · 底稿来源：${escHtml(item.source_note)} · 本地路径：docs/${escHtml(item.rel_path)}
      </div>

      <div class="reader-footer">
        ${prev ? `<div class="footer-nav" onclick="window.WBApp.openLetter('${prev.id}')">
          <div class="footer-nav-label">← 上一篇</div>
          <div class="footer-nav-title">${escHtml(prev.title)}</div>
        </div>` : `<div style="flex:1"></div>`}
        ${next ? `<div class="footer-nav right" onclick="window.WBApp.openLetter('${next.id}')">
          <div class="footer-nav-label">下一篇 →</div>
          <div class="footer-nav-title">${escHtml(next.title)}</div>
        </div>` : `<div style="flex:1"></div>`}
      </div>
    `;
    window.scrollTo({ top: 0, behavior: "instant" });
  }

  // 全文检索逻辑
  function openSearch() {
    document.getElementById("searchModal").classList.add("open");
    const inp = document.getElementById("searchInput");
    inp.focus();
    inp.select();
    runSearch(inp.value);
  }
  function closeSearch() {
    document.getElementById("searchModal").classList.remove("open");
  }
  function highlight(text, q) {
    const safe = escHtml(text);
    const re = new RegExp("(" + q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "gi");
    return safe.replace(re, "<mark>$1</mark>");
  }
  function runSearch(rawQ) {
    const q = rawQ.trim();
    const resEl = document.getElementById("searchResults");
    const statusEl = document.getElementById("searchStatus");
    if (!q) {
      statusEl.textContent = state.fullSearchLoaded ? "已载入全部 101 篇（137 万字）全文索引" : "当前搜索标题与时代档案 · 点击右侧可载入 137 万字全文索引";
      resEl.innerHTML = `<div style="padding:28px;text-align:center;color:var(--ink-faint);font-size:13px">输入关键词，如：可口可乐、芒格、护城河、苹果、黑色星期一、善良、2008</div>`;
      return;
    }
    const ql = q.toLowerCase();
    const hits = [];
    for (const it of INDEX) {
      const yInfo = YEARS[String(it.year)];
      const metaStr = `${it.year} ${it.title} ${yInfo.macro} ${yInfo.moves} ${yInfo.quote} ${yInfo.hindsight} ${yInfo.themes.join(" ")}`;
      let snippet = "";
      let matched = metaStr.toLowerCase().includes(ql);
      if (matched) {
        snippet = `${yInfo.macro} ${yInfo.moves}`;
      }
      if (state.fullSearchLoaded && window.WB_VOLUMES[it.era_id]) {
        const zh = window.WB_VOLUMES[it.era_id][it.id]?.zh || "";
        const pos = zh.toLowerCase().indexOf(ql);
        if (pos !== -1) {
          matched = true;
          const start = Math.max(0, pos - 42);
          const end = Math.min(zh.length, pos + q.length + 78);
          snippet = (start > 0 ? "…" : "") + zh.slice(start, end).replace(/\s+/g, " ") + (end < zh.length ? "…" : "");
        }
      }
      if (matched) {
        hits.push({ item: it, snippet });
        if (hits.length >= 60) break;
      }
    }
    statusEl.textContent = `找到 ${hits.length}${hits.length === 60 ? "+" : ""} 条结果（${state.fullSearchLoaded ? "全文检索模式" : "编年史摘要模式"}）`;
    resEl.innerHTML = hits.length
      ? hits.map(h => `
          <div class="search-hit" onclick="window.WBApp.closeSearch(); window.WBApp.openLetter('${h.item.id}')">
            <div class="search-hit-title">${highlight(h.item.title, q)}</div>
            <div class="search-hit-meta">${h.item.era_num} · ${h.item.era_title} · ${h.item.year}年（${h.item.age}岁）</div>
            <div class="search-hit-snippet">${highlight(h.snippet, q)}</div>
          </div>
        `).join("")
      : `<div style="padding:28px;text-align:center;color:var(--ink-faint);font-size:13px">未找到“${escHtml(q)}”${state.fullSearchLoaded ? "" : "（可点击右上角“载入全部全文”进行 137 万字深度检索）"}</div>`;
  }

  window.WBApp = {
    renderHome,
    openLetter,
    setLang(l) { state.lang = l; openLetter(state.currentId); },
    setChartMode(m) { state.chartMode = m; renderHome(); },
    bumpFont(d) {
      state.fontSize = Math.max(14, Math.min(22, state.fontSize + d));
      document.documentElement.style.setProperty("--reader-size", state.fontSize + "px");
    },
    toggleTheme() {
      const cur = document.documentElement.getAttribute("data-theme");
      const next = cur === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("wb_theme", next);
    },
    toggleMobileNav() {
      document.getElementById("sidebar").classList.toggle("mobile-open");
    },
    openSearch,
    closeSearch,
    async enableFullSearch() {
      const btn = document.getElementById("loadFullBtn");
      btn.textContent = "正在载入 7 卷全文...";
      await loadAllVolumes();
      btn.textContent = "✓ 全文索引已就绪";
      btn.disabled = true;
      runSearch(document.getElementById("searchInput").value);
    }
  };

  // 初始化
  if (localStorage.getItem("wb_theme") === "dark") {
    document.documentElement.setAttribute("data-theme", "dark");
  }
  document.getElementById("sidebarFilter").addEventListener("input", e => renderSidebar(e.target.value));
  document.getElementById("searchInput").addEventListener("input", e => runSearch(e.target.value));
  document.addEventListener("keydown", e => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      openSearch();
    } else if (e.key === "Escape") {
      closeSearch();
    }
  });

  renderHome();
})();
"""

INDEX_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>沃伦·巴菲特致股东与合伙人信全集（1956–2026）· 纪念典藏馆</title>
  <link rel="stylesheet" href="style.css" />
</head>
<body>
  <header class="topbar">
    <div class="brand" onclick="window.WBApp.renderHome()">
      <div class="brand-seal">WB</div>
      <div>
        <span class="brand-title">巴菲特七十年编年全集</span>
        <span class="brand-sub">1956 – 2026 · 纪念典藏版</span>
      </div>
    </div>
    <div class="topbar-actions">
      <button class="btn" onclick="window.WBApp.toggleMobileNav()" title="目录" style="display:inline-flex">☰ 目录</button>
      <button class="btn search-trigger" onclick="window.WBApp.openSearch()">
        <span>🔍 检索信件与编年史...</span>
        <span class="kbd">⌘K</span>
      </button>
      <button class="btn" onclick="window.WBApp.toggleTheme()" title="切换日间/夜间模式">◐ 护眼</button>
    </div>
  </header>

  <div class="layout">
    <aside id="sidebar" class="sidebar">
      <div class="sidebar-head">
        <input id="sidebarFilter" class="sidebar-filter" type="text" placeholder="按年份、公司、主题筛选 101 篇..." />
      </div>
      <div id="sidebarList" class="sidebar-list"></div>
    </aside>

    <main id="mainContent" class="main"></main>
  </div>

  <!-- 全局搜索弹窗 -->
  <div id="searchModal" class="modal-backdrop" onclick="if(event.target===this) window.WBApp.closeSearch()">
    <div class="modal">
      <div class="modal-head">
        <span>🔍</span>
        <input id="searchInput" class="modal-input" type="text" placeholder="搜索年份、公司、思想或任意正文句子..." />
        <button class="btn" onclick="window.WBApp.closeSearch()">ESC</button>
      </div>
      <div class="modal-bar">
        <span id="searchStatus">输入关键词开始检索</span>
        <button id="loadFullBtn" class="btn" style="padding:3px 10px;font-size:12px" onclick="window.WBApp.enableFullSearch()">载入 137 万字全文检索</button>
      </div>
      <div id="searchResults" class="modal-results"></div>
    </div>
  </div>

  <script src="data/index.js"></script>
  <script src="app.js"></script>
</body>
</html>
"""


def main():
    os.makedirs(SITE_DIR, exist_ok=True)
    build_data_bundles()
    with open(os.path.join(SITE_DIR, "style.css"), "w", encoding="utf-8") as f:
        f.write(STYLE_CSS)
    with open(os.path.join(SITE_DIR, "app.js"), "w", encoding="utf-8") as f:
        f.write(APP_JS)
    with open(os.path.join(SITE_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(INDEX_HTML)
    print(f"Memorial website built successfully at {os.path.join(SITE_DIR, 'index.html')}")


if __name__ == "__main__":
    main()
