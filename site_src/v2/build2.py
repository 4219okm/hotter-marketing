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

# 메뉴는 이름만 (가격·설명 없음)
def menu_html():
    out = []
    for sec in D["menu"]:
        rows = "".join(
            f'<li><span class="n">{e(n)}</span></li>'
            for n, p, _desc in sec["items"])
        out.append(f'<div class="mcol"><h3><span>{e(sec["section_en"])}</span>{e(sec["section"])}</h3><ul>{rows}</ul></div>')
    return "".join(out)

# (파일, 화면에 보이는 이름, 칸 모양, 검색엔진과 화면 읽기용 사진 설명)
GALLERY = [
    ("PIZZA", [
        ("g_margherita", "마르게리타", "tall", "토마토소스와 모차렐라, 바질을 올린 핫터 마르게리타 피자"),
        ("g_pumpkin", "치즈 가득 한 판", "tall", "치즈를 가득 올리고 바질을 더한 핫터 피자 한 판"),
        ("g_halfpep", "하프앤하프", "wide", "버섯과 페퍼로니를 반반 올린 핫터 하프앤하프 피자"),
        ("g_meat", "토핑 가득 한 판", "wide", "고기와 페퍼로니 토핑을 가득 올린 핫터 피자")]),
    ("PASTA · PLATES", [
        ("g_creampasta", "크림 파스타", "wide", "바삭한 토핑과 치즈를 올린 핫터 크림 파스타"),
        ("g_funghipasta", "버섯 크림 파스타", "wide", "버섯과 파슬리를 올린 핫터 버섯 크림 파스타"),
        ("g_roastpumpkin", "플레이트", "wide", "크림소스에 구운 단호박을 담은 요리와 페일에일 맥주"),
        ("g_salad", "샐러드", "wide", "토마토와 적양파, 바질을 올린 핫터 샐러드")]),
    ("BEER · WINE · DRINKS", [
        ("g_peach", "한 잔", "tall", "잔에 따른 복숭아 밀맥주와 맥주병"),
        ("g_wine", "내추럴 와인", "tall", "잔에 따른 내추럴 와인과 와인병"),
        ("g_beers", "수제맥주", "", "핫터에 진열된 수제맥주 네 병"),
        ("g_bottles", "보틀", "", "잔에 따른 세종 맥주와 병맥주"),
        ("g_cans", "캔 맥주 라인업", "wide", "헤이지 IPA 등 수제 캔맥주 네 캔")]),
]

def webp_size(path):
    """webp 가로세로 크기 (외부 라이브러리 없이 헤더에서 읽음)."""
    b = path.read_bytes()[:30]
    if b[12:16] == b"VP8 ":
        return tuple(int.from_bytes(b[k:k + 2], "little") & 0x3FFF for k in (26, 28))
    if b[12:16] == b"VP8L":
        n = int.from_bytes(b[21:25], "little")
        return (n & 0x3FFF) + 1, ((n >> 14) & 0x3FFF) + 1
    return tuple(int.from_bytes(b[k:k + 3], "little") + 1 for k in (24, 27))  # VP8X

def gallery_html():
    out = []
    for title, items in GALLERY:
        figs = ""
        for k, cap, cls, alt in items:
            w, h = webp_size(HERE / "img" / f"{k}.webp")
            # 휴대폰에는 작은 사진(_s)을 보낸다
            small = f'<source media="(max-width:480px)" srcset="img/{k}_s.webp">' if (HERE / "img" / f"{k}_s.webp").exists() else ""
            figs += (f'<figure class="{cls}"><picture>{small}<img src="img/{k}.webp" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async"></picture>'
                     f'<figcaption>{e(cap)}</figcaption></figure>')
        out.append(f'<div class="gset"><h3>{e(title)}</h3><div class="grid">{figs}</div></div>')
    return "".join(out)

def hours_html():
    rows = "".join(f'<li><span>{e(h["label"])}</span><b class="num">{h["open"]}–{h["close"]}</b><small>라스트오더 {h["last_order"]}</small></li>' for h in D["hours"])
    b = D["break"]
    rows += f'<li><span>브레이크</span><b class="num">{b["start"]}–{b["end"]}</b><small>점심 라스트오더 {b["lunch_last_order"]}</small></li>'
    return rows

DAYMAP = {"Mo": "Monday", "Tu": "Tuesday", "We": "Wednesday", "Th": "Thursday", "Fr": "Friday", "Sa": "Saturday", "Su": "Sunday"}
def ld_hours():
    """검색엔진용 영업시간. 브레이크타임을 빼고 점심과 저녁으로 나눈다."""
    b, out = D["break"], []
    for h in D["hours"]:
        close = "23:59" if h["close"] == "24:00" else h["close"]
        for o, c in ((h["open"], b["start"]), (b["end"], close)):
            out.append({"@type": "OpeningHoursSpecification", "dayOfWeek": [DAYMAP[x] for x in h["days"]], "opens": o, "closes": c})
    return out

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
    "openingHoursSpecification": ld_hours(),
    "hasMenu": {"@type": "Menu", "hasMenuSection": [{"@type": "MenuSection", "name": s["section"], "hasMenuItem": [
        {"@type": "MenuItem", "name": n} for n, p, _ in s["items"]]}
        for s in D["menu"]]},
}

