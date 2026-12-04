(function () {
  var toggle = document.querySelector('.nav-toggle');
  var links = document.getElementById('nav-links');
  if (toggle && links) {
    toggle.addEventListener('click', function () {
      var open = links.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    links.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') {
        links.classList.remove('open');
        toggle.setAttribute('aria-expanded', 'false');
      }
    });
  }
  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();

  // Lightbox for .gallery tiles
  var lb = document.getElementById('lightbox');
  if (lb) {
    var img = lb.querySelector('.lb-img'), cap = lb.querySelector('.lb-caption');
    var tiles = [], current = 0;
    document.querySelectorAll('.gallery').forEach(function (g) {
      var group = Array.prototype.slice.call(g.querySelectorAll('a[href]'));
      group.forEach(function (a) {
        a.addEventListener('click', function (e) {
          e.preventDefault(); tiles = group; current = group.indexOf(a); show();
        });
      });
    });
    function show() {
      var a = tiles[current];
      img.src = a.getAttribute('href'); img.alt = a.dataset.caption || '';
      cap.textContent = a.dataset.caption || '';
      lb.hidden = false; document.body.style.overflow = 'hidden';
    }
    function hide() { lb.hidden = true; img.src = ''; document.body.style.overflow = ''; }
    function step(d) { current = (current + d + tiles.length) % tiles.length; show(); }
    lb.querySelector('.lb-close').addEventListener('click', hide);
    lb.querySelector('.lb-prev').addEventListener('click', function (e) { e.stopPropagation(); step(-1); });
    lb.querySelector('.lb-next').addEventListener('click', function (e) { e.stopPropagation(); step(1); });
    lb.addEventListener('click', function (e) { if (e.target === lb || e.target === img) hide(); });
    document.addEventListener('keydown', function (e) {
      if (lb.hidden) return;
      if (e.key === 'Escape') hide(); else if (e.key === 'ArrowLeft') step(-1); else if (e.key === 'ArrowRight') step(1);
    });
    var tx = 0;
    lb.addEventListener('touchstart', function (e) { tx = e.changedTouches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) { var dx = e.changedTouches[0].clientX - tx; if (Math.abs(dx) > 50) step(dx < 0 ? 1 : -1); }, { passive: true });
  }
})();
