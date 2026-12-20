#!/usr/bin/env python3
"""핫터 웹사이트 빌드: data.json -> ../site/index.html, sitemap.xml, robots.txt

사용법:  python3 build.py                         → ../site  (기본 테마 oven)
        THEME=quiet OUT=../drafts/b python3 build.py → 시안 폴더로 빌드
        SITE_URL=https://내도메인 python3 build.py
테마: themes/<THEME>.css  (oven = Night Oven, quiet = Quiet Place)
"""
import json, os, html, datetime, pathlib, shutil

HERE = pathlib.Path(__file__).resolve().parent
THEME = os.environ.get("THEME", "oven")
OUT = pathlib.Path(os.environ.get("OUT", HERE.parent / "site")).resolve()
Q = THEME == "quiet"
M = THEME == "map"
HERO_IMG, HERO_W = ("margherita", 720) if M else ("halfhalf", 900)
# map 테마: 마르게리타 위 토핑 이름표 (x%, y%, 라벨, 설명) — 메뉴 설명(토마토·모차렐라·바질)과 도우에서만 가져옴
_CO = [(57, 66, "BASIL", "바질", "l"), (64, 16, "MOZZARELLA", "모차렐라", ""), (40, 44, "TOMATO", "토마토 소스", "l"), (80, 84, "CRUST", "쫄깃한 도우", "")]
CALLOUTS = "".join(f'<span class="co {sd}" style="--x:{x}%;--y:{y}%"><i></i><b>{a}</b><small>{k}</small></span>' for x, y, a, k, sd in _CO) if M else ""
D = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
URL = os.environ.get("SITE_URL", D["site_url"]).rstrip("/")
NAVER_VERIFY = os.environ.get("NAVER_SITE_VERIFICATION", "")
GOOGLE_VERIFY = os.environ.get("GOOGLE_SITE_VERIFICATION", "")
TODAY = datetime.date.today().isoformat()
e = html.escape
won = lambda n: f"{n:,}원"

# ---------- structured data (schema.org) ----------
day_map = {"Mo": "Monday", "Tu": "Tuesday", "We": "Wednesday", "Th": "Thursday", "Fr": "Friday", "Sa": "Saturday", "Su": "Sunday"}
hours_spec = []
for h in D["hours"]:
    days = [day_map[d] for d in h["days"]]
    close = "23:59" if h["close"] == "24:00" else h["close"]
    hours_spec.append({"@type": "OpeningHoursSpecification", "dayOfWeek": days, "opens": h["open"], "closes": D["break"]["start"]})
    hours_spec.append({"@type": "OpeningHoursSpecification", "dayOfWeek": days, "opens": D["break"]["end"], "closes": close})

menu_ld = {"@type": "Menu", "name": "핫터 메뉴", "hasMenuSection": []}
for sec in D["menu"]:
    menu_ld["hasMenuSection"].append({
        "@type": "MenuSection", "name": sec["section"],
        "hasMenuItem": [{"@type": "MenuItem", "name": n, **({"description": d} if d else {}),
                         "offers": {"@type": "Offer", "price": p, "priceCurrency": "KRW"}} for n, p, d in sec["items"]]})

restaurant = {
    "@context": "https://schema.org",
    "@type": "Restaurant",
    "@id": URL + "/#restaurant",
    "name": "핫터 (Pizzeria Hotter)",
    "alternateName": ["핫터", "Hotter", "피제리아 핫터", "Pizzeria Hotter"],
    "description": "의정부역 6번 출구 도보 5분, 수제 피자와 파스타, 수제맥주와 내추럴 와인을 즐기는 의정부 피제리아. 1층은 바, 2층은 아늑한 다이닝 공간.",
    "url": URL + "/",
    "image": [URL + "/img/og.jpg", URL + "/img/halfhalf.webp", URL + "/img/hero.webp"],
    "logo": URL + "/img/logo.png",
    "telephone": "+82-" + D["phone"].lstrip("0"),
    "priceRange": "₩10,000~₩25,000",
    "servesCuisine": ["피자", "파스타", "이탈리안", "양식", "수제맥주", "내추럴 와인"],
    "address": {"@type": "PostalAddress", "streetAddress": "시민로122번길 26 1층, 2층", "addressLocality": D["address"]["locality"],
                "addressRegion": D["address"]["region"], "addressCountry": "KR"},
    "geo": {"@type": "GeoCoordinates", "latitude": D["geo"]["lat"], "longitude": D["geo"]["lng"]},
    "hasMap": D["links"]["naver_map"],
    "openingHoursSpecification": hours_spec,
    "acceptsReservations": "True",
    "hasMenu": menu_ld,
    "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True} for n in ["무선 인터넷", "예약", "포장", "배달", "주차(18시 이후)"]],
    "paymentAccepted": "카드, 지역화폐(카드형), 제로페이, 간편결제",
    "sameAs": [D["links"]["instagram"], D["links"]["threads"], D["links"]["naver_map"]],
}
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in D["faq"]]}
site_ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "핫터 Pizzeria Hotter", "url": URL + "/", "inLanguage": "ko-KR"}

