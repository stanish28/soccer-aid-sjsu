// Launch-video engine: builds a paused GSAP timeline from a list of scenes and exposes
// window.seek(t) / window.DURATION / window.ready for scripts/render.js.
//
//   LaunchVideo({
//     scenes: { hook: [0, 4.4], features: [4.6, 10], ... },  // [start, end] seconds per <section id>
//     endAt: 60,              // when the accent-colour end card takes over (wipe starts 0.7s before)
//     tail: 4.7,              // seconds the end card stays up
//     build({ tl, at, cnt, E }) { ... },   // extra per-scene animation; at('hook', 1.2) = 1.2s into 'hook'
//     states(t, at) { ... },  // class toggles driven by time (checkmarks, switches), so seeking works in any order
//   });
(function () {
  window.LaunchVideo = function ({ scenes, endAt, tail = 4.7, build, states }) {
    const tl = gsap.timeline({ paused: true });
    const E = 'power3.out';
    const at = (id, dt = 0) => scenes[id][0] + dt;
    const cnt = (from, to, start, dur, fn) =>
      tl.to({}, { duration: dur, ease: 'none', onUpdate() { fn(from + (to - from) * this.progress()); } }, start);

    // every scene: fade in, kicker + headline lines slide up, fade out before the next one
    for (const [id, [a, b]] of Object.entries(scenes)) {
      const q = s => `#${id} ${s}`;
      tl.set('#' + id, { opacity: 1 }, a);
      if (document.querySelector(q('.kick, .num'))) tl.from(q('.kick, .num'), { opacity: 0, y: 14, duration: .4, ease: E }, a);
      if (document.querySelector(q('.hl .ln>span'))) tl.from(q('.hl .ln>span'), { yPercent: 110, duration: .55, stagger: .1, ease: E }, a + .05);
      tl.to('#' + id, { opacity: 0, y: -50, duration: .35, ease: 'power2.in' }, b - .35)
        .set('#' + id, { y: 0 }, b + .01);
    }
    if (document.querySelector('#toplogo')) tl.from('#toplogo', { y: -30, opacity: 0, duration: .5, ease: E }, 0);

    if (build) build({ tl, at, cnt, E });

    // end card: accent circle wipe, then brand + headline + pills
    tl.set('#wipe', { opacity: 1 }, endAt - .7)
      .to('#wipe', { width: 3200, height: 3200, margin: -1600, duration: .7, ease: 'power3.in' }, endAt - .7)
      .set('#toplogo', { opacity: 0 }, endAt)
      .set('#end', { opacity: 1 }, endAt)
      .from('#end > *:not(.foot):not(.pills)', { y: 40, opacity: 0, duration: .5, stagger: .15, ease: E }, endAt)
      .from('#end .pills span', { y: 20, opacity: 0, duration: .3, stagger: .07, ease: E }, endAt + .4)
      .from('#end .foot', { opacity: 0, duration: .4 }, endAt + .9)
      .fromTo('#prog', { width: 0 }, { width: 1080, duration: endAt - .7, ease: 'none' }, 0)
      .set('#prog', { opacity: 0 }, endAt - .7)
      .to({}, { duration: .01 }, endAt + tail);

    const DUR = endAt + tail;
    window.DURATION = DUR;
    window.seek = t => { tl.seek(t, false); if (states) states(t, at); };
    window.ready = document.fonts.ready.then(() =>
      Promise.all([...document.images].map(i => i.decode().catch(() => {}))));
    // open the file in a browser to preview; render.js adds ?render so it stays paused
    if (!location.search.includes('render')) {
      tl.play();
      if (states) gsap.ticker.add(() => states(tl.time(), at));
    }
    return tl;
  };
})();
