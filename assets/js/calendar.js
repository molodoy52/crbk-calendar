/* Мобильные версии календаря проектов, цен и рейтингов АКАР.
   Данные: projects.js и tables.js */
(function () {
  var ICONS = { start: 'assets/img/ui/ic-start.svg', deadline: 'assets/img/ui/ic-deadline.svg', award: 'assets/img/ui/ic-award.svg' };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]; }); };
  var link = function (name, url) {
    if (!url || url === '#') return esc(name);
    var ext = /^https?:/.test(url);
    return '<a href="' + esc(url) + '"' + (ext ? ' target="_blank" rel="noopener"' : '') + '>' + esc(name) + '</a>';
  };

  var cal = document.getElementById('cal-m');
  if (cal && window.PROJECTS) {
    cal.innerHTML = PROJECTS.map(function (p) {
      var rows = '';
      p.bars.forEach(function (b) {
        b.items.forEach(function (it) {
          rows += '<dt>' + (ICONS[it.icon] ? '<img src="' + ICONS[it.icon] + '" alt="">' : '') + '</dt>' +
                  '<dd style="text-align:left;font-weight:400">' + esc(it.title) + '</dd><dd>' + esc(it.date) + '</dd>';
        });
      });
      return '<div class="mcard cal"><h3>' + link(p.name, p.url) + '</h3><dl>' + rows + '</dl></div>';
    }).join('');
  }

  var pr = document.getElementById('pricing-m');
  if (pr && window.PRICING) {
    pr.innerHTML = PRICING.rows.map(function (r) {
      var dl = r.p.map(function (v, i) { return '<dt>' + PRICING.periods[i] + '</dt><dd>' + v + '</dd>'; }).join('');
      return '<div class="mcard"><h3>' + link(r.name, r.url) + '*</h3><dl>' + dl + '</dl></div>';
    }).join('') + '<p class="note">' + PRICING.note + '</p>';
  }

  var ak = document.getElementById('akar-m');
  if (ak && window.AKAR) {
    var block = function (title, list) {
      return '<h3 style="font-weight:500;font-size:18px;margin:22px 0 10px">' + title + '</h3>' + list.map(function (r) {
        var pts = Object.keys(r.pts).map(function (k) { return '<span>' + esc(k) + '<b>' + r.pts[k] + '</b></span>'; }).join('');
        return '<div class="mcard"><h3>' + esc(r.name) + '</h3><div class="pts">' + pts + '</div></div>';
      }).join('');
    };
    ak.innerHTML = block('Сегменты и баллы рейтинга креативности АКАР', AKAR.creative) +
                   block('Сегменты и баллы рейтинга эффективности АКАР', AKAR.efficiency);
  }
})();