def ld(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + "</script>"

# ---------- page sections (Night Oven) ----------
def mins(t): h, m = t.split(":"); return int(h) * 60 + int(m)

SIGS = [
    ("halfhalf", 900, 900, "하프앤하프 피자", "Half & Half", 20000, "고민될 땐 반반. 미트러버와 통감자처럼 두 가지 피자를 한 판에."),
    ("pulledpork", 720, 720, "풀드포크 BBQ 피자", "Pulled Pork BBQ", 21000, "24시간 수비드, 참나무 4시간 훈연. 연기를 마시는 수준의 훈연향."),
    ("margherita", 720, 720, "마르게리타 피자", "Margherita", 18000, "토마토, 모차렐라, 바질. 쫄깃한 도우의 기본."),
    ("funghi", 900, 547, "버섯 크림 파스타", "Funghi Cream", 12000, "진한 크림소스에 버섯과 파슬리. 피자와 나눠 먹기 좋은 파스타."),
]
sig_html = "\n".join(f'''<article class="sig glass{' wide' if k == 'funghi' else ''}">
  <div class="sig-meta"><span>{i:02d}</span><span>{e(en)}</span></div>
  <div class="sig-img"><img src="img/cut/{k}.webp" alt="의정부 핫터 {e(n)}" loading="lazy" width="{w}" height="{h}" decoding="async"></div>
  <h3>{e(n)}</h3>
  <p class="sig-price"><span class="num">{p // 1000},{p % 1000:03d}</span><small>원</small></p>
  <p class="sig-desc">{e(t)}</p>
</article>''' for i, (k, w, h, n, en, p, t) in enumerate(SIGS, 1))

menu_html = ""
for sec in D["menu"]:
    rows = "".join(f'<li><span class="mn">{e(n)}{f"<small>{e(d)}</small>" if d else ""}</span><i></i><span class="mp num">{p:,}</span></li>' for n, p, d in sec["items"])
    menu_html += f'<div class="msec"><h3><span class="en">{e(sec["section_en"])}</span>{e(sec["section"])}<em class="num">{len(sec["items"]):02d}</em></h3><ul>{rows}</ul></div>'

rs = D["review_stats"]
kw_max = rs["keywords"][0][1]
kw_html = "".join(f'<li><span class="k">{e(k)}</span><span class="bar"><b style="--w:{c / kw_max * 100:.1f}%"></b></span><em class="num">{c}</em></li>' for k, c in rs["keywords"])

# hours as data: 24h bars (06:00–24:00 window)
W0, W1 = 6 * 60, 24 * 60
pct = lambda t: (min(max(mins(t), W0), W1) - W0) / (W1 - W0) * 100
bk = D["break"]
hours_html = ""
for h in D["hours"]:
    a, b1, b2, c = pct(h["open"]), pct(bk["start"]), pct(bk["end"]), pct(h["close"])
    hours_html += f'''<div class="hrow">
  <div class="hl"><b>{e(h["label"])}</b><span class="num">{h["open"]} – {h["close"]}</span><small>라스트오더 {h["last_order"]}</small></div>
  <div class="hbar"><i style="left:{a:.2f}%;width:{b1 - a:.2f}%"></i><i style="left:{b2:.2f}%;width:{c - b2:.2f}%"></i><s style="left:{b1:.2f}%;width:{b2 - b1:.2f}%"></s></div>
</div>'''
hscale = "".join(f'<span style="left:{(t - 6) / 18 * 100:.2f}%">{t:02d}</span>' for t in range(6, 25, 3))

faq_html = "".join(f'<details><summary><span class="num">{i:02d}</span>{e(q)}</summary><p>{e(a)}</p></details>' for i, (q, a) in enumerate(D["faq"], 1))

# dial ticks around the hero pizza
ticks = []
for i in range(120):
    L = 14 if i % 10 == 0 else (8 if i % 5 == 0 else 4)
    cls = ' class="a"' if i in (0, 1, 2) else ""
    ticks.append(f'<line x1="300" y1="{8}" x2="300" y2="{8 + L}" transform="rotate({i * 3} 300 300)"{cls}/>')
ticks = "".join(ticks)

hours_js = json.dumps({"hours": [{"days": h["days"], "open": h["open"], "close": h["close"], "lo": h["last_order"]} for h in D["hours"]],
                       "brk": [bk["start"], bk["end"]]}, ensure_ascii=False)

TITLE = "핫터 Pizzeria Hotter | 의정부 피자·파스타 맛집, 의정부역 수제맥주·와인"
DESC = ("의정부역 6번 출구 도보 5분 의정부 피자 맛집 핫터. 수제 피자, 명란·크림 파스타, 수제맥주와 내추럴 와인. "
        f"네이버 방문자 리뷰 {rs['visitor_reviews']}개 평점 {rs['score']}. 의정부 데이트·소개팅 코스, 1층 바 2층 다이닝.")

verify = ""
if NAVER_VERIFY: verify += f'<meta name="naver-site-verification" content="{e(NAVER_VERIFY)}">\n'
if GOOGLE_VERIFY: verify += f'<meta name="google-site-verification" content="{e(GOOGLE_VERIFY)}">\n'
L = D["links"]
ORDER = L['coupang_eats'].replace('&', '&amp;')  # 쿠팡이츠 온라인 주문
ext = 'target="_blank" rel="noopener"'

page = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(TITLE)}</title>
<meta name="description" content="{e(DESC)}">
<meta name="keywords" content="의정부 맛집, 의정부역 맛집, 의정부 피자, 의정부 파스타, 의정부 데이트, 의정부 소개팅, 의정부 피맥, 의정부 수제맥주, 의정부 와인바, 핫터, Pizzeria Hotter">
<link rel="canonical" href="{URL}/">
<meta name="robots" content="{"noindex, nofollow" if os.environ.get("NOINDEX") else "index, follow, max-image-preview:large"}">
{verify}<meta property="og:type" content="restaurant">
<meta property="og:site_name" content="핫터 Pizzeria Hotter">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{e(TITLE)}">
<meta property="og:description" content="{e(DESC)}">
<meta property="og:url" content="{URL}/">
<meta property="og:image" content="{URL}/img/og.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="628">
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="KR-41"><meta name="geo.placename" content="의정부시">
<meta name="geo.position" content="{D['geo']['lat']};{D['geo']['lng']}"><meta name="ICBM" content="{D['geo']['lat']}, {D['geo']['lng']}">
<meta name="theme-color" content="{"#f2f1ee" if Q else ("#dfe3da" if M else "#0b0a09")}">
<link rel="icon" href="favicon.png"><link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<link rel="preload" as="image" href="img/cut/{HERO_IMG}.webp">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@200;300;400&family=Archivo:wdth,wght@75..100,500..900&display=swap">
<link rel="stylesheet" href="style.css">
{ld(restaurant)}
{ld(faq_ld)}
{ld(site_ld)}
</head>
<body class="t-{THEME}">
<div class="grain" aria-hidden="true"></div>
<header class="top">
  <a class="brand" href="#"><img src="img/logo.webp" alt="핫터 로고" width="36" height="36"><span>{"pizzeria hotter." if Q else "PIZZERIA HOTTER"}</span></a>
  <p class="status" id="status" aria-live="polite"><i></i><span>의정부 · 시민로</span></p>
  <nav><a href="#signature">메뉴</a><a href="#reviews">리뷰</a><a href="#visit">오시는 길</a><a class="btn sm" href="{L['naver_booking']}" {ext}>예약</a></nav>
