/* Подгонка текста под рамки макета, пока стоят шрифты-заменители.
   Однострочные блоки чуть сжимаются по ширине, многострочные — уменьшаются по кеглю (не более чем на 12%).
   С фирменными шрифтами подгонка почти ничего не меняет. Работает только на компьютере и при печати. */
(function () {
  function fit() {
    var desk = window.matchMedia('not screen and (max-width: 900px)').matches || window.__printing;
    document.querySelectorAll('.s .t').forEach(function (el) {
      el.style.transform = ''; el.classList.remove('fitx'); el.style.fontSize = '';
      var inRect = !!el.closest('.rect');
      if ((!desk && !inRect) || el.classList.contains('rot') || el.classList.contains('nofit') || el.classList.contains('hot') || el.classList.contains('ghost') || el.classList.contains('ticker')) return;
      var u = parseFloat(getComputedStyle(el).getPropertyValue('--w')) || 0;
      var boxW = el.clientWidth;
      if (el.classList.contains('nw')) {
        var rg = document.createRange(); rg.selectNodeContents(el);
        var sw = Math.max(rg.getBoundingClientRect().width, 1);
        var k = boxW / sw;
        var stretch = false; // растягивать не нужно — только сжимать, если не влезает
        if (boxW > 0 && (sw > boxW * 1.01 || stretch)) { el.classList.add('fitx'); el.style.transform = 'scaleX(' + k.toFixed(4) + ')'; }
      } else {
        var h = parseFloat(getComputedStyle(el).getPropertyValue('--h'));
        var unit = el.clientWidth / (parseFloat(getComputedStyle(el).getPropertyValue('--w')) || 1);
        var target = h * unit * 1.06, fs = parseFloat(getComputedStyle(el).fontSize), k = 1;
        while (el.scrollHeight > target && k > 0.88) { k -= 0.02; el.style.fontSize = (fs * k) + 'px'; }
      }
    });
  }
  window.addEventListener('load', fit);
  window.addEventListener('resize', function () { clearTimeout(window.__ft); window.__ft = setTimeout(fit, 150); });
  window.addEventListener('beforeprint', function () { window.__printing = true; fit(); });
  window.addEventListener('afterprint', function () { window.__printing = false; fit(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
})();
