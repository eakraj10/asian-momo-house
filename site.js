// Asian Momo House: site behaviour (no dependencies).

// Analytics: sends GA4 events when GA4_ID is set in src/build.py; otherwise pushes to dataLayer if present.
function track(name, params = {}) {
  const data = { page_path: location.pathname, ...params };
  if (typeof window.gtag === 'function') window.gtag('event', name, data);
  else if (Array.isArray(window.dataLayer)) window.dataLayer.push({ event: name, ...data });
}
document.addEventListener('click', e => {
  const el = e.target.closest('[data-event], a[href^="tel:"]');
  if (!el) return;
  track(el.dataset.event || 'phone_call', { link_text: el.textContent.trim().slice(0, 80), link_url: el.href || '' });
});

// Order dialog
const dialog = document.getElementById('order-dialog');
let lastTrigger = null;
document.querySelectorAll('[data-order]').forEach(btn => btn.addEventListener('click', () => {
  lastTrigger = btn;
  dialog.showModal();
  track('order_online_click');
}));
dialog.querySelector('[data-close]').addEventListener('click', () => dialog.close());
dialog.addEventListener('click', e => {
  const r = dialog.getBoundingClientRect();
  if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close();
});
dialog.addEventListener('close', () => lastTrigger?.focus());

// Open/closed status and today's hours (Tue–Sun 10:30–22:00, closed Monday, Pacific time)
const parts = new Intl.DateTimeFormat('en-US', { timeZone: 'America/Los_Angeles', weekday: 'short', hour: 'numeric', minute: 'numeric', hourCycle: 'h23' }).formatToParts(new Date());
const get = type => parts.find(p => p.type === type).value;
const day = get('weekday'), mins = +get('hour') * 60 + +get('minute');
const status = document.querySelector('[data-status]');
if (status) {
  const open = day !== 'Mon' && mins >= 630 && mins < 1320;
  let text;
  if (open) text = 'Open now · 10:30 AM–10 PM today';
  else if (day === 'Mon') text = 'Closed today (Monday) · Opens Tuesday 10:30 AM';
  else if (mins < 630) text = 'Closed now · Opens today at 10:30 AM';
  else text = day === 'Sun' ? 'Closed now · Opens Tuesday 10:30 AM' : 'Closed now · Opens tomorrow 10:30 AM';
  status.classList.toggle('is-open', open);
  status.querySelector('[data-status-text]').textContent = text;
}
document.querySelectorAll('[data-hours] tr[data-day="' + day + '"]').forEach(tr => tr.classList.add('today'));

// Menu: highlight the current section tab
const tabs = document.querySelectorAll('.menu-tabs a');
if (tabs.length && 'IntersectionObserver' in window) {
  const byId = Object.fromEntries([...tabs].map(a => [a.hash.slice(1), a]));
  const io = new IntersectionObserver(entries => entries.forEach(en => {
    if (!en.isIntersecting) return;
    tabs.forEach(a => a.classList.remove('is-active'));
    const tab = byId[en.target.id];
    if (tab) { tab.classList.add('is-active'); tab.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }
  }), { rootMargin: '-140px 0px -65% 0px' });
  document.querySelectorAll('[data-section]').forEach(s => io.observe(s));
}

// Menu: search and vegetarian filter (?veg=1). All dishes stay in the HTML for search engines.
const search = document.getElementById('menu-search');
if (search) {
  const vegOnly = new URLSearchParams(location.search).get('veg') === '1';
  const sections = document.querySelectorAll('[data-section]');
  const none = document.querySelector('[data-no-results]');
  if (vegOnly) search.placeholder = 'Showing vegetarian dishes · search…';
  const apply = () => {
    const q = search.value.trim().toLowerCase();
    let shown = 0;
    sections.forEach(sec => {
      let n = 0;
      sec.querySelectorAll('.mi').forEach(mi => {
        const ok = (!q || mi.textContent.toLowerCase().includes(q)) && (!vegOnly || mi.dataset.veg === '1');
        mi.hidden = !ok; if (ok) n++;
      });
      sec.hidden = n === 0; shown += n;
    });
    none.hidden = shown > 0;
  };
  let t;
  search.addEventListener('input', () => { apply(); clearTimeout(t); t = setTimeout(() => search.value && track('menu_search', { search_term: search.value }), 800); });
  if (vegOnly) apply();
}

// Catering form: posts to the endpoint set in src/build.py (CATERING_ENDPOINT).
const form = document.querySelector('[data-catering-form]');
if (form) {
  const out = form.querySelector('[data-form-status]');
  form.addEventListener('submit', async e => {
    e.preventDefault();
    out.className = 'form-status';
    if (!form.checkValidity()) { form.reportValidity(); return; }
    const endpoint = form.dataset.endpoint;
    if (!endpoint) {
      out.textContent = 'Online requests are not connected yet. Please call (408) 900-8359 to book catering.';
      out.classList.add('err');
      return;
    }
    const btn = form.querySelector('button[type=submit]');
    btn.disabled = true; out.textContent = 'Sending…';
    try {
      const res = await fetch(endpoint, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || String(data.success) === 'false') throw new Error(data.message || res.status);
      form.reset();
      out.textContent = 'Thank you! We received your request and will contact you soon.';
      out.classList.add('ok');
      track('catering_inquiry');
    } catch {
      out.textContent = 'Sorry, that didn’t send. Please call (408) 900-8359 or email asianmomohouse@gmail.com.';
      out.classList.add('err');
    } finally { btn.disabled = false; }
  });
}
