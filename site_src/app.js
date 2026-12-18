// 핫터 · 실시간 영업 상태(한국 시간 기준) + 스크롤 등장 효과
(() => {
  const D = JSON.parse(document.getElementById('hours-data').textContent);
  const m = t => { const [h, mi] = t.split(':').map(Number); return h * 60 + mi; };
  const days = ['Su', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa'];
  function status() {
    const kst = new Date(Date.now() + (new Date().getTimezoneOffset() + 540) * 60000);
    const now = kst.getHours() * 60 + kst.getMinutes();
    const h = D.hours.find(x => x.days.includes(days[kst.getDay()]));
    const el = document.getElementById('status');
    if (!h || !el) return;
    const [o, b1, b2, c] = [m(h.open), m(D.brk[0]), m(D.brk[1]), m(h.close)];
    let txt, open = false;
    if (now < o) txt = `영업 전 · <b>${h.open}</b> 오픈`;
    else if (now < b1) { open = true; txt = `영업 중 · 브레이크 <b>${D.brk[0]}</b>`; }
    else if (now < b2) txt = `브레이크타임 · <b>${D.brk[1]}</b> 재오픈`;
    else if (now < c) { open = true; txt = `영업 중 · 라스트오더 <b>${h.lo}</b>`; }
    else txt = '영업 종료 · 내일 <b>11:30</b>';
    el.classList.toggle('open', open);
    el.querySelector('span').innerHTML = txt;
  }
  status(); setInterval(status, 60000);

  const els = document.querySelectorAll('.sh, .about-grid, .strip figure, .sig, .tl, .msec, .drinks-txt, .score, .kw, .quotes blockquote, .route, .info, .faq-list');
  if (!('IntersectionObserver' in window)) return;
  els.forEach(e => e.classList.add('rv'));
  const io = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }), { rootMargin: '0px 0px -8% 0px' });
  els.forEach(e => io.observe(e));
})();
