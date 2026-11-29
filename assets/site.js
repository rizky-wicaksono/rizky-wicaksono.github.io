// Small site-wide behaviour, loaded with defer on every page.
(function () {
  // Header: turn into a floating pill once the page is scrolled (styles in style.css, header.site.is-scrolled).
  var h = document.querySelector('header.site');
  if (h) {
    var on = false;
    var check = function () {
      var s = window.scrollY > 24;
      if (s !== on) { on = s; h.classList.toggle('is-scrolled', s); }
    };
    // Reading progress for the ring around the logo dot: 0 to 100 as the page is read.
    var ticking = false;
    var read = function () {
      ticking = false;
      var max = document.documentElement.scrollHeight - window.innerHeight;
      h.style.setProperty('--read', max > 0 ? Math.min(100, Math.round(window.scrollY / max * 100)) : 0);
    };
    check();
    read();
    window.addEventListener('scroll', function () {
      check();
      if (!ticking) { ticking = true; requestAnimationFrame(read); }
    }, { passive: true });
    window.addEventListener('resize', read, { passive: true });
  }
  // Client logo strip: pause / play button (moving content needs a way to stop it).
  document.querySelectorAll('.clients').forEach(function (c) {
    var b = c.querySelector('.clients-toggle');
    if (!b) return;
    b.addEventListener('click', function () {
      var p = c.classList.toggle('paused');
      b.setAttribute('aria-pressed', p ? 'true' : 'false');
    });
  });
})();
