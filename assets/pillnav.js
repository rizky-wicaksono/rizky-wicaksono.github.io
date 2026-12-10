// Pill nav on every page except Home: mobile menu button and the reading-progress ring around the logo dot.
(function () {
  var n = document.getElementById('pillnav');
  if (!n) return;
  var mb = document.getElementById('pmb');
  mb.addEventListener('click', function () { var o = n.classList.toggle('open'); mb.setAttribute('aria-expanded', o); });
  n.querySelectorAll('ul a').forEach(function (a) { a.addEventListener('click', function () { n.classList.remove('open'); }); });
  var bar = document.getElementById('pbar');
  var prog = function () {
    var m = document.documentElement.scrollHeight - innerHeight;
    bar.style.strokeDashoffset = 62.83 * (1 - Math.min(1, Math.max(0, m > 0 ? scrollY / m : 0)));
  };
  addEventListener('scroll', prog, { passive: true });
  addEventListener('resize', prog);
  prog();
})();
