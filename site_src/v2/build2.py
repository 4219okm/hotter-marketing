#!/usr/bin/env python3
"""핫터 홈페이지 v2 (치즈 풀 디자인) 빌드.

사용법:  OUT=../../_site SITE_URL=https://www.hotter.kr python3 build2.py
데이터:  ../data.json (메뉴, 영업시간, 링크)
"""
import html, json, os, pathlib, shutil, datetime

HERE = pathlib.Path(__file__).resolve().parent
D = json.loads((HERE.parent / "data.json").read_text(encoding="utf-8"))
OUT = pathlib.Path(os.environ.get("OUT", HERE.parent.parent / "_site")).resolve()
URL = os.environ.get("SITE_URL", D["site_url"]).rstrip("/")
L = D["links"]
e = lambda s: html.escape(str(s), quote=True)
EXT = 'target="_blank" rel="noopener"'
TODAY = datetime.date.today().isoformat()

# 메뉴 설명 중 풀드포크 이야기는 빼고 이름과 가격만
def menu_html():
    out = []
    for sec in D["menu"]:
        rows = "".join(
            f'<li><span class="n">{e(n)}</span><i></i><span class="pr">{p:,}</span></li>'
            for n, p, _desc in sec["items"])
        out.append(f'<div class="mcol"><h3><span>{e(sec["section_en"])}</span>{e(sec["section"])}</h3><ul>{rows}</ul></div>')
    return "".join(out)

GALLERY = [
    ("PIZZA", [("g_margherita", "마르게리타", "tall"), ("g_pumpkin", "치즈 가득 한 판", "tall"),
               ("g_halfpep", "하프앤하프", "wide"), ("g_meat", "토핑 가득 한 판", "wide")]),
    ("PASTA · PLATES", [("g_creampasta", "크림 파스타", "wide"), ("g_funghipasta", "버섯 크림 파스타", "wide"),
                        ("g_roastpumpkin", "플레이트", "wide"), ("g_salad", "샐러드", "wide")]),
    ("BEER · WINE · DRINKS", [("g_peach", "한 잔", "tall"), ("g_wine", "내추럴 와인", "tall"), ("g_beers", "수제맥주", ""),
                              ("g_bottles", "보틀", ""), ("g_cans", "캔 맥주 라인업", "wide")]),
]

def gallery_html():
    out = []
    for title, items in GALLERY:
        figs = "".join(
            f'<figure class="{cls}"><img src="img/{k}.webp" alt="핫터 {e(cap)}" loading="lazy" decoding="async"><figcaption>{e(cap)}</figcaption></figure>'
            for k, cap, cls in items)
        out.append(f'<div class="gset"><h3>{e(title)}</h3><div class="grid">{figs}</div></div>')
    return "".join(out)

def hours_html():
    rows = "".join(f'<li><span>{e(h["label"])}</span><b class="num">{h["open"]}–{h["close"]}</b><small>라스트오더 {h["last_order"]}</small></li>' for h in D["hours"])
    b = D["break"]
    rows += f'<li><span>브레이크</span><b class="num">{b["start"]}–{b["end"]}</b><small>점심 라스트오더 {b["lunch_last_order"]}</small></li>'
    return rows

DAYMAP = {"Mo": "Monday", "Tu": "Tuesday", "We": "Wednesday", "Th": "Thursday", "Fr": "Friday", "Sa": "Saturday", "Su": "Sunday"}
ld = {
    "@context": "https://schema.org", "@type": "Restaurant", "@id": URL + "/#restaurant",
    "name": "핫터 Pizzeria Hotter", "alternateName": ["핫터", "Pizzeria Hotter", "HOTTER"],
    "url": URL + "/", "telephone": D["phone"], "image": [URL + "/img/og.jpg"], "logo": URL + "/img/logo.webp",
    "description": "의정부역 6번 출구 도보 5분, 피자와 파스타, 수제맥주와 내추럴 와인을 즐기는 의정부 피제리아.",
    "servesCuisine": ["피자", "파스타", "이탈리안", "수제맥주", "내추럴 와인"], "priceRange": "₩₩",
    "address": {"@type": "PostalAddress", "streetAddress": "시민로122번길 26 1층, 2층", "addressLocality": "의정부시",
                "addressRegion": "경기도", "addressCountry": "KR"},
    "geo": {"@type": "GeoCoordinates", "latitude": D["geo"]["lat"], "longitude": D["geo"]["lng"]},
    "hasMap": L["naver_map"], "acceptsReservations": True,
    "sameAs": [L["instagram"], L["threads"], L["naver_map"]],
    "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": [DAYMAP[x] for x in h["days"]],
                                   "opens": h["open"], "closes": "23:59" if h["close"] == "24:00" else h["close"]} for h in D["hours"]],
    "hasMenu": {"@type": "Menu", "hasMenuSection": [{"@type": "MenuSection", "name": s["section"], "hasMenuItem": [
        {"@type": "MenuItem", "name": n, "offers": {"@type": "Offer", "price": p, "priceCurrency": "KRW"}} for n, p, _ in s["items"]]}
        for s in D["menu"]]},
}

