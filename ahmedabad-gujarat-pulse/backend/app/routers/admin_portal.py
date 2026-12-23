from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["Admin Portal"])

PULSE_ADMIN_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Ahmedabad &amp; Gujarat Pulse — Admin Newsroom Console</title>
  <style>
    :root {
      color-scheme: dark;
      --bg: #0f1014; --surface: #171921; --border: #2a2d3a;
      --ink: #f4f4f6; --muted: #9ca3af; --red: #dc2626; --ok: #22c55e; --accent: #ffffff;
    }
    * { box-sizing: border-box; font-family: Inter, system-ui, -apple-system, sans-serif; }
    body { margin: 0; background: var(--bg); color: var(--ink); }
    header { display:flex; justify-content:space-between; align-items:center; padding: 1rem 2rem; border-bottom: 2px solid var(--red); background: var(--surface); }
    h1 { font-size: 1rem; letter-spacing: 0.1em; text-transform: uppercase; margin: 0; }
    main { max-width: 1220px; margin: 2rem auto; padding: 0 1.25rem; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 1.5rem; margin-bottom: 1.5rem; }
    .login-box { max-width: 420px; margin: 4.5rem auto; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(165px, 1fr)); gap: 1rem; margin-bottom: 1.5rem; }
    .stat { background: var(--bg); border: 1px solid var(--border); border-radius: 6px; padding: 1rem; }
    .stat span { font-size: 0.72rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.08em; }
    .stat strong { display:block; font-size: 1.55rem; margin-top: 0.35rem; }
    label { display:block; font-size: 0.72rem; color: var(--muted); margin-bottom: 0.35rem; text-transform: uppercase; letter-spacing: 0.06em; }
    input, select, textarea { width: 100%; padding: 0.6rem 0.75rem; background: var(--bg); border: 1px solid var(--border); border-radius: 6px; color: var(--ink); font-size: 0.875rem; }
    select { background-color: #0f1014; color: #f4f4f6; cursor: pointer; }
    select option { background-color: #171921; color: #f4f4f6; }
    .form-grid { display:grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 1rem; }
    .btn { padding: 0.6rem 1rem; border-radius: 6px; border: 1px solid var(--border); background: var(--accent); color: #000; font-weight: 600; cursor: pointer; font-size: 0.8125rem; }
    .btn-red { background: var(--red); color: #fff; border-color: var(--red); }
    .btn-ghost { background: transparent; color: var(--ink); }
    .btn-sm { padding: 0.35rem 0.65rem; font-size: 0.75rem; }
    table { width: 100%; border-collapse: collapse; font-size: 0.84rem; }
    th, td { text-align: left; padding: 0.7rem 0.5rem; border-bottom: 1px solid var(--border); vertical-align: middle; }
    th { color: var(--muted); font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.06em; }
    .tabs { display:flex; gap:0.5rem; margin-bottom:1.25rem; flex-wrap:wrap; }
    .tab { padding: 0.5rem 1rem; border-radius: 6px; border: 1px solid var(--border); background: var(--surface); color: var(--muted); cursor: pointer; }
    .tab.active { background: var(--red); color: #fff; border-color: var(--red); font-weight: 600; }
    .msg { padding: 0.75rem 1rem; border-radius: 6px; margin-bottom: 1rem; font-size: 0.85rem; display:none; }
    .msg.ok { display:block; background: rgba(34,197,94,0.12); border: 1px solid var(--ok); color: var(--ok); }
    .msg.err { display:block; background: rgba(239,68,68,0.12); border: 1px solid var(--red); color: #fca5a5; }
  </style>
</head>
<body>
  <header>
    <h1>Ahmedabad &amp; Gujarat Pulse &bull; Admin Newsroom</h1>
    <div id="userBar" style="display:none; align-items:center; gap:0.75rem;">
      <span id="adminIdentity" style="font-size:0.8rem; color:var(--muted);"></span>
      <button class="btn btn-ghost btn-sm" onclick="logout()">Sign Out</button>
    </div>
  </header>

  <main>
    <div id="loginCard" class="card login-box">
      <h2 style="margin-top:0;">Admin Sign In</h2>
      <p style="font-size:0.82rem; color:var(--muted);">Restricted to authorized Super Admin / Admin / Editor / Content Manager roles.</p>
      <div id="loginMsg" class="msg"></div>
      <form onsubmit="handleLogin(event)">
        <div style="margin-bottom:0.9rem;">
          <label>Admin Email</label>
          <input id="loginEmail" type="email" required placeholder="admin@ahmedabadpulse.in" />
        </div>
        <div style="margin-bottom:1.1rem;">
          <label>Password</label>
          <input id="loginPassword" type="password" required placeholder="••••••••" />
        </div>
        <button class="btn btn-red" style="width:100%;" type="submit">Sign In to Newsroom Admin</button>
      </form>
    </div>

    <div id="dashboard" style="display:none;">
      <div id="globalMsg" class="msg"></div>
      <div class="grid" id="statsGrid"></div>

      <div class="tabs">
        <button class="tab active" onclick="switchTab('addArticle', this)">+ Add Article &amp; Paragraphs</button>
        <button class="tab" onclick="switchTab('articles', this)">Manage Articles</button>
        <button class="tab" onclick="switchTab('ads', this)">+ Advertisements</button>
        <button class="tab" onclick="switchTab('events', this)">+ Events</button>
        <button class="tab" onclick="switchTab('businesses', this)">+ Cafés &amp; Businesses</button>
        <button class="tab" onclick="switchTab('categories', this)">+ Categories</button>
      </div>

      <section id="tab-addArticle" class="card">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:1rem; flex-wrap:wrap; margin-bottom:0.75rem;">
          <h3 style="margin:0;">Publish / Create Multilingual Article</h3>
          <button type="button" class="btn btn-ghost btn-sm" onclick="loadLookups()">Reload Categories &amp; Cities</button>
        </div>
        <form id="articleForm" onsubmit="createArticle(event)">
          <div class="form-grid">
            <div><label>Headline (English)</label><input id="aTitle" required placeholder="AMC Opens New Riverfront Promenade..." /></div>
            <div><label>Category</label><select id="aCategory" required><option value="">Loading categories...</option></select></div>
            <div><label>City / Bureau</label><select id="aLocation" required><option value="">Loading cities...</option></select></div>
            <div><label>Primary Language</label>
              <select id="aLang"><option value="en">English (en)</option><option value="gu">Gujarati (gu)</option><option value="hinglish">Hinglish</option></select>
            </div>
            <div><label>Status</label>
              <select id="aStatus"><option value="Published">Published</option><option value="Draft">Draft</option><option value="Pending Review">Pending Review</option></select>
            </div>
            <div><label>Sub-Topic (optional)</label><input id="aSubTopic" placeholder="civic / infrastructure / cafes" /></div>
            <div><label>Tags (comma-separated)</label><input id="aTags" placeholder="AMC, Ahmedabad, Transit" /></div>
            <div><label>Reading Time (mins)</label><input id="aReadTime" type="number" min="1" value="4" /></div>
            <div><label>Featured Image URL</label><input id="aImageUrl" placeholder="https://..." /></div>
            <div><label>Or Upload Image</label><input id="aImageFile" type="file" accept="image/*" /></div>
          </div>
          <div style="margin-top:1rem;">
            <label>Short Summary (English)</label>
            <textarea id="aSummary" rows="2" required placeholder="Concise lead summary shown on cards and hero..."></textarea>
          </div>
          <div style="margin-top:1rem;">
            <label>Article Paragraphs (separate paragraphs with a blank line)</label>
            <textarea id="aContent" rows="6" required placeholder="Paragraph 1...&#10;&#10;Paragraph 2...&#10;&#10;Paragraph 3..."></textarea>
          </div>
          <div class="form-grid" style="margin-top:1rem;">
            <div>
              <label>Gujarati Headline (optional)</label>
              <input id="aTitleGu" placeholder="ગુજરાતી શીર્ષક..." />
            </div>
            <div>
              <label>Gujarati Summary (optional)</label>
              <input id="aSummaryGu" placeholder="ટૂંકો સારાંશ..." />
            </div>
            <div>
              <label>Hinglish Headline (optional)</label>
              <input id="aTitleHi" placeholder="Hinglish headline..." />
            </div>
            <div>
              <label>Hinglish Summary (optional)</label>
              <input id="aSummaryHi" placeholder="Hinglish summary..." />
            </div>
          </div>
          <div style="display:flex; gap:1.5rem; margin:1rem 0; flex-wrap:wrap; font-size:0.85rem;">
            <label style="display:flex; gap:0.4rem; align-items:center;"><input style="width:auto;" type="checkbox" id="aBreaking" /> Breaking News Ticker</label>
            <label style="display:flex; gap:0.4rem; align-items:center;"><input style="width:auto;" type="checkbox" id="aFeatured" /> Featured Hero Story</label>
          </div>
          <button class="btn btn-red" id="createArticleBtn" type="submit">Publish / Save Article</button>
        </form>
      </section>

      <section id="tab-articles" class="card" style="display:none;">
        <h3 style="margin-top:0;">All Articles</h3>
        <div style="overflow-x:auto;">
          <table>
            <thead><tr><th>Title</th><th>Category</th><th>City</th><th>Status</th><th>Flags</th><th>Actions</th></tr></thead>
            <tbody id="articlesBody"></tbody>
          </table>
        </div>
      </section>

      <section id="tab-ads" class="card" style="display:none;">
        <h3 style="margin-top:0;">Manage Advertisements</h3>
        <form id="adForm" onsubmit="createAd(event)" class="form-grid" style="margin-bottom:1.5rem;">
          <div><label>Ad Title</label><input id="adTitle" required placeholder="Navratri Cultural Showcase" /></div>
          <div><label>Advertiser Name</label><input id="adAdvertiser" required placeholder="Gujarat Tourism" /></div>
          <div><label>Target URL</label><input id="adUrl" required placeholder="https://..." /></div>
          <div><label>Placement</label>
            <select id="adPlacement"><option value="sidebar">Sidebar</option><option value="banner">Header Banner</option><option value="inline">Inline Feed</option></select>
          </div>
          <div><label>Image URL</label><input id="adImageUrl" placeholder="https://..." /></div>
          <div><label>Or Upload Ad Image</label><input id="adImageFile" type="file" accept="image/*" /></div>
          <div><label>Start Date</label><input id="adStart" type="date" required /></div>
          <div><label>End Date</label><input id="adEnd" type="date" required /></div>
          <div style="align-self:end;"><button class="btn btn-red" type="submit">Create Advertisement</button></div>
        </form>
        <table><thead><tr><th>Title</th><th>Advertiser</th><th>Placement</th><th>Dates</th><th>Action</th></tr></thead><tbody id="adsBody"></tbody></table>
      </section>

      <section id="tab-events" class="card" style="display:none;">
        <h3 style="margin-top:0;">Manage Events</h3>
        <form id="eventForm" onsubmit="createEvent(event)" style="margin-bottom:1.5rem;">
          <div class="form-grid">
            <div><label>Event Title</label><input id="eTitle" required placeholder="Ahmedabad Jazz & Acoustic Evening" /></div>
            <div><label>Event Type</label>
              <select id="eType"><option>Music</option><option>Cultural</option><option>Workshop</option><option>Exhibition</option><option>Community</option></select>
            </div>
            <div><label>City</label><select id="eLocation" required></select></div>
            <div><label>Venue</label><input id="eVenue" required placeholder="Sabarmati Riverfront Event Centre" /></div>
            <div><label>Event Date</label><input id="eDate" type="date" required /></div>
            <div><label>Event Time</label><input id="eTime" required placeholder="6:30 PM – 9:30 PM" /></div>
            <div><label>Entry / Price</label><input id="ePrice" value="Free Entry" /></div>
            <div><label>Image URL</label><input id="eImageUrl" placeholder="https://..." /></div>
            <div><label>Or Upload Event Poster</label><input id="eImageFile" type="file" accept="image/*" /></div>
          </div>
          <div style="margin-top:0.85rem;">
            <label>Description</label>
            <textarea id="eDesc" rows="2" required placeholder="Event highlights..."></textarea>
          </div>
          <button class="btn btn-red" style="margin-top:0.85rem;" type="submit">Add Event</button>
        </form>
        <table><thead><tr><th>Title</th><th>Type</th><th>City</th><th>Date</th><th>Action</th></tr></thead><tbody id="eventsBody"></tbody></table>
      </section>

      <section id="tab-businesses" class="card" style="display:none;">
        <h3 style="margin-top:0;">Manage Cafés, Startups &amp; Local Businesses</h3>
        <form id="bizForm" onsubmit="createBusiness(event)" style="margin-bottom:1.5rem;">
          <div class="form-grid">
            <div><label>Business Name</label><input id="bName" required placeholder="Kaffa & Courtyard" /></div>
            <div><label>Category</label>
              <select id="bCat"><option value="Cafe">Cafe</option><option value="Restaurant">Restaurant</option><option value="Startup">Startup</option><option value="Local Shop">Local Shop</option><option value="Service Provider">Service Provider</option></select>
            </div>
            <div><label>City</label><input id="bCity" value="Ahmedabad" required /></div>
            <div><label>Neighborhood</label><input id="bHood" placeholder="Sindhu Bhavan Road" /></div>
            <div><label>Specialty</label><input id="bSpec" placeholder="Pour-Over Coffee & Artisanal Bakes" /></div>
            <div><label>Price for Two</label><input id="bPrice" placeholder="₹700" /></div>
            <div><label>Image URL</label><input id="bImageUrl" placeholder="https://..." /></div>
            <div><label>Or Upload Image</label><input id="bImageFile" type="file" accept="image/*" /></div>
          </div>
          <div style="margin-top:0.85rem;">
            <label>Description</label>
            <textarea id="bDesc" rows="2" required placeholder="Details..."></textarea>
          </div>
          <button class="btn btn-red" style="margin-top:0.85rem;" type="submit">Add Business</button>
        </form>
        <table><thead><tr><th>Name</th><th>Category</th><th>City</th><th>Neighborhood</th><th>Action</th></tr></thead><tbody id="bizBody"></tbody></table>
      </section>

      <section id="tab-categories" class="card" style="display:none;">
        <h3 style="margin-top:0;">Categories</h3>
        <form onsubmit="createCategory(event)" class="form-grid" style="margin-bottom:1.25rem;">
          <div><label>Category Name</label><input id="cName" required placeholder="Heritage & Culture" /></div>
          <div><label>Description</label><input id="cDesc" placeholder="Description..." /></div>
          <div style="align-self:end;"><button class="btn btn-red" type="submit">Add Category</button></div>
        </form>
        <table><thead><tr><th>Name</th><th>Slug</th><th>Status</th></tr></thead><tbody id="catsBody"></tbody></table>
      </section>
    </div>
  </main>

  <script>
    const API = '/api/v1';
    const TOKEN_KEY = 'agp_admin_token';
    const EMAIL_KEY = 'agp_admin_email';
    const ALLOWED_ROLES = ['Super Admin', 'Admin', 'Editor', 'Content Manager', 'Journalist'];

    function token() { return localStorage.getItem(TOKEN_KEY); }
    function notify(text, isErr = false) {
      const el = document.getElementById('globalMsg');
      el.className = 'msg ' + (isErr ? 'err' : 'ok');
      el.textContent = text;
      el.style.display = 'block';
      setTimeout(() => { el.style.display = 'none'; }, 4500);
    }

    async function apiFetch(path, opts = {}) {
      const headers = opts.headers || {};
      if (token()) headers['Authorization'] = 'Bearer ' + token();
      if (!(opts.body instanceof FormData) && !headers['Content-Type']) {
        headers['Content-Type'] = 'application/json';
      }
      const res = await fetch(API + path, { ...opts, headers });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        const err = new Error(data.detail || 'Request failed (' + res.status + ')');
        err.status = res.status;
        throw err;
      }
      return data;
    }

    function escapeHtml(val) {
      return String(val ?? '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
    }

    async function uploadOptional(fileInputId, fallbackUrlId, folder) {
      const input = document.getElementById(fileInputId);
      if (input && input.files && input.files.length > 0) {
        const fd = new FormData();
        fd.append('file', input.files[0]);
        fd.append('folder', folder);
        const up = await apiFetch('/media/upload', { method: 'POST', body: fd });
        return up.url;
      }
      return document.getElementById(fallbackUrlId).value.trim();
    }

    async function handleLogin(e) {
      e.preventDefault();
      const msg = document.getElementById('loginMsg');
      msg.className = 'msg';
      try {
        const email = document.getElementById('loginEmail').value;
        const password = document.getElementById('loginPassword').value;
        const data = await apiFetch('/auth/login', {
          method: 'POST',
          body: JSON.stringify({ email, password })
        });
        if (!ALLOWED_ROLES.includes(data.user?.role)) {
          throw new Error('Access denied: Reader accounts cannot access Admin Newsroom.');
        }
        localStorage.setItem(TOKEN_KEY, data.access_token);
        localStorage.setItem(EMAIL_KEY, data.user.email + ' (' + data.user.role + ')');
        showDashboard();
      } catch (err) {
        msg.className = 'msg err';
        msg.textContent = err.message;
      }
    }

    function logout(message = '') {
      localStorage.removeItem(TOKEN_KEY);
      localStorage.removeItem(EMAIL_KEY);
      document.getElementById('dashboard').style.display = 'none';
      document.getElementById('userBar').style.display = 'none';
      document.getElementById('loginCard').style.display = 'block';
      const msg = document.getElementById('loginMsg');
      if (message) {
        msg.className = 'msg err';
        msg.textContent = message;
      } else {
        msg.className = 'msg';
        msg.textContent = '';
      }
    }

    function switchTab(name, btn) {
      document.querySelectorAll('[id^="tab-"]').forEach(el => el.style.display = 'none');
      document.querySelectorAll('.tab').forEach(el => el.classList.remove('active'));
      document.getElementById('tab-' + name).style.display = 'block';
      btn.classList.add('active');
    }

    async function loadLookups() {
      const [catsRes, locsRes] = await Promise.allSettled([
        apiFetch('/categories'),
        apiFetch('/locations/cities'),
      ]);
      const aCat = document.getElementById('aCategory');
      const aLoc = document.getElementById('aLocation');
      const eLoc = document.getElementById('eLocation');

      if (catsRes.status === 'fulfilled' && Array.isArray(catsRes.value) && catsRes.value.length) {
        const prevCat = aCat.value;
        aCat.innerHTML = catsRes.value.map(c => `<option value="${escapeHtml(c.id)}">${escapeHtml(c.name)}</option>`).join('');
        if (prevCat && [...aCat.options].some(o => o.value === prevCat)) aCat.value = prevCat;
        document.getElementById('catsBody').innerHTML = catsRes.value.map(c => `
          <tr><td>${escapeHtml(c.name)}</td><td>${escapeHtml(c.slug)}</td><td>${c.is_active ? 'Active' : 'Inactive'}</td></tr>
        `).join('');
      } else {
        aCat.innerHTML = '<option value="">Unable to load categories</option>';
        notify('Could not load categories: ' + (catsRes.reason?.message || 'Empty list'), true);
      }

      if (locsRes.status === 'fulfilled' && Array.isArray(locsRes.value) && locsRes.value.length) {
        const prevLoc = aLoc.value;
        const locOpts = locsRes.value.map(l => `<option value="${escapeHtml(l.id)}">${escapeHtml(l.city_name)}</option>`).join('');
        aLoc.innerHTML = locOpts;
        eLoc.innerHTML = locOpts;
        if (prevLoc && [...aLoc.options].some(o => o.value === prevLoc)) aLoc.value = prevLoc;
      } else {
        const fallback = '<option value="">Unable to load cities</option>';
        aLoc.innerHTML = fallback;
        eLoc.innerHTML = fallback;
        notify('Could not load cities: ' + (locsRes.reason?.message || 'Empty list'), true);
      }
    }

    async function showDashboard() {
      document.getElementById('loginCard').style.display = 'none';
      document.getElementById('dashboard').style.display = 'block';
      document.getElementById('userBar').style.display = 'flex';
      document.getElementById('adminIdentity').textContent = localStorage.getItem(EMAIL_KEY) || '';
      await loadLookups();
      await loadAll(false);
    }

    async function loadAll(reloadLookups = true) {
      if (reloadLookups) await loadLookups();
      const [statsRes, artsRes, adsRes, evtsRes, bizRes] = await Promise.allSettled([
        apiFetch('/admin/stats'),
        apiFetch('/admin/articles?page=1&page_size=100'),
        apiFetch('/advertisements'),
        apiFetch('/events'),
        apiFetch('/businesses'),
      ]);

      const authErr = [statsRes, artsRes].find(
        r => r.status === 'rejected' && (r.reason?.status === 401 || r.reason?.status === 403)
      );
      if (authErr) {
        logout(authErr.reason?.message || 'Session expired. Please sign in again.');
        return;
      }

      if (statsRes.status === 'fulfilled') {
        const stats = statsRes.value;
        document.getElementById('statsGrid').innerHTML = [
          ['Total Articles', stats.totalArticles],
          ['Published', stats.publishedArticles],
          ['Registered Users', stats.totalUsers],
          ['Events', stats.totalEvents],
          ['Businesses', stats.totalBusinesses],
          ['Article Views', stats.totalArticleViews],
        ].map(([k, v]) => `<div class="stat"><span>${k}</span><strong>${v}</strong></div>`).join('');
      } else {
        notify(statsRes.reason?.message || 'Failed to load dashboard stats', true);
      }

      if (artsRes.status === 'fulfilled') {
        const arts = artsRes.value;
        document.getElementById('articlesBody').innerHTML = (arts.items || []).map(a => `
          <tr>
            <td><strong>${escapeHtml(a.headline?.en || a.localizedHeadline)}</strong></td>
            <td>${escapeHtml(a.category)}</td>
            <td>${escapeHtml(a.city)}</td>
            <td>${escapeHtml(a.status)}</td>
            <td>${a.isBreaking ? 'Breaking ' : ''}${a.isFeaturedHero ? 'Featured' : ''}</td>
            <td style="white-space:nowrap;">
              ${a.status !== 'Published' ? `<button class="btn btn-sm" onclick="publishArticle('${escapeHtml(a.id)}')">Publish</button>` : `<button class="btn btn-ghost btn-sm" onclick="archiveArticle('${escapeHtml(a.id)}')">Archive</button>`}
              <button class="btn btn-red btn-sm" onclick="deleteArticle('${escapeHtml(a.id)}')">Delete</button>
            </td>
          </tr>
        `).join('');
      }

      if (adsRes.status === 'fulfilled') {
        document.getElementById('adsBody').innerHTML = adsRes.value.map(ad => `
          <tr>
            <td>${escapeHtml(ad.title)}</td><td>${escapeHtml(ad.advertiser_name)}</td><td>${escapeHtml(ad.placement)}</td><td>${escapeHtml(ad.start_date)} → ${escapeHtml(ad.end_date)}</td>
            <td><button class="btn btn-red btn-sm" onclick="deleteAd('${escapeHtml(ad.id)}')">Delete</button></td>
          </tr>
        `).join('');
      }

      if (evtsRes.status === 'fulfilled') {
        document.getElementById('eventsBody').innerHTML = evtsRes.value.map(ev => `
          <tr>
            <td>${escapeHtml(ev.title)}</td><td>${escapeHtml(ev.type)}</td><td>${escapeHtml(ev.city)}</td><td>${escapeHtml(ev.date)}</td>
            <td><button class="btn btn-red btn-sm" onclick="deleteEvent('${escapeHtml(ev.id)}')">Delete</button></td>
          </tr>
        `).join('');
      }

      if (bizRes.status === 'fulfilled') {
        document.getElementById('bizBody').innerHTML = bizRes.value.map(b => `
          <tr>
            <td>${escapeHtml(b.name)}</td><td>${escapeHtml(b.category)}</td><td>${escapeHtml(b.city)}</td><td>${escapeHtml(b.neighborhood)}</td>
            <td><button class="btn btn-red btn-sm" onclick="deleteBusiness('${escapeHtml(b.id)}')">Delete</button></td>
          </tr>
        `).join('');
      }
    }

    async function createArticle(e) {
      e.preventDefault();
      const btn = document.getElementById('createArticleBtn');
      btn.disabled = true; btn.textContent = 'Saving...';
      try {
        const imageUrl = await uploadOptional('aImageFile', 'aImageUrl', 'articles');
        const title = document.getElementById('aTitle').value.trim();
        const summary = document.getElementById('aSummary').value.trim();
        const rawBody = document.getElementById('aContent').value.trim();
        const paragraphs = rawBody.split(/\\n\\s*\\n|\\n/).map(p => p.trim()).filter(Boolean);
        const translations = {
          en: { title, short_description: summary, content_paragraphs: paragraphs }
        };
        const guTitle = document.getElementById('aTitleGu').value.trim();
        const guSum = document.getElementById('aSummaryGu').value.trim();
        if (guTitle) translations.gu = { title: guTitle, short_description: guSum || summary, content_paragraphs: paragraphs };
        const hiTitle = document.getElementById('aTitleHi').value.trim();
        const hiSum = document.getElementById('aSummaryHi').value.trim();
        if (hiTitle) translations.hinglish = { title: hiTitle, short_description: hiSum || summary, content_paragraphs: paragraphs };

        await apiFetch('/articles', {
          method: 'POST',
          body: JSON.stringify({
            title,
            short_description: summary,
            content: paragraphs.join('\\n\\n'),
            featured_image: imageUrl,
            category_id: document.getElementById('aCategory').value,
            location_id: document.getElementById('aLocation').value,
            sub_topic: document.getElementById('aSubTopic').value.trim(),
            reading_time: Number(document.getElementById('aReadTime').value || 4),
            language: document.getElementById('aLang').value,
            status: document.getElementById('aStatus').value,
            is_breaking: document.getElementById('aBreaking').checked,
            is_featured: document.getElementById('aFeatured').checked,
            tags: document.getElementById('aTags').value.split(',').map(t => t.trim()).filter(Boolean),
            translations,
          })
        });
        document.getElementById('articleForm').reset();
        notify('Article saved & published to database!');
        await loadAll();
      } catch (err) { notify(err.message, true); }
      finally { btn.disabled = false; btn.textContent = 'Publish / Save Article'; }
    }

    async function publishArticle(id) {
      await apiFetch('/articles/' + id + '/publish', { method: 'POST' });
      notify('Article published'); await loadAll();
    }
    async function archiveArticle(id) {
      await apiFetch('/articles/' + id + '/archive', { method: 'POST' });
      notify('Article archived'); await loadAll();
    }
    async function deleteArticle(id) {
      await apiFetch('/articles/' + id, { method: 'DELETE' });
      notify('Article deleted'); await loadAll();
    }

    async function createAd(e) {
      e.preventDefault();
      try {
        const image = await uploadOptional('adImageFile', 'adImageUrl', 'ads');
        await apiFetch('/advertisements', {
          method: 'POST',
          body: JSON.stringify({
            title: document.getElementById('adTitle').value.trim(),
            advertiser_name: document.getElementById('adAdvertiser').value.trim(),
            target_url: document.getElementById('adUrl').value.trim(),
            placement: document.getElementById('adPlacement').value,
            image,
            start_date: document.getElementById('adStart').value,
            end_date: document.getElementById('adEnd').value,
          })
        });
        e.target.reset(); notify('Advertisement created'); await loadAll();
      } catch (err) { notify(err.message, true); }
    }
    async function deleteAd(id) { await apiFetch('/advertisements/' + id, { method: 'DELETE' }); notify('Ad deleted'); await loadAll(); }

    async function createEvent(e) {
      e.preventDefault();
      try {
        const image = await uploadOptional('eImageFile', 'eImageUrl', 'events');
        await apiFetch('/events', {
          method: 'POST',
          body: JSON.stringify({
            title: document.getElementById('eTitle').value.trim(),
            event_type: document.getElementById('eType').value,
            location_id: document.getElementById('eLocation').value,
            venue: document.getElementById('eVenue').value.trim(),
            event_date: document.getElementById('eDate').value,
            event_time: document.getElementById('eTime').value.trim(),
            price_label: document.getElementById('ePrice').value.trim(),
            description: document.getElementById('eDesc').value.trim(),
            image,
          })
        });
        e.target.reset(); notify('Event created'); await loadAll();
      } catch (err) { notify(err.message, true); }
    }
    async function deleteEvent(id) { await apiFetch('/events/' + id, { method: 'DELETE' }); notify('Event deleted'); await loadAll(); }

    async function createBusiness(e) {
      e.preventDefault();
      try {
        const image = await uploadOptional('bImageFile', 'bImageUrl', 'businesses');
        await apiFetch('/businesses', {
          method: 'POST',
          body: JSON.stringify({
            business_name: document.getElementById('bName').value.trim(),
            category: document.getElementById('bCat').value,
            city: document.getElementById('bCity').value.trim(),
            neighborhood: document.getElementById('bHood').value.trim(),
            specialty: document.getElementById('bSpec').value.trim(),
            price_for_two: document.getElementById('bPrice').value.trim(),
            description: document.getElementById('bDesc').value.trim(),
            image,
          })
        });
        e.target.reset(); notify('Business created'); await loadAll();
      } catch (err) { notify(err.message, true); }
    }
    async function deleteBusiness(id) { await apiFetch('/businesses/' + id, { method: 'DELETE' }); notify('Business deleted'); await loadAll(); }

    async function createCategory(e) {
      e.preventDefault();
      try {
        await apiFetch('/categories', {
          method: 'POST',
          body: JSON.stringify({
            name: document.getElementById('cName').value.trim(),
            description: document.getElementById('cDesc').value.trim(),
          })
        });
        e.target.reset(); notify('Category created'); await loadAll();
      } catch (err) { notify(err.message, true); }
    }

    if (token()) showDashboard();
  </script>
</body>
</html>
"""


@router.get("/admin", response_class=HTMLResponse, include_in_schema=False)
def admin_portal():
    """Serve the protected Ahmedabad & Gujarat Pulse Admin Newsroom Console."""
    return HTMLResponse(content=PULSE_ADMIN_HTML)
