# -*- coding: utf-8 -*-
"""
사료나라(운영: 주식회사 빅블루웨이브) 사료원료 사이트 생성기

사용법:  python build.py
- data/ingredients.json (원료 20종)과 data/site.json (회사 정보)을 읽어
  모든 HTML 페이지를 다시 만듭니다.
- 원료 내용이나 회사 정보를 고친 뒤에는 이 스크립트만 다시 실행하면 됩니다.
- 표준 라이브러리만 사용합니다 (설치할 패키지 없음).
"""
import json, os, re, html
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(ROOT, 'data', 'site.json'), encoding='utf-8'))
ITEMS = json.load(open(os.path.join(ROOT, 'data', 'ingredients.json'), encoding='utf-8'))
SUPPLY = json.load(open(os.path.join(ROOT, 'data', 'supply.json'), encoding='utf-8'))
GROUPS = ['단백질원', '에너지원', '섬유원', '광물질·완충']
# (분류 표시, 제목, 많이 쓰는 원료, 도감 링크 조건)
HERDS = [('한우', '비육우', '파쇄옥수수 · 옥수수후레이크 · DDGS', '?group=에너지원'),
         ('한우', '번식우', '비트펄프펠렛 · 소맥피 · 콘화이버펠렛', '?group=섬유원'),
         ('젖소', '착유우', '면실 · 대두박 · 중조', '?group=에너지원'),
         ('배합 공장', 'TMR · TMF 제조', '단백피 벌크 · DDGS 벌크 · 석회석', '?bulk=1')]
STATUS_CLS = {'원활': 'ok', '보통': 'mid', '빠듯': 'tight'}
BY_SLUG = {i['slug']: i for i in ITEMS}

def e(s):
    return html.escape(str(s or ''), quote=True)

def t(s):
    """본문 텍스트: 이스케이프 + [확인] 표시 강조"""
    out = e(s)
    return re.sub(r'\[(확인[^\]]*)\]', r'<span class="check">[\1]</span>', out)

BRAND_FULL = (S['brand'] + ' ' + S.get('brandEn', '')).strip()   # 링크 미리보기에 쓰는 이름
DOMAIN = S['domain'].rstrip('/')
TEL = S.get('phoneTel') or ''
TEL_HREF = 'tel:' + TEL if TEL else '#quote'

ICON_PHONE = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>'
ICON_CHECK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>'
ICON_ARROW = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
ICON_MENU ='<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg>'

def ph(pre, img, label, cls='', small=False):
    """사진 자리: assets/img/<img>.jpg 가 있으면 사진, 없으면 무늬 배경.
    assets/img/sm/ 에 줄인 사진이 있으면 화면 크기에 맞춰 골라 받게 한다 (tools/make_images.py)."""
    inner = ''
    if img:
        srcset = ''
        if os.path.exists(os.path.join(ROOT, 'assets', 'img', 'sm', img + '.jpg')):
            sizes = '(max-width: 520px) 120px, 320px' if small else '(max-width: 900px) 100vw, 600px'
            srcset = ' srcset="%sassets/img/sm/%s.jpg 640w, %sassets/img/%s.jpg 1264w" sizes="%s"' % (pre, e(img), pre, e(img), sizes)
        inner = '<img src="%sassets/img/%s.jpg"%s alt="%s" loading="lazy" decoding="async">' % (pre, e(img), srcset, e(label))
    return '<div class="ph %s"><span class="ph-label">%s</span>%s</div>' % (cls, e(label), inner)

