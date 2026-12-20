/* TERRA VILLAGE portal — vanilla JS SPA (hash routing, instant search) */
(() => {
  'use strict';

  const OLD_ORIGIN = 'https://terra-garden-walk-study.kimhj1240.chatgpt.site';
  const CHATBOT_URL = 'https://kimhj1240-crypto.github.io/wonderwoman-aroma-chatbot/';

  const app = document.getElementById('app');
  const cache = {};
  let searchIndexPromise = null;
  let indexMeta = null;

  const $ = (sel, root = document) => root.querySelector(sel);
  const esc = (s) => String(s == null ? '' : s)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');

  async function load(name) {
    if (!cache[name]) {
      cache[name] = fetch('data/' + name + '.json?v=20261220a').then((r) => {
        if (!r.ok) throw new Error('load failed: ' + name);
        return r.json();
      });
    }
    return cache[name];
  }
  async function meta() {
    if (!indexMeta) indexMeta = load('index');
    return indexMeta;
  }
  async function ensureSearchIndex() {
    if (!searchIndexPromise) searchIndexPromise = load('search-index');
    return searchIndexPromise;
  }

  /* ---------- search helpers ---------- */
  const norm = (s) => String(s || '').toLowerCase().replace(/[\s\-_·.,/()'"~!?]+/g, '');

  async function findMatches(query, limit = 40) {
    const q = norm(query);
    if (!q) return [];
    const idx = await ensureSearchIndex();
    const tokens = String(query).toLowerCase().split(/\s+/).map(norm).filter(Boolean);
    const out = [];
    for (const e of idx) {
      const t = norm(e.t), x = norm(e.x), s = norm(e.s);
      let score = 0;
      if (t === q) score += 200;
      else if (t.includes(q)) score += 100;
      if (s.includes(q)) score += 40;
      if (x.includes(q)) score += 25;
      if (!score && tokens.length > 1) {
        if (tokens.every((tk) => t.includes(tk) || x.includes(tk) || s.includes(tk))) score += 15;
      }
      if (score) out.push({ e, score });
    }
    out.sort((a, b) => b.score - a.score);
    return out.slice(0, limit).map((o) => o.e);
  }

  /* ---------- HTML rewriting for legacy article HTML ---------- */
  function rewriteHtml(html, opts = {}) {
    let h = String(html || '');
    // remove scripts/styles/iframes just in case
    h = h.replace(/<script[\s\S]*?<\/script>/gi, '').replace(/<style[\s\S]*?<\/style>/gi, '');
    // lesson relative links -> new routes
    if (opts.lesson) {
      h = h.replace(/href="(?:\.\/)?([a-z0-9-]+)\.html(#[^"]*)?"/gi, (m, slug, hash) => {
        if (slug === 'faq') return `href="#/faq${hash || ''}"`;
        if (slug === 'index') return 'href="#/lessons"';
        return `href="#/lesson/${slug}${hash || ''}"`;
      });
      // lesson image / asset links -> original public assets
      h = h.replace(/(src|href)="assets\//g, `$1="${OLD_ORIGIN}/member-lessons/assets/`);
    }
    // site-absolute links -> original origin
    h = h.replace(/href="\/(?!\/)/g, `href="${OLD_ORIGIN}/`);
    h = h.replace(/src="\/(?!\/)/g, `src="${OLD_ORIGIN}/`);
    return h;
  }

  /* ---------- shared render pieces ---------- */
  function crumbs(items) {
    return `<p class="crumbs">${items.map((it, i) => it.href ? `<a href="${it.href}">${esc(it.label)}</a>` : esc(it.label)).join(' <span aria-hidden="true">›</span> ')}</p>`;
  }
  function pageHead({ eyebrow, title, desc }) {
    return `<header class="page-head">${eyebrow ? `<p class="eyebrow">${esc(eyebrow)}</p>` : ''}<h1>${esc(title)}</h1>${desc ? `<p>${esc(desc)}</p>` : ''}</header>`;
  }
  function chipRow(items, active, attr = 'data-filter') {
    return `<div class="filter-row">${items.map((it) => {
      const val = typeof it === 'string' ? it : it.v;
      const label = typeof it === 'string' ? it : it.l;
      const on = String(active) === String(val) ? ' active' : '';
      return `<button class="chip${on}" ${attr}="${esc(val)}">${esc(label)}</button>`;
    }).join('')}</div>`;
  }

  /* =========================================================== HOME */
  async function viewHome() {
    const counts = await meta();
    const q = sessionStorage.getItem('tv:q') || '';
    app.innerHTML = `
      <section class="hero">
        <h1>무엇을 찾고 계신가요?</h1>
        <p>오일 이름, 증상, 상황, 레시피, 회원 교육까지 — 한 번에 검색해 보세요.</p>
        <div class="search-wrap">
          <div class="search-box">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.5-3.5"></path></svg>
            <input id="q" type="search" placeholder="예: 라벤더, 수면, 두통, 디퓨저, LRP" autocomplete="off" aria-label="통합 검색" value="${esc(q)}">
            <button type="button" id="q-go">검색</button>
          </div>
          <div class="search-results" id="sr" hidden></div>
        </div>
        <div class="chips" aria-label="추천 검색어">
          ${['라벤더', '수면', '두통', '소화', '디퓨저', '비염', 'LRP', '첫 주문'].map((t) => `<button class="chip" data-kw="${esc(t)}">${esc(t)}</button>`).join('')}
        </div>
      </section>

      <section aria-labelledby="cats">
        <div class="section-title"><h2 id="cats">바로가기</h2><span>찾는 항목을 누르면 1~2번 안에 도착합니다</span></div>
        <div class="cat-grid">
          <a class="cat-card" href="#/oils"><div class="cat-ico">🌿</div><h3>오일 찾기</h3><p>라벤더·페퍼민트 등 싱글 오일과 블렌딩 오일의 향·이야기·쓰임새</p><div class="cat-count">싱글 ${counts.oils} · 블렌드 ${counts.blends}</div></a>
          <a class="cat-card" href="#/products"><div class="cat-ico">🧴</div><h3>제품 찾기</h3><p>도테라 코리아 정식 제품명으로 카테고리별 제품과 사용 안내</p><div class="cat-count">${counts.products}개 제품</div></a>
          <a class="cat-card" href="#/recipes"><div class="cat-ico">🧪</div><h3>블렌드 레시피</h3><p>상황별 활용법, 생활 가이드, 공식 레시피, 회원 공유 레시피</p><div class="cat-count">${counts.recipes}개</div></a>
          <a class="cat-card" href="#/learn"><div class="cat-ico">📖</div><h3>아로마 배우기</h3><p>아로마의 이해 8편과 도테라 이야기, 오일 기초 상식</p><div class="cat-count">${counts.learn}편</div></a>
          <a class="cat-card" href="#/lessons"><div class="cat-ico">🎓</div><h3>회원 이용 교육 21편</h3><p>처음 꼭 볼 6편 + 필요할 때 찾아보는 15편 (주문·LRP·배송·디퓨저)</p><div class="cat-count">${counts.lessons}편 · FAQ ${counts.faq}</div></a>
          <a class="cat-card" href="#/resources"><div class="cat-ico">🗂️</div><h3>회원 자료실</h3><p>신규등록 패킷·가입 키트·공식 브로셔·학습 가이드 모음</p><div class="cat-count">${counts.resources}개 자료</div></a>
          <a class="cat-card" href="#/community"><div class="cat-ico">💬</div><h3>커뮤니티</h3><p>회원 공유 레시피와 체험후기, 궁금해요, 혜택·회사 소식</p><div class="cat-count">글 9</div></a>
          <a class="cat-card" href="#/videos"><div class="cat-ico">🎬</div><h3>영상 자료실</h3><p>도테라 공식·교육·활용 영상과 방송 속 아로마 이야기</p><div class="cat-count">영상 ${counts.videos} · 방송 ${counts.media}</div></a>
          <a class="cat-card" href="#/more"><div class="cat-ico">🧭</div><h3>비즈니스 · 더보기</h3><p>비즈니스 아카데미 13강, 자주 묻는 질문 223개, 안내</p><div class="cat-count">아카데미 ${counts.academy}강</div></a>
        </div>
      </section>

      <section class="chatbot-banner" aria-label="아로마 챗봇">
        <div>
          <h3>💬 원더우먼 아로마 챗봇</h3>
          <p>오일 활용법과 제품 이야기를 대화로 물어보고 싶다면 챗봇에서 이어서 찾아보세요.</p>
        </div>
        <a href="${CHATBOT_URL}" target="_blank" rel="noopener">아로마 챗봇 열기 ↗</a>
      </section>

      <section aria-labelledby="quick">
        <div class="section-title"><h2 id="quick">자주 찾는 바로가기</h2></div>
        <div class="quick-links">
          <a class="quick-link" href="#/lessons">처음 꼭 볼 회원 교육 6편 <span>시작하기 →</span></a>
          <a class="quick-link" href="#/faq">자주 묻는 질문 223개 <span>찾아보기 →</span></a>
          <a class="quick-link" href="#/recipes?src=활용법">상황별 활용법 119개 <span>보기 →</span></a>
          <a class="quick-link" href="#/oils">오일 깊이 알아보기 <span>보기 →</span></a>
          <a class="quick-link" href="#/products">제품 카테고리별 찾기 <span>보기 →</span></a>
          <a class="quick-link" href="#/resources">제품리스트 · 가격표 <span>자료실 →</span></a>
        </div>
      </section>

      <p class="notice" style="margin-top:26px">이 페이지의 제품명은 도테라 코리아 정식 명칭을 기준으로 정리했습니다. 제품 사용 전에는 실제 제품의 표시사항과 사용 기준을 꼭 확인해 주세요.</p>
    `;

    const input = $('#q'), sr = $('#sr');
    let t = null;
    const hide = () => { sr.hidden = true; sr.innerHTML = ''; };
    const show = async () => {
      const val = input.value.trim();
      sessionStorage.setItem('tv:q', val);
      if (!val) { hide(); return; }
      const res = await findMatches(val, 18);
      if (!res.length) { sr.innerHTML = `<div class="sr-empty">검색 결과가 없습니다. 다른 낱말로 검색해 보세요.</div>`; sr.hidden = false; return; }
      sr.innerHTML = res.map((e) => `<a class="sr-item" href="${e.u}"><span class="sr-kind">${esc(e.k)}</span><span class="sr-body"><div class="sr-title">${esc(e.t)}</div>${e.s ? `<div class="sr-desc">${esc(e.s)}</div>` : ''}</span></a>`).join('')
        + `<a class="sr-item" href="#/search?q=${encodeURIComponent(val)}"><span class="sr-kind">전체</span><span class="sr-body"><div class="sr-title">‘${esc(val)}’ 전체 결과 보기</div></span></a>`;
      sr.hidden = false;
    };
    input.addEventListener('input', () => { clearTimeout(t); t = setTimeout(show, 160); });
    input.addEventListener('focus', () => { if (input.value.trim()) show(); });
    input.addEventListener('keydown', (ev) => { if (ev.key === 'Enter') { ev.preventDefault(); go(`#/search?q=${encodeURIComponent(input.value.trim())}`); } });
    $('#q-go').addEventListener('click', () => go(`#/search?q=${encodeURIComponent(input.value.trim())}`));
    document.querySelectorAll('[data-kw]').forEach((b) => b.addEventListener('click', () => { input.value = b.dataset.kw; go(`#/search?q=${encodeURIComponent(b.dataset.kw)}`); }));
    if (!window.__tvHomeHide) { window.__tvHomeHide = true; document.addEventListener('click', (ev) => { if (!ev.target.closest('.search-wrap')) { const el = document.querySelector('.search-results'); if (el) { el.hidden = true; el.innerHTML = ''; } } }); }
    if (input.value.trim()) show();
  }

  /* =========================================================== SEARCH */
  async function viewSearch(params) {
    const q = params.get('q') || '';
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '검색' }])}
      <div class="search-wrap" style="max-width:100%;margin:0 0 8px">
        <div class="search-box">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.5-3.5"></path></svg>
          <input id="sq" type="search" aria-label="통합 검색" value="${esc(q)}" placeholder="오일·증상·상황·자료명 검색">
          <button id="sq-go" type="button">검색</button>
        </div>
      </div>
      <div id="sres" class="grid two" style="margin-top:18px"></div>
    `;
    const doSearch = async (val) => {
      const list = await findMatches(val, 80);
      const box = $('#sres');
      if (!val.trim()) { box.innerHTML = '<div class="empty">검색어를 입력해 주세요.</div>'; return; }
      if (!list.length) { box.innerHTML = `<div class="empty">‘${esc(val)}’에 대한 결과가 없습니다.<br>오일 이름이나 증상, 상황을 다른 낱말로 검색해 보세요.</div>`; return; }
      const parts = [`<p class="count-note" style="grid-column:1/-1">‘${esc(val)}’ 검색 결과 ${list.length}건</p>`];
      parts.push(list.map((e) => `<a class="card" href="${e.u}"><span class="sub">${esc(e.k)}</span><h3>${esc(e.t)}</h3>${e.s ? `<p>${esc(e.s)}</p>` : ''}</a>`).join(''));
      box.innerHTML = parts.join('');
    };
    const qi = $('#sq');
    qi.addEventListener('keydown', (ev) => { if (ev.key === 'Enter') { go(`#/search?q=${encodeURIComponent(qi.value.trim())}`); } });
    $('#sq-go').addEventListener('click', () => go(`#/search?q=${encodeURIComponent(qi.value.trim())}`));
    await doSearch(q);
  }

  /* =========================================================== OILS */
  async function viewOils() {
    const data = await load('oils');
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '오일 찾기' }])}
      ${pageHead({ eyebrow: 'OILS', title: '오일 찾기', desc: '싱글 오일 51종과 블렌딩 오일을 향과 이름으로 찾아보세요.' })}
      <div class="toolbar"><input id="of" type="search" placeholder="오일 이름·영문명·향으로 찾기" aria-label="오일 검색"></div>
      <div class="filter-row" id="otabs">
        <button class="chip active" data-tab="single">싱글 오일 ${data.oils.length}</button>
        <button class="chip" data-tab="blend">블렌딩 오일 ${data.blends.length}</button>
      </div>
      <div id="olist" class="grid"></div>
      ${data.notes && data.notes.length ? `<h2 class="res-group">더 읽어보기</h2><div id="notes" class="grid"></div>` : ''}
    `;
    const listEl = $('#olist');
    let tab = 'single';
    const render = () => {
      const q = norm($('#of').value);
      if (tab === 'single') {
        const items = data.oils.filter((o) => !q || norm(o.name + ' ' + o.english + ' ' + o.latin + ' ' + o.part + ' ' + o.scent + ' ' + (o.tags || []).join(' ')).includes(q));
        listEl.innerHTML = items.length ? items.map((o) => `<a class="card" href="#/oil/${o.id}"><span class="sub">${esc(o.part || '싱글 오일')}</span><h3>${esc(o.name)}</h3><p>${esc(o.tagline || o.scent || '')}</p></a>`).join('') : '<div class="empty">해당하는 오일이 없습니다.</div>';
      } else {
        const items = data.blends.filter((b) => !q || norm(b.name + ' ' + (b.descriptor || '') + ' ' + (b.ingredients || []).join(' ')).includes(q));
        listEl.innerHTML = items.length ? items.map((b) => `<a class="card" href="#/blend/${b.id}"><span class="sub">블렌딩 오일</span><h3>${esc(b.name)}</h3><p>${esc(b.descriptor || '')}</p>${b.ingredients && b.ingredients.length ? `<div class="ing">${esc(b.ingredients.join(' · '))}</div>` : ''}</a>`).join('') : '<div class="empty">해당하는 오일이 없습니다.</div>';
      }
    };
    document.querySelectorAll('#otabs .chip').forEach((b) => b.addEventListener('click', () => { tab = b.dataset.tab; document.querySelectorAll('#otabs .chip').forEach((x) => x.classList.toggle('active', x === b)); render(); }));
    $('#of').addEventListener('input', render);
    if (data.notes && data.notes.length) {
      $('#notes').innerHTML = data.notes.map((n) => `<div class="card"><span class="sub">오일 이야기</span><h3>${esc(n.title)}</h3><div class="article" style="font-size:15px">${rewriteHtml(n.bodyHtml)}</div></div>`).join('');
    }
    render();
  }

  async function viewOil(id) {
    const data = await load('oils');
    const o = data.oils.find((x) => x.id === id);
    if (!o) return notFound();
    const prods = (await load('products')).filter((p) => p.plantId === id);
    const related = data.oils.filter((x) => x.id !== id && (x.tags || []).some((t) => (o.tags || []).includes(t))).slice(0, 4);
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '오일 찾기', href: '#/oils' }, { label: o.name }])}
      <article class="detail">
        <p class="eyebrow">오일 · ${esc(o.part || '에센셜 오일')}</p>
        <h1>${esc(o.name)}</h1>
        <p class="meta">${esc(o.english || '')}${o.latin ? ' · ' + esc(o.latin) : ''}</p>
        ${o.tagline ? `<p class="lead">${esc(o.tagline)}</p>` : ''}
        <div class="article">
          ${o.scent ? `<p><strong>향</strong> · ${esc(o.scent)}</p>` : ''}
          ${o.story ? `<p><strong>이야기</strong> · ${esc(o.story)}</p>` : ''}
          ${o.tags && o.tags.length ? `<p>${o.tags.map((t) => `<span class="tag">${esc(t)}</span>`).join('')}</p>` : ''}
          ${o.harvest && o.harvest.text ? `<div class="notice"><strong>한 병의 이야기</strong> · ${esc(o.harvest.text)}</div>` : ''}
          ${o.bodyHtml ? `<hr style="border:0;border-top:1px solid var(--line);margin:18px 0"><h2>식물 기본 정보</h2>${rewriteHtml(o.bodyHtml)}` : ''}
          ${o.pips ? `<p style="font-size:14px"><a href="${esc(o.pips)}" target="_blank" rel="noopener">도테라 공식 제품 정보(PIP) 보기 ↗</a></p>` : ''}
        </div>
        ${prods.length ? `<div class="back-row">${prods.map((p) => `<a class="btn" href="#/product/${p.id}">제품 보기 · ${esc(p.name)}</a>`).join('')}</div>` : ''}
      </article>
      ${related.length ? `<div class="section-title"><h2>비슷한 향의 오일</h2></div><div class="grid">${related.map((r) => `<a class="card" href="#/oil/${r.id}"><span class="sub">${esc(r.part || '오일')}</span><h3>${esc(r.name)}</h3><p>${esc(r.tagline || r.scent || '')}</p></a>`).join('')}</div>` : ''}
    `;
  }

  async function viewBlend(id) {
    const data = await load('oils');
    const b = data.blends.find((x) => x.id === id);
    if (!b) return notFound();
    const prods = (await load('products')).filter((p) => p.id === b.productId || p.plantId === b.id || norm(p.name) === norm(b.name));
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '오일 찾기', href: '#/oils' }, { label: b.name }])}
      <article class="detail">
        <p class="eyebrow">블렌딩 오일</p>
        <h1>${esc(b.name)}</h1>
        ${b.descriptor ? `<p class="lead">${esc(b.descriptor)}</p>` : ''}
        ${b.ingredients && b.ingredients.length ? `<div class="article"><h2>블렌드 구성</h2><p>${b.ingredients.map((x) => `<span class="chip" style="cursor:default">${esc(x)}</span>`).join(' ')}</p></div>` : ''}
        ${b.bodyHtml ? `<div class="article">${rewriteHtml(b.bodyHtml)}</div>` : ''}
        ${prods.length ? `<div class="back-row">${prods.map((p) => `<a class="btn" href="#/product/${p.id}">제품 보기 · ${esc(p.name)}</a>`).join('')}</div>` : ''}
        <div class="back-row"><a class="btn" href="#/oils">← 오일 목록</a></div>
      </article>
    `;
  }

  /* =========================================================== PRODUCTS */
  async function viewProducts(params) {
    const products = await load('products');
    const cats = [...new Set(products.map((p) => p.category))];
    let active = params.get('cat') || 'all';
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '제품 찾기' }])}
      ${pageHead({ eyebrow: 'PRODUCTS', title: '제품 찾기', desc: '도테라 코리아 정식 제품명 기준 · 카테고리별로 찾아보세요.' })}
      <div class="toolbar"><input id="pf" type="search" placeholder="제품 이름으로 찾기" aria-label="제품 검색"></div>
      <div class="filter-row" id="pcats"></div>
      <div id="plist" class="grid"></div>
    `;
    const renderTabs = () => {
      const labels = { all: '전체', single: '싱글 오일', blend: '블렌딩 오일', supplement: '건강·영양 제품', skin: '스킨케어', household: '생활·세정 제품', other: '키트·기타' };
      $('#pcats').innerHTML = ['all', ...cats].map((c) => `<button class="chip${active === c ? ' active' : ''}" data-cat="${c}">${esc(labels[c] || c)}</button>`).join('');
      document.querySelectorAll('#pcats .chip').forEach((b) => b.addEventListener('click', () => { active = b.dataset.cat; renderTabs(); render(); }));
    };
    const render = () => {
      const q = norm($('#pf').value);
      const items = products.filter((p) => (active === 'all' || p.category === active) && (!q || norm(p.name + ' ' + p.lead + ' ' + p.ingredients + ' ' + (p.uses || []).join(' ')).includes(q)));
      $('#plist').innerHTML = items.length ? items.map((p) => `<a class="card" href="#/product/${p.id}"><span class="sub">${esc(p.categoryLabel)}</span><h3>${esc(p.name)}</h3><p>${esc(p.lead || p.ingredients || '')}</p></a>`).join('') : '<div class="empty">해당하는 제품이 없습니다.</div>';
    };
    $('#pf').addEventListener('input', render);
    renderTabs(); render();
  }

  async function viewProduct(id) {
    const products = await load('products');
    const p = products.find((x) => x.id === id);
    if (!p) return notFound();
    const oils = await load('oils');
    const oil = p.plantId ? oils.oils.find((o) => o.id === p.plantId) : null;
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '제품 찾기', href: '#/products' }, { label: p.name }])}
      <article class="detail">
        <p class="eyebrow">${esc(p.categoryLabel)}</p>
        <h1>${esc(p.name)}</h1>
        ${p.lead ? `<p class="lead">${esc(p.lead)}</p>` : ''}
        <div class="article">
          ${p.ingredients ? `<h2>무엇인가요</h2><p>${esc(p.ingredients)}</p>` : ''}
          ${p.uses && p.uses.length ? `<h2>이렇게 사용해요</h2><ul>${p.uses.map((u) => `<li>${esc(u)}</li>`).join('')}</ul>` : ''}
          ${p.caution ? `<h2>주의해 주세요</h2><p>${esc(p.caution)}</p>` : ''}
          ${!p.lead && !p.ingredients && !(p.uses && p.uses.length) ? '<p>이 제품의 상세 안내는 준비 중입니다.</p>' : ''}
        </div>
        ${oil ? `<div class="back-row"><a class="btn" href="#/oil/${oil.id}">🌿 ${esc(oil.name)} 오일 해설 보기</a></div>` : ''}
        <div class="back-row"><a class="btn" href="#/products">← 제품 목록</a></div>
      </article>
    `;
  }

  /* =========================================================== RECIPES */
  async function viewRecipes(params) {
    const all = await load('recipes');
    let src = params.get('src') || '전체';
    let q = '';
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '블렌드 레시피' }])}
      ${pageHead({ eyebrow: 'RECIPES', title: '블렌드 레시피', desc: '상황별 활용법 · 생활 가이드 · 도테라 공식 레시피 · 회원 공유 레시피를 모았습니다.' })}
      <div class="toolbar"><input id="rf" type="search" placeholder="증상·상황·오일 이름으로 찾기 (예: 수면, 두통, 라벤더)" aria-label="레시피 검색"></div>
      <div class="filter-row" id="rsrc"></div>
      <p class="count-note" id="rcount"></p>
      <div id="rlist" class="grid two"></div>
    `;
    const sources = ['전체', ...new Set(all.map((r) => r.source))];
    const renderTabs = () => {
      $('#rsrc').innerHTML = sources.map((s) => `<button class="chip${src === s ? ' active' : ''}" data-src="${esc(s)}">${esc(s)}</button>`).join('');
      document.querySelectorAll('#rsrc .chip').forEach((b) => b.addEventListener('click', () => { src = b.dataset.src; renderTabs(); render(); }));
    };
    const render = () => {
      const nq = norm(q);
      const items = all.filter((r) => (src === '전체' || r.source === src) && (!nq || norm([r.title, r.category, r.recipe, (r.steps || []).join(' '), r.note, (r.oils || []).join(' ')].join(' ')).includes(nq)));
      $('#rcount').textContent = `${items.length}개`;
      $('#rlist').innerHTML = items.length ? items.slice(0, 120).map((r) => {
        const snippet = (r.steps && r.steps[0]) ? r.steps[0] : '';
        return `<a class="card" href="#/recipe/${encodeURIComponent(r.id)}">
          <span class="sub">${esc(r.source)} · ${esc(r.category || '')}</span>
          <h3>${esc(r.title)}</h3>
          ${r.recipe ? `<p>${esc(r.recipe)}</p>` : `<p>${esc(snippet)}</p>`}
        </a>`;
      }).join('') + (items.length > 120 ? `<p class="count-note" style="grid-column:1/-1">상위 120개만 표시했습니다. 검색어로 좁혀 보세요.</p>` : '') : '<div class="empty">해당하는 레시피가 없습니다.</div>';
    };
    $('#rf').addEventListener('input', (e) => { q = e.target.value; render(); });
    renderTabs(); render();
  }

  function dictEscape(obj) { return esc(obj || ''); }

  async function viewRecipe(id) {
    const all = await load('recipes');
    const r = all.find((x) => x.id === id);
    if (!r) return notFound();
    const oilNames = (r.oils || []);
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '블렌드 레시피', href: '#/recipes' }, { label: r.title }])}
      <article class="detail">
        <p class="eyebrow">${esc(r.source)} · ${esc(r.category || '')}</p>
        <h1>${esc(r.title)}</h1>
        ${r.author ? `<p class="meta">작성 · ${esc(r.author)}</p>` : ''}
        ${r.recipe ? `<p class="lead">${esc(r.recipe)}</p>` : ''}
        <div class="article">
          ${r.steps && r.steps.length ? `<h2>사용 방법</h2><ol>${r.steps.map((s) => `<li>${esc(s)}</li>`).join('')}</ol>` : ''}
          ${r.note ? `<div class="notice">${esc(r.note)}</div>` : ''}
          ${oilNames.length ? `<h2>함께 쓰이는 오일</h2><p>${oilNames.map((n) => `<span class="chip" style="cursor:default">${esc(n)}</span>`).join(' ')}</p>` : ''}
          ${r.related && r.related.length ? `<h2>관련 주제</h2><p>${r.related.map((n) => `<span class="chip" style="cursor:default">${esc(n)}</span>`).join(' ')}</p>` : ''}
        </div>
        ${r.sourceUrl ? `<div class="back-row"><a class="btn" href="${esc(r.sourceUrl)}" target="_blank" rel="noopener">도테라 공식 안내 보기 ↗</a></div>` : ''}
        <div class="back-row"><a class="btn" href="#/recipes">← 레시피 목록</a></div>
      </article>
    `;
  }

  /* =========================================================== LEARN */
  async function viewLearn() {
    const data = await load('learn');
    const kinds = ['전체', ...new Set(data.map((l) => l.kind))];
    let active = params0('k') || '전체';
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '아로마 배우기' }])}
      ${pageHead({ eyebrow: 'LEARN', title: '아로마 배우기', desc: '처음 접하는 분을 위한 아로마의 이해와 도테라 이야기입니다.' })}
      <div class="filter-row" id="lk"></div>
      <div id="llist" class="grid two"></div>
    `;
    const render = () => {
      const items = data.filter((l) => active === '전체' || l.kind === active);
      $('#llist').innerHTML = items.map((l) => `<a class="card" href="#/learn/${l.id}"><span class="sub">${esc(l.kind)}</span><h3>${esc(l.title)}</h3><p>${esc(l.summary || '')}</p></a>`).join('');
    };
    $('#lk').innerHTML = kinds.map((k) => `<button class="chip${active === k ? ' active' : ''}" data-k="${esc(k)}">${esc(k)}</button>`).join('');
    document.querySelectorAll('#lk .chip').forEach((b) => b.addEventListener('click', () => { active = b.dataset.k; viewLearn2(active); }));
    render();
  }
  async function viewLearn2(active) {
    const data = await load('learn');
    const kinds = ['전체', ...new Set(data.map((l) => l.kind))];
    $('#lk').innerHTML = kinds.map((k) => `<button class="chip${active === k ? ' active' : ''}" data-k="${esc(k)}">${esc(k)}</button>`).join('');
    document.querySelectorAll('#lk .chip').forEach((b) => b.addEventListener('click', () => viewLearn2(b.dataset.k)));
    const items = data.filter((l) => active === '전체' || l.kind === active);
    $('#llist').innerHTML = items.map((l) => `<a class="card" href="#/learn/${l.id}"><span class="sub">${esc(l.kind)}</span><h3>${esc(l.title)}</h3><p>${esc(l.summary || '')}</p></a>`).join('');
  }
  async function viewLearnDetail(id) {
    const data = await load('learn');
    const l = data.find((x) => x.id === id);
    if (!l) return notFound();
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '아로마 배우기', href: '#/learn' }, { label: l.title }])}
      <article class="detail">
        <p class="eyebrow">${esc(l.kind)}</p>
        <h1>${esc(l.title)}</h1>
        ${l.summary ? `<p class="lead">${esc(l.summary)}</p>` : ''}
        <div class="article">${rewriteHtml(l.bodyHtml)}</div>
        <div class="back-row"><a class="btn" href="#/learn">← 배우기 목록</a></div>
      </article>
    `;
  }

  /* =========================================================== LESSONS */
  async function viewLessons() {
    const lessons = await load('lessons');
    const first = lessons.filter((l) => l.first > 0).sort((a, b) => a.first - b.first);
    const rest = lessons.filter((l) => !l.first);
    const groups = [...new Set(rest.map((l) => l.group))];
    const card = (l) => `<a class="lesson-card" href="#/lesson/${l.slug}">
        <span class="lesson-no">${l.no}</span>
        <span><span class="badge">${l.no}편 · ${esc(l.group)}</span><h3>${esc(l.title)}</h3><p>${esc(l.desc)}</p></span>
      </a>`;
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '회원 이용 가이드' }])}
      ${pageHead({ eyebrow: 'MEMBER GUIDE', title: '회원 이용 교육 21편', desc: '처음 꼭 볼 6편을 순서대로, 필요할 때는 주제별 15편을 찾아보세요.' })}
      <div class="filter-row"><a class="chip big" href="#/faq">자주 묻는 질문 223개 →</a></div>
      <h2 class="group-title">처음 꼭 볼 교육 <small>6편 · 순서대로</small></h2>
      <div class="grid two">${first.map(card).join('')}</div>
      ${groups.map((g) => `<h2 class="group-title">${esc(g)} <small>${rest.filter((l) => l.group === g).length}편</small></h2><div class="grid two">${rest.filter((l) => l.group === g).map(card).join('')}</div>`).join('')}
    `;
  }

  async function viewLesson(slug) {
    const lessons = await load('lessons');
    const idx = lessons.findIndex((l) => l.slug === slug);
    if (idx < 0) return notFound();
    const l = lessons[idx];
    const ordered = [...lessons].sort((a, b) => (a.first > 0 && b.first > 0) ? a.first - b.first : (a.first > 0 ? -1 : b.first > 0 ? 1 : a.no - b.no));
    const oi = ordered.findIndex((x) => x.slug === slug);
    const prev = ordered[oi - 1], next = ordered[oi + 1];
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '회원 이용 교육', href: '#/lessons' }, { label: l.title }])}
      <article class="detail">
        <p class="eyebrow">MEMBER GUIDE · ${l.no}편 · ${esc(l.group)}</p>
        <div class="article">${rewriteHtml(l.html, { lesson: true })}</div>
        <div class="pager">
          ${prev ? `<a href="#/lesson/${prev.slug}"><span>← 이전</span>${prev.no}편 · ${esc(prev.title)}</a>` : '<span></span>'}
          ${next ? `<a href="#/lesson/${next.slug}" style="text-align:right"><span>다음 →</span>${next.no}편 · ${esc(next.title)}</a>` : '<span></span>'}
        </div>
        <div class="back-row"><a class="btn" href="#/lessons">← 교육 목록</a><a class="btn" href="#/faq">자주 묻는 질문 보기</a></div>
      </article>
    `;
  }

  /* =========================================================== FAQ */
  async function viewFaq() {
    const faq = await load('faq');
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '자주 묻는 질문' }])}
      ${pageHead({ eyebrow: 'FAQ', title: '자주 묻는 질문', desc: '회원이 궁금해하는 질문 223개를 모았습니다. 질문을 누르면 해당 교육의 답으로 이동합니다.' })}
      <div class="toolbar"><input id="ff" type="search" placeholder="궁금한 것을 검색해 보세요 (예: LRP, 갱신, 배송)" aria-label="질문 검색"></div>
      <p class="count-note" id="fcount"></p>
      <div id="flist"></div>
    `;
    const render = () => {
      const q = norm($('#ff').value);
      const items = faq.filter((f) => !q || norm(f.q).includes(q));
      $('#fcount').textContent = `${items.length}개 질문`;
      $('#flist').innerHTML = items.slice(0, 200).map((f) => `<div class="faq-item"><a href="${f.lesson ? '#/lesson/' + f.lesson + (f.anchor ? '#' + f.anchor : '') : '#/lessons'}"><span class="q-mark">Q</span><span>${esc(f.q)}</span></a></div>`).join('')
        + (items.length > 200 ? `<p class="count-note">상위 200개만 표시했습니다. 검색어로 좁혀 보세요.</p>` : '');
    };
    $('#ff').addEventListener('input', render);
    render();
  }

  /* =========================================================== RESOURCES */
  async function viewResources() {
    const res = await load('resources');
    const groups = [...new Set(res.map((r) => r.group))];
    let active = '전체';
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '회원 자료실' }])}
      ${pageHead({ eyebrow: 'MEMBER RESOURCES', title: '회원 자료실', desc: '신규등록 패킷, 공식 브로셔, 학습 가이드 등 회원 안내 자료를 모았습니다.' })}
      <div class="filter-row" id="rg"></div>
      <div class="toolbar"><input id="rsearch" type="search" placeholder="자료명 검색" aria-label="자료 검색"></div>
      <div id="rbody"></div>
    `;
    const render = () => {
      const q = norm($('#rsearch').value);
      const items = res.filter((r) => (active === '전체' || r.group === active) && (!q || norm(r.title + ' ' + r.body + ' ' + (r.tags || []).join(' ') + ' ' + r.group).includes(q)));
      const gs = [...new Set(items.map((r) => r.group))];
      $('#rbody').innerHTML = gs.length ? gs.map((g) => `<h2 class="res-group">${esc(g)} <small style="font-size:13px;color:var(--muted);font-weight:400">${items.filter((r) => r.group === g).length}개</small></h2>` + items.filter((r) => r.group === g).map((r) => `<div class="res-item"><h3>${esc(r.title)}</h3>${r.meta ? `<p class="meta">${esc(r.meta)}</p>` : ''}${r.body ? `<p>${esc(r.body)}</p>` : ''}${r.url ? `<a class="go" href="${esc(r.url)}" target="_blank" rel="noopener">자료 열기 ↗</a>` : ''}</div>`).join('')).join('') : '';
    };
    $('#rg').innerHTML = ['전체', ...groups].map((g) => `<button class="chip${g === active ? ' active' : ''}" data-g="${esc(g)}">${esc(g.replace(' · 학습 가이드', ''))}</button>`).join('');
    document.querySelectorAll('#rg .chip').forEach((b) => b.addEventListener('click', () => { active = b.dataset.g; document.querySelectorAll('#rg .chip').forEach((x) => x.classList.toggle('active', x === b)); render(); }));
    $('#rsearch').addEventListener('input', render);
    render();
  }

  /* =========================================================== COMMUNITY */
  async function viewCommunity() {
    const c = await load('community');
    const recipeCards = c.recipes.map((r) => `<a class="card" href="#/recipe/${encodeURIComponent(r.id)}"><span class="sub">회원 공유 레시피 · ${esc(r.author)}</span><h3>${esc(r.title)}</h3><p>${esc(r.recipe)}</p></a>`).join('');
    const reviews = c.reviews.map((r) => `<details class="res-item"><summary style="cursor:pointer"><strong>${esc(r.title)}</strong> <span style="font-size:13px;color:var(--gold)">${esc(r.author)} · ${esc(r.date)}</span></summary><p style="margin-top:8px;white-space:pre-line">${esc(r.body)}</p></details>`).join('');
    const questions = c.questions.map((q) => `<details class="res-item"><summary style="cursor:pointer"><strong>${esc(q.title)}</strong> <span style="font-size:13px;color:var(--gold)">${esc(q.author)} · ${esc(q.date)}</span></summary><p style="margin-top:8px">${esc(q.body)}</p>${(q.answers || []).map((a) => `<div class="notice" style="margin-top:8px"><strong>답변 · ${esc(a.author)}</strong><br>${esc(a.body)}</div>`).join('')}</details>`).join('');
    const news = c.news.map((n) => `<details class="res-item"><summary style="cursor:pointer"><strong>${esc(n.title)}</strong> <span style="font-size:13px;color:var(--gold)">${esc(n.date)}</span></summary><p style="margin-top:8px">${esc(n.body)}</p></details>`).join('');
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '커뮤니티' }])}
      ${pageHead({ eyebrow: 'COMMUNITY', title: '커뮤니티', desc: '회원들의 레시피와 체험 이야기, 궁금한 질문과 회사 소식을 모았습니다.' })}
      <h2 class="res-group">공유 레시피 <small style="font-size:13px;color:var(--muted);font-weight:400">${c.recipes.length}개</small></h2>
      <div class="grid two">${recipeCards}</div>
      <h2 class="res-group">체험후기 <small style="font-size:13px;color:var(--muted);font-weight:400">${c.reviews.length}개</small></h2>
      ${reviews}
      <h2 class="res-group">궁금해요 <small style="font-size:13px;color:var(--muted);font-weight:400">${c.questions.length}개</small></h2>
      ${questions}
      <h2 class="res-group">회원혜택 · 회사 소식 <small style="font-size:13px;color:var(--muted);font-weight:400">${c.news.length}개</small></h2>
      ${news}
    `;
  }

  /* =========================================================== VIDEOS & MEDIA */
  async function viewVideos() {
    const vids = await load('videos');
    const cats = ['전체', ...new Set(vids.flatMap((v) => v.categories || []))];
    let active = '전체', q = '', shown = 60;
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '영상 자료실' }])}
      ${pageHead({ eyebrow: 'VIDEOS', title: '영상 자료실', desc: '도테라 공식·교육·활용 영상 365편을 제목과 주제로 찾아보세요.' })}
      <div class="toolbar"><input id="vf" type="search" placeholder="영상 제목·주제 검색" aria-label="영상 검색"></div>
      <div class="filter-row" id="vc"></div>
      <p class="count-note" id="vcount"></p>
      <div id="vlist" class="grid"></div>
    `;
    const render = () => {
      const nq = norm(q);
      const items = vids.filter((v) => (active === '전체' || (v.categories || []).includes(active)) && (!nq || norm(v.title + ' ' + (v.keywords || []).join(' ') + ' ' + v.publisher + ' ' + (v.categories || []).join(' ')).includes(nq)));
      $('#vcount').textContent = `${items.length}개 영상`;
      $('#vlist').innerHTML = items.slice(0, shown).map((v) => `<a class="card" href="${esc(v.url)}" target="_blank" rel="noopener"><span class="sub">${esc((v.categories || []).join(' · ') || '영상')}</span><h3>${esc(v.title)}</h3><p>${esc(v.publisher || '')}</p></a>`).join('') + (items.length > shown ? `<button class="btn" id="vmore" style="grid-column:1/-1;justify-content:center">더 보기 (${items.length - shown}개)</button>` : '');
      const mb = $('#vmore'); if (mb) mb.addEventListener('click', () => { shown += 60; render(); });
    };
    $('#vc').innerHTML = cats.map((c) => `<button class="chip${active === c ? ' active' : ''}" data-c="${esc(c)}">${esc(c)}</button>`).join('');
    document.querySelectorAll('#vc .chip').forEach((b) => b.addEventListener('click', () => { active = b.dataset.c; document.querySelectorAll('#vc .chip').forEach((x) => x.classList.toggle('active', x === b)); shown = 60; render(); }));
    $('#vf').addEventListener('input', (e) => { q = e.target.value; shown = 60; render(); });
    render();
  }

  async function viewMedia() {
    const media = await load('media');
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '방송·SNS 속 에센셜 오일' }])}
      ${pageHead({ eyebrow: 'MEDIA', title: '방송·SNS 속 에센셜 오일', desc: '방송과 SNS에서 소개된 아로마 오일 이야기입니다.' })}
      <div class="grid two">${media.map((m) => `<a class="card" href="${esc(m.url)}" target="_blank" rel="noopener"><span class="sub">${esc(m.source)}</span><h3>${esc(m.title)}</h3><p>YouTube에서 보기 ↗</p></a>`).join('')}</div>
    `;
  }

  /* =========================================================== MORE / ACADEMY */
  async function viewMore() {
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '더보기' }])}
      ${pageHead({ eyebrow: 'MORE', title: '더보기', desc: '비즈니스 아카데미와 방송 영상, 자주 묻는 질문을 모았습니다.' })}
      <div class="cat-grid">
        <a class="cat-card" href="#/academy"><div class="cat-ico">🧭</div><h3>비즈니스 아카데미</h3><p>원더우먼 그룹 비즈니스 아카데미 입문 13강 목록</p></a>
        <a class="cat-card" href="#/videos"><div class="cat-ico">🎬</div><h3>영상 자료실</h3><p>도테라 공식·교육·활용 영상 365편</p></a>
        <a class="cat-card" href="#/media"><div class="cat-ico">📺</div><h3>방송·SNS 속 오일</h3><p>방송과 SNS에서 소개된 아로마 이야기 11편</p></a>
        <a class="cat-card" href="#/faq"><div class="cat-ico">❓</div><h3>자주 묻는 질문</h3><p>회원이 궁금해하는 질문 223개</p></a>
        <a class="cat-card" href="${CHATBOT_URL}" target="_blank" rel="noopener"><div class="cat-ico">💬</div><h3>원더우먼 아로마 챗봇</h3><p>오일 활용법을 대화로 물어보는 아로마 챗봇 열기 ↗</p></a>
        <a class="cat-card" href="https://www.doterra.com/KR/ko_KR/" target="_blank" rel="noopener"><div class="cat-ico">🌐</div><h3>도테라 공식 홈페이지</h3><p>도테라 코리아 공식 안내 ↗</p></a>
      </div>
    `;
  }

  async function viewAcademy() {
    const list = await load('academy');
    app.innerHTML = `
      ${crumbs([{ label: '홈', href: '#/' }, { label: '비즈니스 아카데미' }])}
      ${pageHead({ eyebrow: 'BUSINESS ACADEMY', title: '원더우먼 그룹 비즈니스 아카데미', desc: '도테라 사업의 시작부터 실천 계획까지 이어지는 입문 13강입니다.' })}
      <div class="grid two">${list.map((a) => `<div class="card"><span class="sub">${esc(a.id)}</span><h3>${esc(a.title)}</h3><p>${esc(a.desc)}</p></div>`).join('')}</div>
      <p class="notice">아카데미 강의 본문은 회원 교육 자료로 별도 보관되어 있습니다. 강의를 이어서 들으려면 원래 회원 공간의 비즈니스 아카데미를 이용해 주세요.</p>
    `;
  }

  function params0(key) {
    const h = location.hash.split('?')[1] || '';
    return new URLSearchParams(h).get(key);
  }

  async function notFound() {
    app.innerHTML = `<div class="empty"><h1>찾는 페이지가 없습니다</h1><p><a class="btn" href="#/">홈으로 돌아가기</a></p></div>`;
  }

  /* =========================================================== ROUTER */
  function parseHash() {
    let h = location.hash.replace(/^#/, '') || '/';
    const [beforeQ, queryPart] = h.split('?');
    const [pathPart] = beforeQ.split('#');
    const params = new URLSearchParams(queryPart || '');
    const segs = pathPart.split('/').filter(Boolean).map((s) => { try { return decodeURIComponent(s); } catch (e) { return s; } });
    return { segs, params };
  }
  function go(hash) { if (location.hash === hash) route(); else location.hash = hash; }

  let routeToken = 0;
  async function route() {
    const token = ++routeToken;
    const { segs, params } = parseHash();
    const view = segs[0] || 'home';
    closeNav();
    window.scrollTo(0, 0);
    document.querySelectorAll('.main-nav a').forEach((a) => {
      const href = a.getAttribute('href') || '';
      a.classList.toggle('active', href !== '#/more' && (href === '#/home' ? view === 'home' : href === '#/' + view));
    });
    try {
      if (view === 'home' || view === '') await viewHome();
      else if (view === 'search') await viewSearch(params);
      else if (view === 'oils') await viewOils();
      else if (view === 'oil') await viewOil(segs[1]);
      else if (view === 'blend') await viewBlend(segs[1]);
      else if (view === 'products') await viewProducts(params);
      else if (view === 'product') await viewProduct(segs[1]);
      else if (view === 'recipes') await viewRecipes(params);
      else if (view === 'recipe') await viewRecipe(segs[1]);
      else if (view === 'learn') await viewLearn();
      else if (view === 'lesson') await viewLesson(segs[1]);
      else if (view === 'lessons') await viewLessons();
      else if (view === 'faq') await viewFaq();
      else if (view === 'resources') await viewResources();
      else if (view === 'community') await viewCommunity();
      else if (view === 'videos') await viewVideos();
      else if (view === 'media') await viewMedia();
      else if (view === 'more') await viewMore();
      else if (view === 'academy') await viewAcademy();
      else await notFound();
      if (token !== routeToken) return;
      // scroll to anchor if present inside lesson page
      const hashAnchor = (location.hash.split('#')[2] || '');
      if (hashAnchor) {
        setTimeout(() => { const el = document.getElementById(hashAnchor); if (el) el.scrollIntoView({ block: 'start' }); else window.scrollTo(0, 0); }, 40);
      } else {
        window.scrollTo(0, 0);
      }
    } catch (err) {
      console.error(err);
      app.innerHTML = `<div class="empty"><h1>자료를 불러오지 못했습니다</h1><p>잠시 후 다시 시도해 주세요.</p></div>`;
    }
  }

  /* ---------- mobile nav ---------- */
  const navToggle = document.getElementById('nav-toggle');
  const nav = document.getElementById('main-nav');
  function closeNav() { if (nav) nav.classList.remove('open'); if (navToggle) navToggle.setAttribute('aria-expanded', 'false'); }
  if (navToggle) navToggle.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    navToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  window.addEventListener('hashchange', route);
  route();
})();