</header>

<main>
<section class="hero">
  <div class="hero-txt">
    <p class="eyebrow"><span class="num">37.7373°N · 127.0484°E</span> 의정부역 6번 출구 · 도보 5분</p>
    <h1><span class="h1-ko">의정부 피자 · 파스타</span><span class="h1-en">{"pizzeria<br>hotter<em>.</em>" if Q else ("PIZZERIA<br>HOTTER<em>°</em>" if M else "Pizzeria<br>Hotter<em>.</em>")}</span></h1>
    <p class="lead">천천히 구운 피자, 차갑게 따른 맥주, 고른 내추럴 와인. 1층은 바, 2층은 아늑한 다이닝.</p>
    <div class="cta">
      <a class="btn" href="{L['naver_booking']}" {ext}>네이버 예약</a>
      <a class="btn" href="{ORDER}" {ext}>Online Order</a>
      <a class="btn ghost" href="tel:{D['phone']}">전화 <span class="num">{D['phone']}</span></a>
      <a class="btn ghost" href="{L['naver_map']}" {ext}>길찾기 →</a>
    </div>
  </div>
  <div class="dial" aria-hidden="true">
    <svg viewBox="0 0 600 600" class="ticks">{ticks}<circle cx="300" cy="300" r="268" class="orbit"/><circle cx="300" cy="300" r="290" class="ring"/></svg>
    <div class="spin"><img src="img/cut/{HERO_IMG}.webp" alt="" width="{HERO_W}" height="{HERO_W}" fetchpriority="high">{CALLOUTS}</div>
    <span class="dl t">{"MARGHERITA" if M else "HALF &amp; HALF"}</span><span class="dl r num">{"18,000" if M else "20,000"}</span><span class="dl b">HAND-STRETCHED</span><span class="dl l">UIJEONGBU</span>
  </div>
  <dl class="stats">
    <div><dt>네이버 방문자 평점</dt><dd class="num">{rs['score']}</dd></div>
    <div><dt>방문자 리뷰</dt><dd class="num">{rs['visitor_reviews']}</dd></div>
    <div><dt>풀드포크 수비드 + 훈연</dt><dd class="num">28<small>h</small></dd></div>
    <div><dt>의정부역 6번 출구에서</dt><dd class="num">5<small>min</small></dd></div>
  </dl>