def page(path, title, desc, body, current='', pre=''):
    tel_href = TEL_HREF if TEL else pre + 'index.html#quote'
    nav = [('catalog.html', '원료 도감', 'catalog'), ('index.html#supply', '수급 현황', 'supply'),
           ('news.html', '출고 소식', 'news'), ('index.html#how', '공급 안내', 'how')]
    nav_html = ''.join('<a href="%s%s"%s>%s</a>' % (pre, h, ' aria-current="page"' if k == current else '', n) for h, n, k in nav)
    canonical = DOMAIN + '/' + ('' if path == 'index.html' else path)
    doc = f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canonical)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:site_name" content="{e(BRAND_FULL)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:locale" content="ko_KR">
<meta property="og:image" content="{e(DOMAIN)}/assets/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(BRAND_FULL)} — {e(S['tagline'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#3B6B2F">
<meta name="apple-mobile-web-app-title" content="{e(S['brand'])}">
<link rel="icon" href="{pre}favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="192x192" href="{pre}assets/icon-192.png">
<link rel="apple-touch-icon" href="{pre}assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gothic+A1:wght@800&family=IBM+Plex+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}assets/style.css">
</head>
<body>
<a class="skip" href="#main">본문 바로가기</a>
<div class="utility"><div class="wrap">
<span>상담 {e(S['hours'])} · 샘플·시험성적서 먼저 보내드립니다</span>
<span><a href="{tel_href}">전화 {e(S['phone'])}</a> | <a href="mailto:{e(S['email'])}">{e(S['email'])}</a></span>
</div></div>
<header class="site-header">
<div class="wrap">
<a class="logo" href="{pre}index.html"><b>{e(S['brand'])}</b><span>{e(S['tagline'])}</span></a>
<nav class="nav" aria-label="주 메뉴">{nav_html}</nav>
<div class="header-actions">
<a class="call-link" href="{tel_href}">{ICON_PHONE}{e(S['phone'])}</a>
<a class="btn btn-primary btn-sm" href="{pre}index.html#quote">견적 요청</a>
</div>
<button class="menu-btn" type="button" aria-label="메뉴 열기" aria-expanded="false">{ICON_MENU}</button>
</div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
<div class="wrap">
<b>{e(S['brand'])}</b>
<span>전화 {e(S['phone'])} · 이메일 <a href="mailto:{e(S['email'])}">{e(S['email'])}</a> · 상담 {e(S['hours'])}</span>
<div class="links"><a href="{pre}privacy.html">개인정보처리방침</a><a href="{pre}catalog.html">원료 도감</a><a href="{pre}news.html">출고 소식</a></div>
<p class="biz">운영 {e(S['company'])} · 대표 {e(S['ceo'])} · 사업자등록번호 {e(S['bizNo'])}{(' · 사료 등록번호 ' + e(S['feedRegNo'])) if S.get('feedRegNo') else ''} · {e(S['address'])}{(' · 팩스 ' + e(S['fax'])) if S.get('fax') and not S['fax'].startswith('[') else ''}<br>© {date.today().year} {e(S['company'])}</p>
</div>
</footer>
<nav class="mobile-bar" aria-label="빠른 연락">
<a class="m1" href="{tel_href}">전화</a>
<a class="m3" href="{pre}index.html#quote">견적 요청</a>
</nav>
<script src="{pre}assets/site-config.js"></script>
<script src="{pre}assets/app.js"></script>
</body>
</html>
'''
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8', newline='\n').write(doc)
    return path

def card(it, pre=''):
    return f'''<a class="card" href="{pre}products/{it['slug']}.html" data-group="{e(it['group'])}" data-bulk="{'1' if it['bulk'] else '0'}">
{ph(pre, it['img'], it['name'], small=True)}
<div class="card-body">
<div class="card-title"><b>{e(it['name'])}</b><span class="tag tag-accent">{e(it['group'])}</span></div>
<p>{t(it['short'])}</p>
<div class="card-tags"><span class="tag tag-soft">{t(it['form'])}</span><span class="tag tag-soft">{t(it['pack'])}</span></div>
</div>
</a>'''

def quote_form(pre=''):
    opts = ''.join('<option value="%s">%s</option>' % (e(i['name']), e(i['name'])) for i in ITEMS)
    return f'''<form class="form" data-quote-form action="{pre}quote-done.html" novalidate>
<label class="field">필요한 원료
<select name="item">{opts}<option value="기타">기타 (상담 때 말씀해 주세요)</option></select>
</label>
<div class="field-row">
<label class="field">대략 수량
<input name="qty" type="text" placeholder="예: 포대 50개 / 벌크 10톤" autocomplete="off">
<span class="err">수량을 적어 주세요.</span>
</label>
<label class="field">농장 지역
<input name="region" type="text" placeholder="예: 경기 이천시" autocomplete="address-level2">
<span class="err">지역을 적어 주세요.</span>
</label>
</div>
<label class="field">연락처
<input name="phone" type="tel" placeholder="휴대폰 번호" autocomplete="tel" inputmode="tel">
<span class="err">휴대폰 번호를 확인해 주세요.</span>
</label>
<label class="field"><span>메모 <span class="opt">(선택)</span></span>
<textarea name="memo" rows="3" maxlength="1000" placeholder="예: 희망 납기, 하차 조건, 통화 가능한 시간 등"></textarea>
</label>
<label class="agree"><input type="checkbox" name="agree"><span>견적 상담을 위한 개인정보(연락처·지역) 수집·이용에 동의합니다. <a href="{pre}privacy.html">자세히</a></span></label>
<p class="form-msg" role="alert"></p>
<button class="btn btn-primary" type="submit">견적 요청 보내기</button>
</form>'''

NEWS = [
    dict(slug='2026-10-danbaekpi-bulk', tag='출고', photo='톤백 상차 중인 트럭', img='truck',
         title='[예시] 단백피 벌크 10톤, 경기 남부 한우농가로 출고',
         summary='이번 주 국산 단백피 입고분이 들어와 톤백으로 바로 출고했습니다. 함께 문의가 많았던 소맥피 수급 상황도 정리했습니다.'),
    dict(slug='', tag='수급', photo='소맥피 포대 적재', img='bag-stack', title='[예시] 이번 주 소맥피 수급 안내 — 대체 원료 함께 보세요'),
    dict(slug='', tag='원료 이야기', photo='두 펠렛 나란히', img='two-pellets', title='[예시] 비트펄프펠렛 vs 콘화이버펠렛, 어떻게 다를까'),
    dict(slug='', tag='출고', photo='포대 팔레트 상차', img='loading', title='[예시] 비트펄프펠렛 포대 출고 — 충남 젖소 목장'),
    dict(slug='', tag='원료 이야기', photo='DDGS 근접', img='ddgs', title='[예시] DDGS, 대두박 대신 얼마나 쓸 수 있을까'),
    dict(slug='', tag='수급', photo='창고 재고', img='bag-stack', title='[예시] 10월 원료 재고 현황'),
]
FEATURED = NEWS[0]
POST_URL = 'news/%s.html' % FEATURED['slug']

def news_card(n, pre=''):
    href = pre + (POST_URL if n['slug'] else POST_URL)
    return f'''<a class="news-card" href="{href}" data-tag="{e(n['tag'])}">
{ph(pre, n['img'], n['photo'])}
<div class="body"><span class="tag tag-soft pill" style="align-self:flex-start">{e(n['tag'])}</span><b>{e(n['title'])}</b><small>[날짜]</small></div>
</a>'''

# ---------- 홈 ----------
def supply_rows(pre=''):
    rows = ''
    for s in SUPPLY['items']:
        it = BY_SLUG.get(s['slug'])
        if not it:
            continue
        cls = STATUS_CLS.get(s['status'], 'mid')
        rows += ('<li><a href="%sproducts/%s.html"><span class="name"><b>%s</b><small>%s</small></span>'
                 '<span class="status %s"><i aria-hidden="true"></i>%s</span></a></li>') % (pre, it['slug'], e(it['name']), t(it['pack']), cls, e(s['status']))
    return rows

def build_home():
    feat = [i for i in ITEMS if i['slug'] in ('danbaekpi', 'soybean-meal', 'wheat-bran', 'ddgs', 'beet-pulp-pellet', 'corn-fiber-pellet', 'sesame-meal', 'whole-cottonseed')]
    herds = ''.join(f'''<a class="herd-tile" href="catalog.html{q}"><small>{e(k)}</small><b>{e(ti)}</b><span>{e(ing)}</span><em>추천 원료 보기 {ICON_ARROW}</em></a>''' for k, ti, ing, q in HERDS)
    chips = '<a class="chip" aria-pressed="true" href="catalog.html">전체 %d</a>' % len(ITEMS)
    chips += ''.join('<a class="chip" href="catalog.html?group=%s">%s %d</a>' % (g, g, sum(1 for i in ITEMS if i['group'] == g)) for g in GROUPS)
    steps = [('전화·이메일 상담', '키우는 소와 지금 쓰는 배합을 알려주세요.'), ('샘플·성적서 확인', '필요하면 샘플과 시험성적서를 먼저 보내드립니다.'),
             ('견적 확정', '시세와 운임을 반영해 수량별 견적을 드립니다.'), ('농장 출고', '포대 또는 벌크로 농장까지 실어 드립니다.')]
    steps_html = ''.join('<div class="step%s"><div class="step-top"><span class="step-num">%d</span><small>STEP %d</small></div><b>%s</b><span>%s</span></div>' % (' last' if n == 3 else '', n + 1, n + 1, a, b) for n, (a, b) in enumerate(steps))
    trust = ''.join('<li>%s%s</li>' % (ICON_CHECK, x) for x in ['샘플 먼저 발송', '로트별 시험성적서', '포대 20kg ~ 벌크 톤 단위'])
    body = f'''
<section class="hero">
<div class="wrap">
<div class="hero-text">
<span class="eyebrow">한우 · 젖소 · TMR · 자가배합 농가 전용</span>
<h1>배합비는 농장이 정하고,<br><span>원료는 저희가 실어 갑니다</span></h1>
<p class="lead">단백피·대두박·소맥피·DDGS부터 비트펄프·면실까지. 자가배합에 쓰는 단미사료 {len(ITEMS)}종을 포대와 벌크로 농장까지 공급합니다.</p>
<div class="actions"><a class="btn btn-primary" href="{TEL_HREF if TEL else '#quote'}">전화로 바로 상담</a><a class="btn btn-ghost" href="#quote">견적 요청하기</a></div>
<ul class="trust">{trust}</ul>
</div>
<div class="hero-side">
{ph('', 'truck', '톤백 싣고 출고하는 트럭', 'hero-photo')}
<div class="supply-board" id="supply">
<div class="sb-head"><b>이번 주 수급 현황</b><small>{e(SUPPLY['updated'])}</small></div>
<ul>{supply_rows()}</ul>
<a class="sb-more" href="catalog.html">전체 {len(ITEMS)}종 수급·출고 일정 보기 {ICON_ARROW}</a>
</div>
</div>
</div>
</section>

<section class="herd-section">
<div class="wrap">
<div class="section-head"><div><h2 class="ink">어떤 소를 키우세요?</h2><p>축종을 고르시면 그 농가에서 많이 쓰는 원료부터 보여드립니다.</p></div></div>
<div class="herd-grid">{herds}</div>
</div>
</section>

<section class="section wrap" id="catalog">
<div class="section-head"><div><h2>원료 도감</h2><p>무엇을 대신할 수 있는지, 어떤 소에게 맞는지까지 원료마다 한 장에 정리했습니다.</p></div><a class="more" href="catalog.html">전체 원료 {len(ITEMS)}종 보기 {ICON_ARROW}</a></div>
<div class="filter-row home-filters">{chips}</div>
<div class="grid-cards">{''.join(card(i) for i in feat)}</div>
<p class="fine">첨가제(비타민·아미노산·구연산류)는 별도 문의로 안내합니다.</p>
</section>

<section class="band">
<div class="wrap">
<div><span class="num">01</span><h3>샘플부터 보내드립니다</h3><p>처음 쓰는 원료는 소가 잘 먹는지 먼저 확인하세요. 샘플을 보내드립니다.</p></div>
<div><span class="num">02</span><h3>시험성적서를 같이 드립니다</h3><p>배합비를 짤 때 필요한 성분값을 로트별 공인 성적서로 확인하실 수 있습니다.</p></div>
<div><span class="num">03</span><h3>포대도, 벌크도 됩니다</h3><p>20~25kg 포대부터 톤 단위 벌크까지, 농장 설비와 사용량에 맞춰 드립니다.</p></div>
</div>
</section>

<section class="section wrap" id="how">
<div class="section-head"><div><h2>주문은 이렇게 진행됩니다</h2><p>상담부터 농장 도착까지 네 단계면 끝납니다.</p></div></div>
<div class="steps">{steps_html}</div>
</section>

<section class="news-bg" id="news">
<div class="wrap section">
<div class="section-head"><div><h2>출고 소식</h2><p>오늘 어떤 원료가 어디로 나갔는지, 수급 상황과 함께 올립니다.</p></div><a class="more" href="news.html">소식 전체 보기 {ICON_ARROW}</a></div>
<div class="news-grid">{''.join(news_card(n) for n in NEWS[:3])}</div>
</div>
</section>

<section class="section quote" id="quote">
<div class="wrap">
<div>
<h2>간편 견적 요청</h2>
<p class="quote-lead">네 칸만 적어주시면 담당자가 시세와 운임을 확인해 연락드립니다. 원료 가격은 시세에 따라 바뀌어 상담 후 안내합니다.</p>
<dl class="contact-lines">
<dt>전화</dt><dd><a class="big" href="{TEL_HREF if TEL else '#quote'}">{e(S['phone'])}</a></dd>
<dt>이메일</dt><dd><a href="mailto:{e(S['email'])}">{e(S['email'])}</a></dd>
</dl>
<p class="fine">상담 시간 {e(S['hours'])}</p>
</div>
{quote_form()}
</div>
</section>'''
    return page('index.html', '%s | 자가배합 단미사료 공급 — 단백피·대두박·DDGS·비트펄프' % BRAND_FULL,
                '한우·젖소 자가배합 농가를 위한 단미사료 공급. 단백피, 대두박, 소맥피, DDGS, 비트펄프펠렛 등 20종을 포대와 벌크로 농장까지 공급합니다.', body)

# ---------- 도감 목록 ----------
def build_catalog():
    chips = '<button class="chip" type="button" data-group="전체" aria-pressed="true">전체 %d</button>' % len(ITEMS)
    for g in GROUPS:
        chips += '<button class="chip" type="button" data-group="%s" aria-pressed="false">%s %d</button>' % (g, g, sum(1 for i in ITEMS if i['group'] == g))
    body = f'''
<section class="page-top"><div class="wrap">
<div class="crumb"><a href="index.html">홈</a> › 원료 도감</div>
<h1>원료 도감</h1>
<p>자가배합에 쓰는 단미사료 {len(ITEMS)}종입니다. 무엇을 대신할 수 있는지, 어떤 소에게 맞는지까지 원료마다 정리했습니다.</p>
</div></section>
<section class="wrap filters">
<div class="filter-row"><strong>분류</strong>{chips}</div>
<div class="filter-foot">
<label class="toggle"><input type="checkbox" data-bulk>벌크(톤 단위) 공급 가능한 원료만</label>
<span style="color:var(--muted)"><b style="color:var(--text)" data-count>{len(ITEMS)}</b>종</span>
</div>
</section>
<section class="wrap" style="padding-top:28px;padding-bottom:72px">
<div class="grid-cards" data-catalog>{''.join(card(i) for i in ITEMS)}</div>
<p class="empty">조건에 맞는 원료가 없습니다. 필터를 바꿔 보세요.</p>
</section>
<section class="wrap" style="padding-bottom:80px">
<div class="cta-box"><div><b>찾는 원료가 없나요?</b><span>목록에 없는 원료나 첨가제(비타민·아미노산·구연산류)도 문의하시면 수급 가능 여부를 알려드립니다.</span></div><a class="btn btn-accent" href="index.html#quote">원료 문의하기</a></div>
</section>'''
    return page('catalog.html', '원료 도감 — 자가배합 단미사료 %d종 | %s' % (len(ITEMS), S['brand']),
                '단백질원·에너지원·섬유원·광물질 단미사료 %d종의 용도, 대체 원료, 포장 정보를 정리했습니다.' % len(ITEMS), body, 'catalog')

# ---------- 상세 ----------
def supply_badge(it):
    s = next((x for x in SUPPLY['items'] if x['slug'] == it['slug']), None)
    if not s:
        return '<div class="supply-badge none"><i aria-hidden="true"></i><b>수급 상황</b><span>재고와 출고 일정은 상담 때 바로 확인해 드립니다.</span></div>'
    cls = STATUS_CLS.get(s['status'], 'mid')
    note = ('<span>%s</span>' % t(s['note'])) if s.get('note') else ''
    return '<div class="supply-badge %s"><i aria-hidden="true"></i><b>이번 주 수급 %s</b>%s</div>' % (cls, e(s['status']), note)

def build_product(it):
    pre = '../'
    same = [i for i in ITEMS if i['group'] == it['group'] and i['slug'] != it['slug']][:4]
    if len(same) < 4:
        same += [i for i in ITEMS if i not in same and i['slug'] != it['slug']][:4 - len(same)]
    herd_tags = ''.join('<span class="tag tag-soft">%s</span>' % e(h.strip()) for h in re.split(r'[,，]', it['herds']) if h.strip())
    note = ('<dt>구성</dt><dd>%s</dd>' % t(it['supplierNote'])) if it['supplierNote'] and '%' in it['supplierNote'] else ''
    sample = '' if it['group'] == '광물질·완충' else '<a class="btn btn-ghost btn-sm" href="%sindex.html?item=%s#quote">샘플 요청</a>' % (pre, e(it['name']))
    body = f'''
<div class="wrap" style="padding-top:20px"><div class="crumb"><a href="{pre}index.html">홈</a> › <a href="{pre}catalog.html">원료 도감</a> › {e(it['name'])}</div></div>
<section class="detail"><div class="wrap">
<div class="gallery">
{ph(pre, it['img'], it['name'] + ' 대표 사진', 'main')}
<div class="thumbs">{ph(pre, 'hand' if it['slug'] == 'danbaekpi' else it['img'], '손에 쥔 근접')}{ph(pre, 'bag', '포대 외관')}{ph(pre, 'loading', '상차 모습')}</div>
</div>
<div class="detail-info">
<div style="display:flex;gap:8px;flex-wrap:wrap"><span class="tag tag-accent">{e(it['group'])}</span>{herd_tags}</div>
<h1>{e(it['name'])}</h1>
<p class="desc">{t(it['what'])}</p>
{supply_badge(it)}
<dl class="spec">
<dt>형태</dt><dd>{t(it['formFull'])}</dd>
<dt>포장</dt><dd>{t(it['packFull'])} · 포대 중량 <span class="check">[확인]</span></dd>
{note}
<dt>원산지</dt><dd>[원산지 · 제조처 확인 후 기재]</dd>
<dt>최소 주문</dt><dd>[최소 주문량]</dd>
<dt>가격</dt><dd>시세 연동 — 상담 후 견적</dd>
</dl>
<div class="btn-row">
<a class="btn btn-primary" href="{TEL_HREF if TEL else pre + 'index.html#quote'}">전화로 견적 받기</a>
<a class="btn btn-accent" href="{pre}index.html?item={e(it['name'])}#quote">견적 요청서 쓰기</a>
</div>
<div class="btn-row">{sample}<a class="btn btn-ghost btn-sm" href="#coa">시험성적서 요청</a></div>
</div>
</div></section>

<section class="usage"><div class="wrap">
<div>
<h2>성분 (일반값)</h2>
<p class="small">입고 로트마다 달라질 수 있습니다. 정확한 값은 해당 로트 시험성적서로 확인하세요.</p>
<table class="table"><tbody>
<tr><th scope="row">수분</th><td>[ %]</td></tr>
<tr><th scope="row">조단백</th><td>[ %]</td></tr>
<tr><th scope="row">조지방</th><td>[ %]</td></tr>
<tr><th scope="row">조섬유</th><td>[ %]</td></tr>
<tr><th scope="row">조회분</th><td>[ %]</td></tr>
</tbody></table>
</div>
<div>
<h2>이렇게 씁니다</h2>
<div class="use-list">
<div><b>자가배합 용도</b><p>{t(it['use'])}</p></div>
<div><b>대신할 수 있는 원료</b><p>{t(it['subs'])}</p></div>
<div><b>잘 맞는 소</b><p>{t(it['herds'])}</p></div>
<div class="caution"><b>주의할 점</b>{t(it['caution'])}</div>
</div>
</div>
</div></section>

<section class="coa" id="coa"><div class="wrap">
<div>
<h2>시험성적서</h2>
<p style="color:var(--text-2)">입고 로트마다 공인 시험기관의 성적서를 받아 둡니다. 거래 전에 해당 로트의 성적서를 PDF로 보내드립니다.</p>
<div class="pills"><span class="tag tag-accent pill">로트별 발행</span><span class="tag tag-accent pill">PDF 즉시 발송</span><span class="tag tag-accent pill">성분 일반값 공개</span></div>
<a class="btn btn-primary" href="{pre}index.html?item={e(it['name'])}#quote">최신 로트 성적서 받기</a>
</div>
<div class="coa-stage"><div class="coa-doc" aria-label="시험성적서 견본 이미지">
<div class="wm" aria-hidden="true">SAMPLE</div>
<div class="top"><b>시 험 성 적 서</b><span style="color:var(--muted);font-size:11px">견본 · 예시용</span></div>
<div class="meta"><span>접수번호</span><span>[0000-00000]</span><span>의뢰인</span><span>{e(S['brand'])}</span><span>시료명</span><span style="font-weight:700">{e(it['name'])}</span><span>로트번호</span><span>[LOT-0000]</span><span>시험기관</span><span>[공인 시험기관명]</span></div>
<table><thead><tr><th>시험항목</th><th>결과</th><th>시험방법</th></tr></thead><tbody>
<tr><td>수분</td><td>[ ] %</td><td>[사료공정서]</td></tr>
<tr><td>조단백질</td><td>[ ] %</td><td>[사료공정서]</td></tr>
<tr><td>조지방</td><td>[ ] %</td><td>[사료공정서]</td></tr>
<tr><td>조섬유</td><td>[ ] %</td><td>[사료공정서]</td></tr>
<tr><td>조회분</td><td>[ ] %</td><td>[사료공정서]</td></tr>
</tbody></table>
<div class="foot"><span style="color:var(--muted)">발행일 [0000. 00. 00.]</span><span class="seal">기관 직인</span></div>
</div></div>
</div></section>

<section class="section wrap">
<div class="section-head"><div><h2 style="font-size:30px">함께 많이 찾는 원료</h2></div><a class="more" href="{pre}catalog.html">원료 도감 전체 →</a></div>
<div class="grid-cards">{''.join(card(i, pre) for i in same)}</div>
</section>'''
    return page('products/%s.html' % it['slug'], '%s — %s | %s 원료 도감' % (it['name'], it['short'], S['brand']),
                '%s: %s 대체 원료 %s. 포대·벌크 공급, 시험성적서 제공.' % (it['name'], it['use'], it['subs']), body, 'catalog', pre)

# ---------- 소식 ----------
def build_news():
    tabs = ''.join('<button class="chip" type="button" data-tag-filter="%s" aria-pressed="%s">%s</button>' % (x, 'true' if x == '전체' else 'false', x) for x in ['전체', '출고', '수급', '원료 이야기'])
    blog = S.get('naverBlog')
    body = f'''
<section class="page-top"><div class="wrap">
<div class="crumb"><a href="index.html">홈</a> › 출고 소식</div>
<h1>출고 소식</h1>
<p>어떤 원료가 어디로 나갔는지, 이번 주 수급은 어떤지 현장 사진과 함께 올립니다.</p>
{'<a class="more" href="%s">네이버 블로그에서도 보기 →</a>' % e(blog) if blog else ''}
</div></section>
<section class="wrap" style="padding-top:28px"><div class="filter-row" style="border-bottom:1px solid var(--line);padding-bottom:16px">{tabs}</div></section>
<section class="wrap" style="padding-top:28px">
<a class="featured" href="{POST_URL}">
{ph('', FEATURED['img'], FEATURED['photo'])}
<div class="body"><span class="tag tag-accent pill" style="align-self:flex-start">{e(FEATURED['tag'])}</span><b>{e(FEATURED['title'])}</b><p>{e(FEATURED['summary'])}</p><small style="color:var(--muted)">[날짜]</small></div>
</a>
</section>
<section class="wrap" style="padding-top:24px;padding-bottom:80px">
<div class="news-grid" data-news>{''.join(news_card(n) for n in NEWS[1:])}</div>
</section>
<script>
document.querySelectorAll('[data-tag-filter]').forEach(function(b){{b.addEventListener('click',function(){{
var v=b.dataset.tagFilter;document.querySelectorAll('[data-tag-filter]').forEach(function(x){{x.setAttribute('aria-pressed',x===b?'true':'false')}});
document.querySelectorAll('[data-news] .news-card').forEach(function(c){{c.hidden=!(v==='전체'||c.dataset.tag===v)}});}})}});
</script>'''
    return page('news.html', '출고 소식 | %s' % S['brand'], '단미사료 출고 현장과 이번 주 원료 수급 상황을 전합니다.', body, 'news')

def build_post():
    pre = '../'
    n = FEATURED
    body = f'''
<article class="post">
<div class="crumb"><a href="{pre}index.html">홈</a> › <a href="{pre}news.html">출고 소식</a></div>
<span class="tag tag-accent pill" style="align-self:flex-start">{e(n['tag'])}</span>
<h1>{e(n['title'])}</h1>
<div class="byline"><span>[날짜]</span><span>{e(S['brand'])} [담당자명]</span></div>
{ph(pre, n['img'], '톤백 상차 중인 트럭 — 대표 사진', 'hero-img')}
<p>[본문 예시] 이번 주 국산 단백피 입고분이 들어와 경기 남부 한우농가에 톤백으로 출고했습니다. 비육 후기 배합에서 소맥피 일부를 단백피로 바꿔 쓰시는 농가입니다.</p>
<div class="two">{ph(pre, 'danbaekpi', '단백피 근접')}{ph(pre, '', '톤백 포장 상태')}</div>
<h2>이번 주 수급 한 줄 요약</h2>
<table class="supply"><thead><tr><th>원료</th><th>상황</th><th>메모</th></tr></thead><tbody>
<tr><td><b>단백피</b></td><td><span class="ok">원활</span></td><td>[메모]</td></tr>
<tr><td><b>소맥피</b></td><td><span class="tight">빠듯</span></td><td>[대체 원료 안내]</td></tr>
<tr><td><b>DDGS</b></td><td><span class="ok">원활</span></td><td>[메모]</td></tr>
</tbody></table>
<p style="font-size:14px;color:var(--muted)">수급 상황은 글 작성일 기준이며, 정확한 재고와 가격은 상담 때 다시 확인해 드립니다.</p>
<h2>이 글에 나온 원료</h2>
<div class="mini-links">
<a class="mini" href="{pre}products/danbaekpi.html">{ph(pre, 'danbaekpi', '')}<span><b>단백피</b><small>원료 도감에서 보기 →</small></span></a>
<a class="mini" href="{pre}products/wheat-bran.html">{ph(pre, 'sobaekpi', '')}<span><b>소맥피</b><small>원료 도감에서 보기 →</small></span></a>
</div>
<div class="cta-box" style="margin-top:12px"><div><b style="font-size:20px">우리 농장에도 받아볼까요?</b><span>지역과 수량만 알려주시면 운임까지 계산해 드립니다.</span></div><a class="btn btn-accent" href="{pre}index.html?item=단백피#quote">견적 요청하기</a></div>
<nav class="prevnext" aria-label="이전·다음 글"><a href="{pre}news.html"><small>이전 글</small><b>[예시] 10월 원료 재고 현황</b></a><a href="{pre}news.html"><small>다음 글</small><b>[예시] 이번 주 소맥피 수급 안내</b></a></nav>
</article>'''
    return page(POST_URL, '%s | %s 출고 소식' % (n['title'], S['brand']), n['summary'], body, 'news', pre)

# ---------- 견적 완료 ----------
def build_done():
    body = f'''
<section class="done" data-done><div class="wrap">
<div class="panel center">
<div class="okmark"><svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></div>
<h1>견적 요청이 접수됐습니다</h1>
<p style="color:var(--text-2)">담당자가 시세와 운임을 확인해 남겨주신 번호로 연락드립니다. 상담 시간은 {e(S['hours'])}입니다.</p>
</div>
<div class="panel"><b style="font-size:17px">접수 내용</b>
<dl><dt>접수번호</dt><dd data-f="id" style="font-weight:700">-</dd><dt>원료</dt><dd data-f="item">-</dd><dt>수량</dt><dd data-f="qty">-</dd><dt>농장 지역</dt><dd data-f="region">-</dd><dt>연락처</dt><dd data-f="phone">-</dd><dt data-memo-row hidden>메모</dt><dd data-f="memo" data-memo-row hidden style="white-space:pre-wrap"></dd></dl>
</div>
<div class="panel"><b style="font-size:17px">이후 진행</b>
<div class="track"><div class="now"><small>지금</small><b>접수 완료</b></div><div><small>다음</small><b>담당자 전화</b></div><div><small>그다음</small><b>견적서 발송</b></div></div>
</div>
<div class="btn-row"><a class="btn btn-primary" href="{TEL_HREF if TEL else 'index.html#quote'}">급하시면 바로 전화</a><a class="btn btn-ghost" href="catalog.html">다른 원료 보기</a></div>
</div></section>'''
    return page('quote-done.html', '견적 요청 완료 | %s' % S['brand'], '견적 요청이 접수되었습니다.', body)

def build_privacy():
    body = f'''
<article class="doc">
<h1>개인정보처리방침</h1>
<p style="color:var(--muted)">아래는 초안입니다. 게시 전 실제 운영 방식에 맞게 검토해 주세요.</p>
<h2>1. 수집 항목과 목적</h2><p>{e(S['company'])}(이하 '회사')는 {e(S['brand'])} 사이트에서 견적 상담을 위해 연락처(휴대폰 번호)와 농장 지역, 문의 원료·수량, 메모에 적어 주신 내용을 수집합니다.</p>
<h2>2. 보유 기간</h2><p>상담 완료 후 [보유 기간] 동안 보관하고 지체 없이 파기합니다. 거래가 성립한 경우 관련 법령에서 정한 기간 동안 보관합니다.</p>
<h2>3. 제3자 제공</h2><p>수집한 정보는 운송 등 거래 이행에 필요한 경우를 제외하고 제3자에게 제공하지 않습니다. 다만 온라인 견적 요청 내용은 이메일 전달 서비스(FormSubmit)를 거쳐 회사 이메일로 전달됩니다.</p>
<h2>4. 동의를 거부할 권리</h2><p>동의를 거부할 수 있으며, 이 경우 온라인 견적 접수가 어려우니 전화로 문의해 주세요.</p>
<h2>5. 개인정보 보호책임자</h2><p>{e(S['privacyOfficer'])} · 이메일 {e(S['email'])} · 전화 {e(S['phone'])}</p>
<p style="color:var(--muted)">시행일 [0000. 00. 00.]</p>
</article>'''
    return page('privacy.html', '개인정보처리방침 | %s' % S['brand'], '개인정보처리방침', body)

def build_meta(paths):
    d = S['domain'].rstrip('/')
    urls = ''.join('<url><loc>%s/%s</loc></url>\n' % (e(d), '' if p == 'index.html' else p) for p in paths if p not in ('quote-done.html',))
    open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % urls)
    open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8', newline='\n').write('User-agent: *\nAllow: /\nDisallow: /quote-done.html\nSitemap: %s/sitemap.xml\n' % d)
    cfg = {k: S.get(k, '') for k in ('quoteEndpoint', 'phone', 'email')}
    open(os.path.join(ROOT, 'assets', 'site-config.js'), 'w', encoding='utf-8', newline='\n').write('window.SITE = %s;\n' % json.dumps(cfg, ensure_ascii=False))

if __name__ == '__main__':
    paths = [build_home(), build_catalog()] + [build_product(i) for i in ITEMS] + [build_news(), build_post(), build_done(), build_privacy()]
    build_meta(paths)
    print('생성 완료: %d개 페이지' % len(paths))
