// Structure that Verso markup cannot express. Keep theme-specific code in a separate function below.
// A drawing that moves on each click: `<svg class="scene">` with one `<g class="fragment tick"/>` for each click. `data-at="x,y,turn,scale;..."`
// gives an item one place for each step, and `data-on="1-3"` shows an item in these steps. The PDF has the last step, or the step in `data-print`.
const play = (svg, k) => {
  svg.querySelectorAll('[data-at]').forEach(e => { const at = e.dataset.at.split(';'), [x, y, r, z] = at[Math.min(k, at.length - 1)].split(',');
    e.style.transform = `translate(${x}px, ${y}px) rotate(${r}deg) scale(${z})`; e.style.opacity = z == 0 ? 0 : 1; });
  svg.querySelectorAll('[data-on]').forEach(e => { const [a, b] = e.dataset.on.split('-').map(Number); e.classList.toggle('now', k >= a && k <= b); });
};
const playAll = () => document.querySelectorAll('svg.scene').forEach(v => play(v, v.querySelectorAll('.tick.visible').length));
const start = Number(location.hash.match(/^#\/(\d+)/)?.[1] || 0);  // read it before reveal.js changes the address
document.addEventListener('DOMContentLoaded', () => {
  let slides = [];
  const setup = () => {
    slides = [...document.querySelectorAll('.slides > section')];
    // The color scheme of the cover is the scheme of the deck. A slide can have its own.
    const schemeOf = s => (s.dataset.state || '').split(' ').find(t => t.startsWith('scheme-'));
    const scheme = slides[0] && schemeOf(slides[0]);
    if (scheme) slides.filter(s => !schemeOf(s)).forEach(s => { s.dataset.state = `${s.dataset.state || ''} ${scheme}`.trim(); });
    slides.forEach((s, i) => {
      s.dataset.n = `${i + 1} / ${slides.length}`;
      // Give reveal.js the color that theme.css sets. It then fills the window around the slide, and Verso
      // chooses the Lean token colors for a light or a dark slide. Without this, code gets the dark-slide colors.
      s.dataset.backgroundColor = getComputedStyle(s).backgroundColor;
      // `:::steps`: every list item except the first on the slide becomes one reveal.js step.
      [...s.querySelectorAll('.steps li')].slice(1).forEach(li => li.classList.add('fragment'));
      if (s.querySelector('.ask')) s.querySelectorAll('.el-chain .i').forEach((e, k) => { e.classList.add('fragment'); e.dataset.fragmentIndex = k; });  // a question hides its first answer too
    });
    // A section name in the slide state, for example `state := some "income tab:Cash_flows"`, makes a section bar.
    // The theme decides if the bar is visible.
    const tabOf = s => (s.dataset.state || '').split(' ').find(t => t.startsWith('tab:'))?.slice(4).replaceAll('_', ' ');
    const tabs = [...new Set(slides.map(tabOf).filter(Boolean))];
    slides.filter(tabOf).forEach(s => {
      const nav = document.createElement('nav');
      nav.className = 'tabs';
      tabs.forEach(t => {
        const a = nav.appendChild(document.createElement('a'));
        a.textContent = t;
        a.href = '#/' + slides.findIndex(x => tabOf(x) === t);
        if (t === tabOf(s)) a.setAttribute('aria-current', 'true');
      });
      s.prepend(nav);
    });
    // `:::box "brandmark"` on the cover holds the logo of the deck. Each other slide gets a copy at one fixed place.
    const logo = slides[0]?.querySelector('.brandmark');
    if (logo) slides.slice(1).filter(s => !s.querySelector('.brandmark')).forEach(s => {
      const copy = logo.cloneNode(true), nav = s.querySelector('.tabs');
      copy.setAttribute('aria-hidden', 'true');
      if (!nav) copy.classList.add('corner');
      (nav || s).append(copy);
    });
  };
  setup();
  const ready = () => {
    // Below 435px reveal.js changes to a scroll view, which breaks a fixed 1280x720 layout on an upright phone.
    // That view puts each slide in a wrapper, so `setup` can find no slides before the view is off.
    Reveal.configure({ scrollActivationWidth: 0 });
    const late = !slides.length;
    if (late) setup();
    Reveal.sync();
    Reveal.layout();
    if (late && start) Reveal.slide(start);
    window.updateSlides?.();  // Verso's code color script; it can run before this file
  };
  if (/print-pdf/.test(location.search)) document.querySelectorAll('svg.scene').forEach(v => play(v, Number(v.dataset.print ?? v.querySelectorAll('.tick').length)));
  else { playAll(); ['slidechanged', 'fragmentshown', 'fragmenthidden'].forEach(e => Reveal.on(e, playAll)); }
  Reveal.isReady() ? ready() : Reveal.on('ready', ready);
});
