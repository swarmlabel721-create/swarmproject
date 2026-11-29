// みんなの投稿フォーム（/sightings/post/ 専用）
(function () {
  var form = document.getElementById('sighting-form');
  if (!form) return;
  var status = form.querySelector('.upload-status');
  var fileInput = form.querySelector('input[name=photo]');
  var preview = form.querySelector('.upload-preview');
  var resized = null;

  function say(msg, ok) { status.textContent = msg; status.style.color = ok ? 'var(--neon)' : 'var(--pink)'; }

  // 長辺1600pxのJPEGに作り直す（容量対策。位置情報などのデータもここで消える）
  function resize(file) {
    return new Promise(function (resolve, reject) {
      var img = new Image();
      var url = URL.createObjectURL(file);
      img.onload = function () {
        var max = 1600, w = img.naturalWidth, h = img.naturalHeight;
        var k = Math.min(1, max / Math.max(w, h));
        var c = document.createElement('canvas');
        c.width = Math.round(w * k); c.height = Math.round(h * k);
        c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
        URL.revokeObjectURL(url);
        c.toBlob(function (b) { b ? resolve(b) : reject(new Error('変換に失敗しました')); }, 'image/jpeg', 0.85);
      };
      img.onerror = function () { URL.revokeObjectURL(url); reject(new Error('この形式の写真は読み込めませんでした（JPEGで保存して再度お試しください）')); };
      img.src = url;
    });
  }

  fileInput.addEventListener('change', function () {
    resized = null;
    var f = fileInput.files[0];
    if (!f) { preview.hidden = true; return; }
    say('写真を準備中…', true);
    resize(f).then(function (b) {
      resized = b;
      preview.querySelector('img').src = URL.createObjectURL(b);
      preview.hidden = false;
      say('', true);
    }).catch(function (err) { say(err.message); });
  });

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (!resized) { say('写真の準備ができていません'); return; }
    var btn = form.querySelector('button[type=submit]');
    var fd = new FormData(form);
    fd.set('photo', resized, 'photo.jpg');
    btn.disabled = true; say('送信中…', true);
    fetch('/api/sighting-submit', { method: 'POST', body: fd }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (d) {
        if (!r.ok) throw new Error(d.error || ('エラー ' + r.status));
      });
    }).then(function () {
      form.reset(); resized = null; preview.hidden = true;
      say('受け付けました。確認後に SIGHTINGS に掲載します。ありがとうございました。', true);
    }).catch(function (e) { say(e.message); }).then(function () { btn.disabled = false; });
  });
})();
