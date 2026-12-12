// Pill nav on every page except Home: mobile menu button and the reading-progress ring around the logo dot.
(function () {
  var n = document.getElementById('pillnav');
  if (!n) return;
  var mb = document.getElementById('pmb');
  var shut = function () { n.classList.remove('open'); mb.setAttribute('aria-expanded', 'false'); };
  mb.addEventListener('click', function () { var o = n.classList.toggle('open'); mb.setAttribute('aria-expanded', o); });
  n.querySelectorAll('ul a').forEach(function (a) { a.addEventListener('click', shut); });
  // Close the mobile menu on Escape or a click outside it.
  addEventListener('keydown', function (e) { if (e.key === 'Escape' && n.classList.contains('open')) { shut(); mb.focus(); } });
  document.addEventListener('click', function (e) { if (!n.contains(e.target)) shut(); });
  var bar = document.getElementById('pbar');
  var prog = function () {
    var m = document.documentElement.scrollHeight - innerHeight;
    bar.style.strokeDashoffset = 62.83 * (1 - Math.min(1, Math.max(0, m > 0 ? scrollY / m : 0)));
  };
  addEventListener('scroll', prog, { passive: true });
  addEventListener('resize', prog);
  prog();
})();
// Jakarta clock in the footer.
(function () {
  var el = document.getElementById('jkt');
  if (!el) return;
  var t = function () { el.textContent = (el.dataset.c || 'Jakarta') + ' \u00b7 ' + new Intl.DateTimeFormat(el.dataset.loc || 'en-GB', { hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Jakarta' }).format(new Date()); };
  t();
  setInterval(t, 30000);
})();