</section>

<section class="sec about">
  <header class="sh"><span class="idx">01</span><span class="en">ABOUT</span><h2>Good For You!</h2></header>
  <div class="about-grid">
    <p class="big-p">핫터는 의정부동 시민로 골목의 작은 피제리아예요. 직접 반죽한 쫄깃한 도우, 명란·크림·오일 파스타, 그리고 다양한 수제맥주와 내추럴 와인.</p>
    <p>빈티지한 1층 바와 가정집 같은 2층 덕분에 의정부 데이트, 소개팅, 친구와의 피맥 코스로 많이 찾아 주세요. 평일 점심에는 런치세트도 있어요.</p>
  </div>
  <div class="strip">
    <figure><img src="img/night.webp" alt="밤의 핫터 외관" loading="lazy" width="900" height="1200"><figcaption>1F · BAR</figcaption></figure>
    <figure><img src="img/wine.webp" alt="핫터 내추럴 와인과 램프" loading="lazy" width="900" height="1200"><figcaption>NATURAL WINE</figcaption></figure>
    <figure><img src="img/bottles.webp" alt="핫터 수제맥주 병" loading="lazy" width="900" height="1200"><figcaption>CRAFT BEER</figcaption></figure>
    <figure><img src="img/crust.webp" alt="핫터 피자 크러스트" loading="lazy" width="900" height="1200"><figcaption>CRUST</figcaption></figure>
  </div>
</section>

<section class="sec sigs" id="signature">
  <header class="sh"><span class="idx">02</span><span class="en">SIGNATURE</span><h2>핫터 대표 메뉴</h2></header>
  <div class="sig-grid">{sig_html}</div>
</section>