TITLE = "핫터 Pizzeria Hotter | 의정부역 피자·파스타, 수제맥주·내추럴 와인"
DESC = "의정부역 6번 출구 도보 5분 피제리아 핫터. 피자, 파스타, 수제맥주와 내추럴 와인. 네이버 예약, 쿠팡이츠 주문, 메뉴와 오시는 길."
ORDER = e(L["coupang_eats"])
VERIFY = "".join(f'<meta name="{n}" content="{e(v)}">\n' for n, v in (
    ("naver-site-verification", os.environ.get("NAVER_SITE_VERIFICATION", "")),
    ("google-site-verification", os.environ.get("GOOGLE_SITE_VERIFICATION", ""))) if v)

page = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(TITLE)}</title>
<meta name="description" content="{e(DESC)}">
{VERIFY}<meta name="robots" content="{"noindex, nofollow" if os.environ.get("NOINDEX") else "index, follow, max-image-preview:large"}">
<link rel="canonical" href="{URL}/">
<meta name="theme-color" content="#140f0b">
<meta property="og:type" content="restaurant"><meta property="og:site_name" content="핫터 Pizzeria Hotter">
<meta property="og:title" content="{e(TITLE)}"><meta property="og:description" content="{e(DESC)}">
<meta property="og:url" content="{URL}/"><meta property="og:image" content="{URL}/img/og.jpg"><meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.png"><link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="핫터 소식" href="{URL}/rss.xml">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="top">
  <a class="brand" href="#top"><img src="img/logo.webp" alt="핫터 로고" width="36" height="36"><span>PIZZERIA HOTTER</span></a>
  <nav><a href="#menu">메뉴</a><a href="#photos">사진</a><a href="#visit">오시는 길</a></nav>
</header>

<main id="top">
<section class="hero" aria-label="핫터">
  <img class="hv" src="img/hero.webp" alt="" fetchpriority="high" aria-hidden="true">
  <div class="shade"></div>
  <div class="hero-copy">
    <p class="kicker">의정부역 6번 출구 · 도보 5분</p>
    <h1><span class="en">PIZZERIA<br>HOTTER</span><span class="ko">의정부 피자 · 파스타 · 수제맥주 · 내추럴 와인</span></h1>
  </div>
  <a class="scroll-hint" href="#links" aria-label="아래로">SCROLL</a>
</section>

<section id="links" class="links" aria-label="바로가기">
  <a class="lk main" href="{e(L['naver_booking'])}" {EXT}><b>네이버 예약</b><small>Reservation</small></a>
  <a class="lk main" href="{ORDER}" {EXT}><b>Online Order</b><small>쿠팡이츠 주문</small></a>
  <a class="lk" href="tel:{D['phone']}"><b>전화</b><small class="num">{D['phone']}</small></a>
  <a class="lk" href="{e(L['naver_map'])}" {EXT}><b>길찾기</b><small>Naver Map</small></a>
  <a class="lk" href="{e(L['instagram'])}" {EXT}><b>Instagram</b><small>@hotter_kr</small></a>
</section>

<section id="menu" class="menu">
  <h2><span>MENU</span>메뉴</h2>
  <div class="mgrid">{menu_html()}</div>
  <p class="note">가격 단위 원. 메뉴와 가격은 매장 사정에 따라 바뀔 수 있어요.</p>
</section>

<section id="photos" class="photos">
  <h2><span>TABLE</span>오늘의 테이블</h2>
  {gallery_html()}
</section>

