/* Gesture and number motion with no dependencies. See motion.css. */
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

/** Roll digits to a new value. The element keeps one readable text for screen readers. */
export function rollNumber(el, value) {
  const next = String(value), prev = el.dataset.value ?? next;
  el.dataset.value = next;
  el.classList.add('roll');
  el.setAttribute('role', 'text');
  el.setAttribute('aria-label', next);
  el.replaceChildren(...[...next].map((ch, i) => {
    const old = prev[prev.length - next.length + i] ?? ' ';
    const cell = document.createElement('span'), reel = document.createElement('span');
    cell.ariaHidden = 'true';
    reel.style.setProperty('--i', i);
    if (old === ch || calm()) reel.textContent = ch;
    else {
      reel.textContent = old + '\n' + ch;
      requestAnimationFrame(() => requestAnimationFrame(() => { reel.style.transform = 'translateY(-1.2em)'; }));
    }
    cell.append(reel);
    return cell;
  }));
}

/** The list follows at 35% of the finger. Past `threshold` list pixels, release refreshes. */
export function pullToRefresh(scroller, onRefresh, { resist = .35, threshold = 56 } = {}) {
  let start = null, pull = 0, busy = false;
  const move = (y, ms) => { scroller.style.transition = ms ? `transform ${ms}ms cubic-bezier(.22,1,.36,1)` : 'none'; scroller.style.transform = y ? `translateY(${y}px)` : ''; };
  scroller.style.overscrollBehaviorY = 'contain';
  scroller.addEventListener('touchstart', e => { start = !busy && scroller.scrollTop <= 0 ? e.touches[0].clientY : null; pull = 0; }, { passive: true });
  scroller.addEventListener('touchmove', e => {
    if (start === null) return;
    const before = pull;
    pull = Math.max(0, e.touches[0].clientY - start) * resist;
    if (pull) { e.preventDefault(); move(pull, 0); }
    if (before < threshold && pull >= threshold) navigator.vibrate?.(8); // one tick when armed
  }, { passive: false });
  const end = async () => {
    if (start === null) return;
    start = null;
    if (pull < threshold) return move(0, 260);
    busy = true; move(threshold, 180);
    try { await onRefresh(); } finally { busy = false; move(0, 260); }
  };
  scroller.addEventListener('touchend', end);
  scroller.addEventListener('touchcancel', end);
}

/** Drag rows to reorder; the lifted row grows 5% and neighbours slide. Alt+Up/Down does the same by keyboard. */
export function reorder(list, onChange = () => {}) {
  list.classList.add('reorder');
  const slide = change => {
    const tops = new Map([...list.children].map(r => [r, r.getBoundingClientRect().top]));
    change();
    if (calm()) return;
    for (const [row, top] of tops) {
      const d = top - row.getBoundingClientRect().top;
      if (!d || row.classList.contains('lifted')) continue;
      row.style.transition = 'none'; row.style.transform = `translateY(${d}px)`;
      row.getBoundingClientRect(); // commit the start position
      row.style.transition = ''; row.style.transform = '';
    }
  };
  list.addEventListener('pointerdown', e => {
    const row = [...list.children].find(r => r.contains(e.target));
    if (!row || e.button || e.target.closest('button,a,input')) return;
    let y0 = e.clientY;
    row.setPointerCapture(e.pointerId);
    row.classList.add('lifted');
    const scale = calm() ? '' : ' scale(1.05)';
    row.style.transform = scale;
    const onMove = ev => {
      row.style.transform = `translateY(${ev.clientY - y0}px)${scale}`;
      const mid = row.getBoundingClientRect().top + row.offsetHeight / 2;
      const swap = (other, before) => { const t = row.offsetTop; slide(() => (before ? other.before(row) : other.after(row))); y0 += row.offsetTop - t; row.style.transform = `translateY(${ev.clientY - y0}px)${scale}`; };
      const { previousElementSibling: p, nextElementSibling: n } = row;
      const centre = r => r.getBoundingClientRect().top + r.offsetHeight / 2;
      if (p && mid < centre(p)) swap(p, true); else if (n && mid > centre(n)) swap(n, false);
    };
    const done = () => { row.removeEventListener('pointermove', onMove); row.classList.remove('lifted'); row.style.transform = ''; onChange([...list.children]); };
    row.addEventListener('pointermove', onMove);
    row.addEventListener('lostpointercapture', done, { once: true });
  });
  list.addEventListener('keydown', e => {
    const row = [...list.children].find(r => r.contains(e.target));
    const other = e.altKey && row && (e.key === 'ArrowUp' ? row.previousElementSibling : e.key === 'ArrowDown' ? row.nextElementSibling : null);
    if (!other) return;
    e.preventDefault();
    slide(() => (e.key === 'ArrowUp' ? other.before(row) : other.after(row)));
    e.target.focus(); onChange([...list.children]);
  });
}
