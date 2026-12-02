(function () {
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