<section class="sec process">
  <header class="sh"><span class="idx">03</span><span class="en">28 HOURS</span><h2>풀드포크 한 판이 나오기까지</h2></header>
  <div class="tl glass">
    <div class="tl-bar"><i class="sv" style="width:{24 / 28 * 100:.3f}%"></i><i class="sm" style="width:{4 / 28 * 100:.3f}%"></i></div>
    <div class="tl-scale">{''.join(f'<span style="left:{h / 28 * 100:.3f}%" class="num">{h}h</span>' for h in range(0, 29, 4))}</div>
    <ol class="tl-steps">
      <li><span class="num">00–24h</span><b>수비드</b><p>향신료를 입힌 돼지고기를 저온에서 24시간.</p></li>
      <li><span class="num">24–28h</span><b>참나무 훈연</b><p>참나무로 4시간. 깊게 밴 훈연향.</p></li>
      <li><span class="num">+ 피자</span><b>찢고, 올리고, 굽기</b><p>결대로 찢어 BBQ 소스와 함께 피자 위로.</p></li>
    </ol>
  </div>
</section>

<section class="sec menu" id="menu">
  <header class="sh"><span class="idx">04</span><span class="en">MENU</span><h2>전체 메뉴</h2></header>
  <div class="menu-grid">{menu_html}</div>
  <p class="note">가격 단위 원. 메뉴와 가격은 매장 사정에 따라 바뀔 수 있어요. 최신 정보는 <a href="{L['naver_map']}" {ext}>네이버 플레이스</a>에서 확인해 주세요.</p>
</section>

<section class="sec drinks">
  <figure class="drinks-img"><img src="img/beerdish.webp" alt="핫터 수제맥주와 구운 단호박 블루치즈 크림" loading="lazy" width="1200" height="1099"></figure>
  <div class="drinks-txt glass">
    <header class="sh"><span class="idx">05</span><span class="en">DRINKS</span><h2>피맥과 와인</h2></header>
    <p>생맥주부터 IPA, 스타우트, 임페리얼 스타우트까지. 피자와 어울리는 수제맥주를 골라 두었어요.</p>
    <ul class="facts"><li><span>내추럴 와인</span><b>글라스 · 보틀</b></li><li><span>와인 포장</span><b class="num">−10%</b></li><li><span>생맥주</span><b>탭</b></li></ul>
  </div>
</section>

<section class="sec reviews" id="reviews">
  <header class="sh"><span class="idx">06</span><span class="en">REVIEWS</span><h2>손님들이 말하는 핫터</h2></header>
  <div class="rv-grid">
    <div class="score">
      <p class="num huge">{rs['score']}</p>
      <p class="sub"><span class="num">/ 5.00</span> 네이버 방문자 리뷰 <span class="num">{rs['visitor_reviews']}</span> · 블로그 <span class="num">{rs['blog_reviews']}</span></p>
      <p class="asof num">AS OF {rs['as_of']}</p>
    </div>
    <ul class="kw glass">{kw_html}</ul>
  </div>
  <div class="quotes">
    <blockquote>사장님도 친절하시고, 음식도 정말 맛있어요. 분위기도 좋아서 조용히 이야기 나누기 좋습니다.</blockquote>
    <blockquote>명란파스타는 비리거나 짜지 않고 감칠맛이 살아 있어서 계속 손이 갔어요.</blockquote>
    <blockquote>1, 2층 매장 분위기도 깔끔하고 예뻐서 데이트나 소개팅 코스로 강추해요.</blockquote>
  </div>
  <p class="note">네이버 플레이스 방문자 리뷰 키워드와 리뷰 일부. <a href="{L['naver_review']}" {ext}>리뷰 전체 보기 →</a></p>
</section>

