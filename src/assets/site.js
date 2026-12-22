// モバイルメニューの開閉
(function () {
  var btn = document.querySelector('.nav-toggle');
  var nav = document.getElementById('nav-menu');
  if (!btn || !nav) return;
  btn.addEventListener('click', function () {
    var open = btn.getAttribute('aria-expanded') === 'true';
    btn.setAttribute('aria-expanded', String(!open));
    btn.setAttribute('aria-label', open ? 'メニューを開く' : 'メニューを閉じる');
    document.body.classList.toggle('menu-open', !open);
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && document.body.classList.contains('menu-open')) btn.click();
  });
})();

// EARTH LOG：アップロードされた記録を読み込んで並べる
(function () {
  var lists = document.querySelectorAll('[data-live-logs]');
  if (!lists.length || !window.fetch) return;
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function card(l) {
    var text = String(l.body || '').split(/\n{2,}/).filter(Boolean).map(function (p) {
      return '<p>' + esc(p).replace(/\n/g, '<br>') + '</p>';
    }).join('');
    var el = document.createElement('article');
    el.className = 'log-card';
    el.setAttribute('data-date', l.date || '');
    el.innerHTML =
      '<div class="log-img"><img src="' + esc(l.image) + '" alt="' + esc(l.alt || l.title) + '" loading="lazy"></div>' +
      '<div class="log-body"><p class="meta"><span class="date">' + esc(l.date) + '</span>' +
      (l.place ? '<span class="tag">LOCATION: ' + esc(l.place) + '</span>' : '') + '</p>' +
      '<h3 class="log-title">' + esc(l.title) + '</h3><div class="text">' + text + '</div></div>';
    return el;
  }
  fetch('/api/logs').then(function (r) { return r.ok ? r.json() : { logs: [] }; }).then(function (d) {
    var logs = (d && d.logs) || [];
    if (!logs.length) return;
    lists.forEach(function (list) {
      var cards = Array.prototype.slice.call(list.querySelectorAll('.log-card'));
      logs.forEach(function (l) { cards.push(card(l)); });
      cards.sort(function (a, b) { return (b.getAttribute('data-date') || '').localeCompare(a.getAttribute('data-date') || ''); });
      var limit = parseInt(list.getAttribute('data-limit') || '0', 10);
      if (limit) cards = cards.slice(0, limit);
      list.innerHTML = '';
      cards.forEach(function (c) { list.appendChild(c); });
      var sec = list.closest('[data-reveal-on-logs]');
      if (sec && cards.length) sec.hidden = false;
    });
    var count = document.querySelector('.rec-count .rec-num');
    if (count && document.querySelector('[data-live-logs]:not([data-limit])')) {
      count.textContent = String(document.querySelectorAll('[data-live-logs] .log-card').length).padStart(2, '0');
    }
  }).catch(function () {});
})();

// SIGHTINGS：承認済みのみんなの投稿を並べる
(function () {
  var lists = document.querySelectorAll('[data-live-sightings]');
  if (!lists.length || !window.fetch) return;
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function card(x) {
    var label = x.kind === 'OWNER' ? '持っている' : '見つけた';
    return '<figure class="sighting-card">' +
      '<div class="sighting-img"><img src="' + esc(x.image) + '" alt="' + esc((x.name || 'ANONYMOUS') + 'さんが' + label + 'TOM TED TODD') + '" loading="lazy"><span class="tag tag-kind">' + esc(x.kind) + '</span></div>' +
      '<figcaption><p class="meta"><span class="date">' + esc(x.date) + '</span>' + (x.place ? '<span class="tag">LOCATION: ' + esc(x.place) + '</span>' : '') + '</p>' +
      '<p class="mono small dim">SIGHTING #' + String(x.no || 0).padStart(3, '0') + '</p>' +
      '<p class="mono small">REPORTED BY: ' + esc(x.name || 'ANONYMOUS') + '</p>' +
      (x.comment ? '<p class="sighting-comment">' + esc(x.comment).replace(/\n/g, '<br>') + '</p>' : '') +
      '</figcaption></figure>';
  }
  fetch('/api/sightings').then(function (r) { return r.ok ? r.json() : { sightings: [] }; }).then(function (d) {
    var items = (d && d.sightings) || [];
    lists.forEach(function (list) {
      var limit = parseInt(list.getAttribute('data-limit') || '0', 10);
      var shown = limit ? items.slice(0, limit) : items;
      if (shown.length) list.innerHTML = shown.map(card).join('');
    });
    // 最後に目撃された場所（キャラが今どこを旅しているか）
    var last = items.filter(function (x) { return x.place; })[0];
    document.querySelectorAll('[data-last-seen]').forEach(function (el) {
      if (!last) return;
      el.innerHTML = '<span class="status-dot"></span>LAST SEEN: <strong>' + esc(last.place) + '</strong> / ' + esc(last.date) +
        ' <span class="dim">— SIGHTING #' + String(last.no).padStart(3, '0') + '</span>';
      el.hidden = false;
    });
    var count = document.querySelector('.rec-count .rec-num');
    if (count && document.querySelector('[data-live-sightings]:not([data-limit])')) count.textContent = String(items.length).padStart(2, '0');
  }).catch(function () {});
})();

// PCのHERO：基準サイズ（1280×752）に対する倍率を計算して、構成を固定する
(function () {
  var hero = document.querySelector('.hero');
  if (!hero) return;
  function fit() {
    var s = Math.min(window.innerWidth / 1280, (window.innerHeight - 48) / 752);
    hero.style.setProperty('--hero-s', String(Math.max(0.6, Math.min(s, 1.8))));
  }
  fit();
  window.addEventListener('resize', fit);
})();
