(() => {
  'use strict';

  /* ---------- Exact v21 Reach Key & Battle Travel Table ---------- */
  const REACH_SPECS = {
    90: { dots: 1, winPull: 41.8, keyText: 'Center lugs down · Flush toward palm · 41.8 mm win pull', profile: 'Long reach' },
    85: { dots: 2, winPull: 36.8, keyText: 'Center lugs down · Flush toward centre · 36.8 mm win pull', profile: 'Standard reach' },
    80: { dots: 3, winPull: 31.8, keyText: 'Outer lugs down · Flush toward palm · 31.8 mm win pull', profile: 'Compact reach' },
    75: { dots: 4, winPull: 26.8, keyText: 'Outer lugs down · Flush toward centre · 26.8 mm win pull', profile: 'Junior / small hand' }
  };

  let reachA = 85;
  let reachB = 85;
  let sledMm = 0;

  const slider = document.getElementById('sled-slider');
  const sledEl = document.getElementById('arena-sled');
  const statusEl = document.getElementById('arena-status');
  const travelEl = document.getElementById('arena-travel');
  const verdictEl = document.getElementById('arena-verdict');
  const labelA = document.getElementById('reach-a-label');
  const labelB = document.getElementById('reach-b-label');
  const noteA = document.getElementById('key-a-note');
  const noteB = document.getElementById('key-b-note');

  function updateEqualizer() {
    const specA = REACH_SPECS[reachA];
    const specB = REACH_SPECS[reachB];
    const maxA = specA.winPull;
    const maxB = specB.winPull;
    const total = (maxA + maxB).toFixed(1);

    if (labelA) labelA.textContent = `${reachA} mm · ${specA.dots} ${specA.dots === 1 ? 'dot' : 'dots'}`;
    if (labelB) labelB.textContent = `${reachB} mm · ${specB.dots} ${specB.dots === 1 ? 'dot' : 'dots'}`;
    if (noteA) noteA.textContent = specA.keyText;
    if (noteB) noteB.textContent = specB.keyText;
    if (travelEl) travelEl.textContent = `Battle travel: ${total} mm`;

    if (slider) {
      slider.min = String(-maxA);
      slider.max = String(maxB);
      sledMm = Math.max(-maxA, Math.min(maxB, sledMm));
      slider.value = String(Number(sledMm.toFixed(1)));
    }

    if (verdictEl) {
      if (reachA === reachB) {
        verdictEl.textContent = `Even match at ${reachA} mm each. Both players pull ${maxA.toFixed(1)} mm to hit the mechanical win stop.`;
      } else {
        const diff = Math.abs(reachA - reachB);
        const shorter = reachA < reachB ? 'Orange' : 'Cobalt';
        const shorterMm = Math.min(reachA, reachB);
        const longerMm = Math.max(reachA, reachB);
        verdictEl.textContent = `Equalized ${diff} mm handicap: ${shorter} locks at ${shorterMm} mm against ${longerMm} mm, balancing smaller hands against bigger grip reach.`;
      }
    }

    renderSled(maxA, maxB);
  }

  function renderSled(maxA, maxB) {
    if (!sledEl || !statusEl) return;
    const maxHalf = Math.max(maxA, maxB);
    const pct = (sledMm / maxHalf) * 62;
    sledEl.style.transform = `translateX(${pct.toFixed(2)}%)`;

    if (sledMm <= -maxA + 0.4) {
      statusEl.textContent = `CLACK! Orange wins at ${maxA.toFixed(1)} mm`;
    } else if (sledMm >= maxB - 0.4) {
      statusEl.textContent = `CLACK! Cobalt wins at ${maxB.toFixed(1)} mm`;
    } else if (Math.abs(sledMm) < 0.8) {
      statusEl.textContent = 'Ready to pull';
    } else if (sledMm < 0) {
      statusEl.textContent = `Orange leads by ${Math.abs(sledMm).toFixed(1)} mm`;
    } else {
      statusEl.textContent = `Cobalt leads by ${sledMm.toFixed(1)} mm`;
    }
  }

  document.querySelectorAll('.reach-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const player = btn.dataset.player;
      const val = Number(btn.dataset.reach);
      if (player === 'a') reachA = val;
      if (player === 'b') reachB = val;

      document.querySelectorAll(`.reach-btn[data-player="${player}"]`).forEach((b) => {
        b.setAttribute('aria-pressed', String(Number(b.dataset.reach) === val));
      });
      sledMm = 0;
      updateEqualizer();
    });
  });

  if (slider) {
    slider.addEventListener('input', () => {
      sledMm = Number(slider.value);
      renderSled(REACH_SPECS[reachA].winPull, REACH_SPECS[reachB].winPull);
    });
  }

  const pullABtn = document.getElementById('pull-a');
  const pullBBtn = document.getElementById('pull-b');
  const resetBtn = document.getElementById('pull-reset');

  if (pullABtn) {
    pullABtn.addEventListener('click', () => {
      const maxA = REACH_SPECS[reachA].winPull;
      sledMm = Math.max(-maxA, sledMm - Math.max(8, maxA * 0.36));
      updateEqualizer();
    });
  }
  if (pullBBtn) {
    pullBBtn.addEventListener('click', () => {
      const maxB = REACH_SPECS[reachB].winPull;
      sledMm = Math.min(maxB, sledMm + Math.max(8, maxB * 0.36));
      updateEqualizer();
    });
  }
  if (resetBtn) {
    resetBtn.addEventListener('click', () => {
      sledMm = 0;
      updateEqualizer();
    });
  }

  updateEqualizer();

  /* ---------- Gameplay Video Play / Pause Control ---------- */
  const video = document.getElementById('gameplay-video');
  const videoToggle = document.getElementById('video-toggle');
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (video && reducedMotion) {
    video.pause();
    if (videoToggle) {
      videoToggle.textContent = 'Play clip';
      videoToggle.setAttribute('aria-pressed', 'true');
    }
  }

  if (video && videoToggle) {
    videoToggle.addEventListener('click', () => {
      if (video.paused) {
        video.play().catch(() => {});
        videoToggle.textContent = 'Pause clip';
        videoToggle.setAttribute('aria-pressed', 'false');
      } else {
        video.pause();
        videoToggle.textContent = 'Play clip';
        videoToggle.setAttribute('aria-pressed', 'true');
      }
    });
  }

  /* Pause off-screen or hidden-tab video to save battery */
  if (video && 'IntersectionObserver' in window) {
    const vio = new IntersectionObserver((entries) => {
      for (const e of entries) {
        if (!e.isIntersecting && !video.paused) {
          video.pause();
        } else if (e.isIntersecting && !reducedMotion && videoToggle && videoToggle.getAttribute('aria-pressed') === 'false') {
          video.play().catch(() => {});
        }
      }
    }, { threshold: 0.15 });
    vio.observe(video);
  }

  /* ---------- Scroll-Triggered Section Entrances (once) ---------- */
  const reveals = document.querySelectorAll('[data-reveal]');
  if ('IntersectionObserver' in window && !reducedMotion) {
    const io = new IntersectionObserver((entries) => {
      for (const e of entries) {
        if (e.isIntersecting) {
          e.target.classList.add('is-in');
          io.unobserve(e.target);
        }
      }
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    reveals.forEach((el) => io.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add('is-in'));
  }
})();