<section class="sec visit" id="visit">
  <header class="sh"><span class="idx">07</span><span class="en">VISIT</span><h2>오시는 길 · 영업시간</h2></header>
  <div class="visit-grid">
    <div class="route glass">
      <svg viewBox="0 0 520 320" role="img" aria-label="의정부역 6번 출구에서 핫터까지 도보 약 5분 개략도">
        <defs><pattern id="g" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" class="gl"/></pattern></defs>
        <rect width="520" height="320" fill="url(#g)"/>
        <path class="blk" d="M30 40h150v70H30zM220 30h120v60H220zM380 50h110v90H380zM30 170h120v110H30zM190 200h140v90H190zM370 190h120v100H370z"/>
        <path class="rail" d="M0 140 L520 150"/><path class="rail2" d="M0 146 L520 156"/>
        <path class="path" d="M110 152 C 150 175, 190 168, 230 180 S 320 175, 350 168"/>
        <circle cx="110" cy="152" r="5" class="stn"/><text x="60" y="132" class="lbl">의정부역 · 6번 출구</text>
        <circle cx="350" cy="168" r="14" class="pin-h"/><circle cx="350" cy="168" r="5" class="pin"/>
        <text x="372" y="182" class="lbl a">HOTTER</text><text x="230" y="206" class="lbl s">≈ 5 MIN WALK</text>
      </svg>
      <p class="cap">개략도 · 실제 축척과 다를 수 있어요</p>
    </div>
    <div class="info">
      <address><b>핫터 Pizzeria Hotter</b>{e(D['address']['road'])}<small>(지번) {e(D['address']['jibun'])}</small></address>
      <ul class="how">
        <li><span>지하철</span>의정부역 6번 출구 도보 약 5분</li>
        <li><span>버스</span>한화생명입구 정류장 하차</li>
        <li><span>주차</span>18시 이후 맞은편 공업사 주차 가능</li>
        <li><span>전화</span><a class="num" href="tel:{D['phone']}">{D['phone']}</a></li>
      </ul>
      <div class="hours">{hours_html}
        <div class="hscale">{hscale}</div>
        <p class="hnote"><s></s> 브레이크타임 <span class="num">{bk['start']} – {bk['end']}</span> · 점심 라스트오더 <span class="num">{bk['lunch_last_order']}</span></p>
      </div>
      <div class="cta">
        <a class="btn" href="{L['naver_map']}" {ext}>네이버 지도에서 보기</a>
        <a class="btn ghost" href="{L['naver_booking']}" {ext}>네이버 예약</a>
        <a class="btn ghost" href="{ORDER}" {ext}>Online Order (쿠팡이츠)</a>
      </div>
    </div>
  </div>
</section>

<section class="sec faq" id="faq">
  <header class="sh"><span class="idx">08</span><span class="en">FAQ</span><h2>자주 묻는 질문</h2></header>
  <div class="faq-list">{faq_html}</div>
</section>
</main>

<footer>
  <p class="f-big">Good For You<em>!</em></p>
  <div class="f-row">
    <p><b>핫터 Pizzeria Hotter</b><br>{e(D['address']['road'])} · <span class="num">{D['phone']}</span></p>
    <p class="sns"><a href="{L['instagram']}" {ext}>Instagram</a><a href="{L['threads']}" {ext}>Threads</a><a href="{L['naver_map']}" {ext}>Naver Place</a><a href="{ORDER}" {ext}>Online Order</a></p>
  </div>
</footer>
<a class="float" href="{L['naver_booking']}" {ext}>예약하기</a>
<script id="hours-data" type="application/json">{hours_js}</script>
<script src="app.js" defer></script>
</body>
</html>
"""
OUT.mkdir(parents=True, exist_ok=True)
shutil.copytree(HERE / "static", OUT, dirs_exist_ok=True)
shutil.copy(HERE / "themes" / f"{THEME}.css", OUT / "style.css")
shutil.copy(HERE / "app.js", OUT / "app.js")
(OUT / "index.html").write_text(page, encoding="utf-8")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nUser-agent: Yeti\nAllow: /\n\nSitemap: {URL}/sitemap.xml\n", encoding="utf-8")
(OUT / "sitemap.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{URL}/</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>
</urlset>
""", encoding="utf-8")
(OUT / "rss.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>핫터 Pizzeria Hotter</title><link>{URL}/</link><description>{e(DESC)}</description><language>ko</language>
<item><title>{e(TITLE)}</title><link>{URL}/</link><description>{e(DESC)}</description><pubDate>{datetime.datetime.now(datetime.timezone.utc).strftime('%a, %d %b %Y %H:%M:%S GMT')}</pubDate></item>
</channel></rss>
""", encoding="utf-8")
print("built", OUT / "index.html", "THEME=", THEME, "SITE_URL=", URL)
