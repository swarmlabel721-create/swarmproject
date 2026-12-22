// 演出：起動シーケンス・スクロール進捗・照準カーソル・文字のデコード・出現アニメ・横スクロールのドラッグ
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var root = document.documentElement;

  // 起動シーケンス（1セッション1回だけ）
  var boot = document.querySelector('.fx-boot');
  if (boot) {
    var seen = false;
    try { seen = sessionStorage.getItem('ttt-boot') === '1'; sessionStorage.setItem('ttt-boot', '1'); } catch (e) {}
    if (seen || reduce) { boot.remove(); }
    else {
      var lines = ['> SIGNAL DETECTED ........ OK', '> SUBJECT: TOM TED TODD', '> ORIGIN: UNKNOWN / LOCATION: EARTH', '> STATUS: IN LOVE WITH EARTH', '> OPENING OBSERVATION LOG_'];
      var pre = boot.querySelector('pre'); var i = 0;
      root.classList.add('is-booting');
      var t = setInterval(function () {
        pre.textContent += (i ? '\n' : '') + lines[i++];
        if (i >= lines.length) { clearInterval(t); setTimeout(function () { boot.classList.add('done'); root.classList.remove('is-booting'); setTimeout(function () { boot.remove(); }, 700); }, 380); }
      }, 170);
    }
  }

  // スクロール進捗バー
  var bar = document.querySelector('.fx-progress');
  function onScroll() {
    var h = document.documentElement.scrollHeight - innerHeight;
    if (bar) bar.style.transform = 'scaleX(' + (h > 0 ? scrollY / h : 0) + ')';
  }
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // 照準カーソル（マウス操作のときだけ）
  var ret = document.querySelector('.fx-reticle');
  if (ret && matchMedia('(pointer: fine)').matches && !reduce) {
    var label = ret.querySelector('span'); var x = innerWidth / 2, y = innerHeight / 2, tx = x, ty = y;
    root.classList.add('has-reticle');
    addEventListener('mousemove', function (e) { tx = e.clientX; ty = e.clientY; ret.classList.add('on'); }, { passive: true });
    document.addEventListener('mouseleave', function () { ret.classList.remove('on'); });
    document.addEventListener('mouseover', function (e) { ret.classList.toggle('hot', !!e.target.closest('a, button, input, select, textarea, label, canvas, [data-drag]')); });
    (function loop() {
      x += (tx - x) * 0.22; y += (ty - y) * 0.22;
      ret.style.transform = 'translate(' + x + 'px,' + y + 'px)';
      label.textContent = 'X' + String(Math.round(tx)).padStart(4, '0') + ' Y' + String(Math.round(ty + scrollY)).padStart(5, '0');
      requestAnimationFrame(loop);
    })();
  } else if (ret) { ret.remove(); }

  // 文字のデコード（ランダムな記号から本来の文字へ）
  var GLYPH = '01#%&*+=<>/\\|ΔΣΞ¥@';
  function decode(el) {
    if (el.dataset.done) return; el.dataset.done = '1';
    if (reduce) return;
    var nodes = []; var w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    while (w.nextNode()) nodes.push({ n: w.currentNode, t: w.currentNode.nodeValue });
    var start = performance.now(), dur = 700;
    (function step(now) {
      var p = Math.min(1, (now - start) / dur);
      nodes.forEach(function (o) {
        var keep = Math.floor(o.t.length * p);
        o.n.nodeValue = o.t.slice(0, keep) + o.t.slice(keep).replace(/\S/g, function () { return GLYPH[(Math.random() * GLYPH.length) | 0]; });
      });
      if (p < 1) requestAnimationFrame(step); else nodes.forEach(function (o) { o.n.nodeValue = o.t; });
    })(start);
  }

  // 本文を単語ごとに分けて、スクロールで順に灯す
  document.querySelectorAll('[data-kinetic]').forEach(function (el) {
    var parts = el.textContent.split(/(?<=[、。])/);
    el.innerHTML = parts.map(function (p, i) { return '<span style="--i:' + i + '">' + p.replace(/[&<>]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]; }) + '</span>'; }).join('');
  });

  // 出現アニメ
  var targets = document.querySelectorAll('.reveal, [data-decode], [data-kinetic], .work-card, .signal-card, .obs, .fam, .log-card, .row, .spec-row');
  targets.forEach(function (el) { el.classList.add('rv'); });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add('in');
        if (en.target.hasAttribute('data-decode')) decode(en.target);
        en.target.querySelectorAll && en.target.querySelectorAll('[data-decode]').forEach(decode);
        io.unobserve(en.target);
      });
    }, { rootMargin: '0px 0px -8% 0px' });
    targets.forEach(function (el) { io.observe(el); });
  } else targets.forEach(function (el) { el.classList.add('in'); });

  // 地球時間の時計
  var clocks = document.querySelectorAll('[data-clock]');
  if (clocks.length) setInterval(function () {
    var d = new Date(); var s = [d.getHours(), d.getMinutes(), d.getSeconds()].map(function (n) { return String(n).padStart(2, '0'); }).join(':');
    clocks.forEach(function (c) { c.textContent = s; });
  }, 1000);

  // 横スクロールの写真をドラッグで動かす
  document.querySelectorAll('[data-drag]').forEach(function (el) {
    var down = false, sx = 0, sl = 0, moved = false;
    el.addEventListener('pointerdown', function (e) { if (e.pointerType !== 'mouse') return; down = true; moved = false; sx = e.clientX; sl = el.scrollLeft; el.classList.add('grabbing'); });
    addEventListener('pointermove', function (e) { if (!down) return; var dx = e.clientX - sx; if (Math.abs(dx) > 3) moved = true; el.scrollLeft = sl - dx; });
    addEventListener('pointerup', function () { down = false; el.classList.remove('grabbing'); });
    el.addEventListener('click', function (e) { if (moved) e.preventDefault(); }, true);
    el.addEventListener('wheel', function (e) { if (Math.abs(e.deltaY) > Math.abs(e.deltaX) && el.scrollWidth > el.clientWidth) { var max = el.scrollWidth - el.clientWidth; if ((e.deltaY > 0 && el.scrollLeft < max) || (e.deltaY < 0 && el.scrollLeft > 0)) { el.scrollLeft += e.deltaY; e.preventDefault(); } } }, { passive: false });
  });
})();