TITLE = "핫터 Pizzeria Hotter | 의정부역 피자·파스타, 수제맥주·내추럴 와인"
DESC = "의정부역 6번 출구 도보 5분 피제리아 핫터. 피자, 파스타, 수제맥주와 내추럴 와인. 네이버 예약, 쿠팡이츠 주문, 메뉴와 오시는 길."
ORDER = e(L["coupang_eats"])
VERIFY = "".join(f'<meta name="{n}" content="{e(v)}">\n' for n, v in (
    ("naver-site-verification", os.environ.get("NAVER_SITE_VERIFICATION", "")),
    ("google-site-verification", os.environ.get("GOOGLE_SITE_VERIFICATION", ""))) if v)

# 첫 화면 영상 출처 (Vecteezy 무료 라이선스: 출처 표시 필수, 지우지 말 것)
VIDEO_SRC = "https://www.vecteezy.com/video/82483424-close-up-of-gooey-cheese-pizza-slice-with-steam"

MAP_SVG = (pathlib.Path(__file__).parent / "map.svg").read_text(encoding="utf-8")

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
  <picture class="hv"><source media="(max-aspect-ratio:1/1)" srcset="img/hero_m.webp"><img src="img/hero_w.webp" alt="" fetchpriority="high"></picture>
  <video class="hv" id="hv" autoplay muted loop playsinline preload="auto" aria-hidden="true"></video>
  <script>(function(){{var v=document.getElementById("hv"),q=matchMedia("(max-aspect-ratio:1/1)");
    if(matchMedia("(prefers-reduced-motion:reduce)").matches)return;
    v.muted=true;v.addEventListener("playing",function(){{v.classList.add("on")}});
    function set(){{v.src=q.matches?"video/cheese_m.mp4":"video/cheese_w.mp4";var p=v.play();if(p)p.catch(function(){{}})}}
    set();if(q.addEventListener)q.addEventListener("change",set)}})()</script>
  <div class="shade"></div>
  <div class="hero-copy">
    <p class="kicker">의정부역 6번 출구 · 도보 5분</p>
    <h1><span class="en">PIZZERIA<br>HOTTER</span><span class="ko">의정부 피자 · 파스타 · 수제맥주 · 내추럴 와인</span></h1>
  </div>
  <a class="scroll-hint" href="#links" aria-label="아래로">SCROLL</a>
</section>

<section id="links" class="links" aria-label="바로가기">
  <a class="lk main" href="{e(L['naver_booking'])}" {EXT}><b>Reservation</b><small>Naver Booking</small></a>
  <a class="lk main" href="{ORDER}" {EXT}><b>Online Order</b><small>Coupang Eats</small></a>
  <a class="lk" href="tel:{D['phone']}"><b>Call</b><small class="num">{D['phone']}</small></a>
  <a class="lk" href="{e(L['naver_map'])}" {EXT}><b>Directions</b><small>Naver Map</small></a>
  <a class="lk" href="{e(L['instagram'])}" {EXT}><b>Instagram</b><small>@hotter_kr</small></a>
</section>

<section id="menu" class="menu">
  <h2><span>MENU</span>메뉴</h2>
  <div class="mgrid">{menu_html()}</div>
  <p class="note">메뉴는 매장 사정에 따라 바뀔 수 있어요.</p>
</section>

<section id="photos" class="photos">
  <h2><span>TABLE</span>오늘의 테이블</h2>
  {gallery_html()}
</section>

<section id="visit" class="visit">
  <h2><span>FIND US</span>오시는 길</h2>
  <div class="vwrap">
    <figure class="signal" aria-label="의정부역 6번 출구에서 핫터까지 도보 5분">
      {MAP_SVG}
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
      <div class="vbtn"><a class="lk main" href="{e(L['naver_map'])}" {EXT}><b>Naver Map</b><small>Directions</small></a></div>
    </div>
  </div>
</section>
</main>

<footer class="foot">
  <img src="img/logo.webp" alt="" width="56" height="56">
  <p>핫터 Pizzeria Hotter · {e(D['address']['road'])} · <a href="tel:{D['phone']}">{D['phone']}</a></p>
  <p class="sns"><a href="{e(L['instagram'])}" {EXT}>Instagram</a><a href="{e(L['threads'])}" {EXT}>Threads</a><a href="{e(L['naver_map'])}" {EXT}>Naver Place</a><a href="{ORDER}" {EXT}>Online Order</a></p>
  <p class="credit"><a href="{VIDEO_SRC}" {EXT}>Video by Ryan Afrian / Vecteezy</a></p>
</footer>
</body>
</html>
"""

OUT.mkdir(parents=True, exist_ok=True)
for sub in ("img", "fonts", "video"):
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