<section id="visit" class="visit">
  <h2><span>SIGNAL</span>오시는 길</h2>
  <div class="vwrap">
    <figure class="signal" aria-label="의정부역 6번 출구에서 핫터까지 도보 5분">
      <svg viewBox="0 0 800 520" role="img" aria-labelledby="sigt">
        <title id="sigt">의정부역 6번 출구에서 핫터까지 신호가 이어지는 그림</title>
        <defs>
          <radialGradient id="glow"><stop offset="0" stop-color="#ff5a36" stop-opacity=".55"/><stop offset="1" stop-color="#ff5a36" stop-opacity="0"/></radialGradient>
          <linearGradient id="trail" x1="0" x2="1"><stop offset="0" stop-color="#f4c64e" stop-opacity="0"/><stop offset=".7" stop-color="#f4c64e"/><stop offset="1" stop-color="#fff3c4"/></linearGradient>
        </defs>
        <g class="grid">{''.join(f'<line x1="0" y1="{y}" x2="800" y2="{y}"/>' for y in range(40, 520, 40))}{''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="520"/>' for x in range(40, 800, 40))}</g>
        <path class="street" d="M40 380 L250 380 L250 210 L620 210"/>
        <path class="rail" d="M40 450 L760 450"/><text class="lbl s" x="44" y="476">1호선 · 의정부역</text>
        <path id="ecg" class="ecg" d="M110 380 H170 l10 -26 l12 56 l14 -88 l12 58 h18 L250 380 V300 l-18 -8 l36 -26 l-36 -18 l18 -8 V210 H330 l10 -26 l12 56 l14 -88 l12 58 h20 H440 l10 -26 l12 56 l14 -88 l12 58 h20 H620"/>
        <path class="ecg-live" d="M110 380 H170 l10 -26 l12 56 l14 -88 l12 58 h18 L250 380 V300 l-18 -8 l36 -26 l-36 -18 l18 -8 V210 H330 l10 -26 l12 56 l14 -88 l12 58 h20 H440 l10 -26 l12 56 l14 -88 l12 58 h20 H620" pathLength="1000"/>
        <g class="from"><circle cx="110" cy="380" r="7"/><text class="lbl" x="92" y="414">6번 출구</text></g>
        <g class="to">
          <circle class="pulse p1" cx="620" cy="210" r="18"/><circle class="pulse p2" cx="620" cy="210" r="18"/><circle class="pulse p3" cx="620" cy="210" r="18"/>
          <circle cx="620" cy="210" r="60" fill="url(#glow)"/><circle class="dot" cx="620" cy="210" r="11"/>
          <text class="lbl big" x="648" y="196">HOTTER</text><text class="lbl s" x="648" y="222">시민로122번길 26</text>
        </g>
        <text class="bpm num" x="560" y="490">약 309m · 도보 5분</text>
      </svg>
    </figure>
    <div class="vinfo">
      <p class="addr">{e(D['address']['road'])}</p>
      <ul class="hours">{hours_html()}</ul>
      <ul class="facts">
        <li><span>주차</span>18시 이후 맞은편 공업사에 무료 주차</li>
        <li><span>지하철</span>의정부역 6번 출구에서 도보 약 5분</li>
        <li><span>버스</span>한화생명입구 하차</li>
        <li><span>전화</span><a class="num" href="tel:{D['phone']}">{D['phone']}</a></li>
      </ul>
      <div class="vbtn"><a class="lk main" href="{e(L['naver_map'])}" {EXT}><b>네이버 지도 열기</b><small>Directions</small></a></div>
    </div>
  </div>
</section>
</main>

<footer class="foot">
  <img src="img/logo.webp" alt="" width="56" height="56">
  <p>핫터 Pizzeria Hotter · {e(D['address']['road'])} · <a href="tel:{D['phone']}">{D['phone']}</a></p>
  <p class="sns"><a href="{e(L['instagram'])}" {EXT}>Instagram</a><a href="{e(L['threads'])}" {EXT}>Threads</a><a href="{e(L['naver_map'])}" {EXT}>Naver Place</a><a href="{ORDER}" {EXT}>Online Order</a></p>
</footer>
</body>
</html>
"""

OUT.mkdir(parents=True, exist_ok=True)
for sub in ("img", "fonts"):
    shutil.copytree(HERE / sub, OUT / sub, dirs_exist_ok=True)
# 공용 파일 (파비콘, OG 이미지)
st = HERE.parent / "static"
shutil.copy(st / "favicon.png", OUT / "favicon.png")
for f in ("og.jpg", "apple-touch-icon.png"):
    shutil.copy(st / "img" / f, OUT / "img" / f)
shutil.copy(HERE / "style.css", OUT / "style.css")
(OUT / "index.html").write_text(page, encoding="utf-8")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {URL}/sitemap.xml\n", encoding="utf-8")
(OUT / "sitemap.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{URL}/</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>
</urlset>
""", encoding="utf-8")
(OUT / "rss.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>핫터 Pizzeria Hotter</title><link>{URL}/</link><description>{e(DESC)}</description><language>ko</language>
<item><title>{e(TITLE)}</title><link>{URL}/</link><guid>{URL}/</guid><description>{e(DESC)}</description></item>
</channel></rss>
""", encoding="utf-8")
print("built", OUT / "index.html", "SITE_URL=", URL)
