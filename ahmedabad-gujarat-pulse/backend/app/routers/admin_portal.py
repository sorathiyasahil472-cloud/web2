from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["Admin Portal"])

PULSE_ADMIN_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Ahmedabad &amp; Gujarat Pulse — Editorial &amp; Automated Newsroom</title>
  <style>
    :root {
      color-scheme: dark;
      --bg: #0f1014; --surface: #171921; --border: #2a2d3a;
      --ink: #f4f4f6; --muted: #9ca3af; --red: #dc2626; --ok: #22c55e; --warn: #f59e0b; --accent: #ffffff;
    }
    * { box-sizing: border-box; font-family: Inter, system-ui, -apple-system, sans-serif; }
    body { margin: 0; background: var(--bg); color: var(--ink); }
    header { display:flex; justify-content:space-between; align-items:center; padding: 1rem 2rem; border-bottom: 2px solid var(--red); background: var(--surface); gap: 1rem; flex-wrap: wrap; }
    h1 { font-size: 1rem; letter-spacing: 0.1em; text-transform: uppercase; margin: 0; }
    main { max-width: 1320px; margin: 1.75rem auto; padding: 0 1.25rem; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 1.35rem; margin-bottom: 1.35rem; }
    .login-box { max-width: 420px; margin: 4.5rem auto; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 0.85rem; margin-bottom: 1.35rem; }
    .stat { background: var(--bg); border: 1px solid var(--border); border-radius: 6px; padding: 0.9rem; }
    .stat span { font-size: 0.7rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.08em; }
    .stat strong { display:block; font-size: 1.35rem; margin-top: 0.3rem; }
    .stat small { display:block; font-size: 0.72rem; color: var(--muted); margin-top: 0.25rem; }
    label { display:block; font-size: 0.72rem; color: var(--muted); margin-bottom: 0.35rem; text-transform: uppercase; letter-spacing: 0.06em; }
    input, select, textarea { width: 100%; padding: 0.58rem 0.72rem; background: var(--bg); border: 1px solid var(--border); border-radius: 6px; color: var(--ink); font-size: 0.86rem; }
    select { background-color: #0f1014; color: #f4f4f6; cursor: pointer; }
    select option { background-color: #171921; color: #f4f4f6; }
    .form-grid { display:grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 0.95rem; }
    .btn { padding: 0.55rem 0.95rem; border-radius: 6px; border: 1px solid var(--border); background: var(--accent); color: #000; font-weight: 600; cursor: pointer; font-size: 0.8125rem; }
    .btn-red { background: var(--red); color: #fff; border-color: var(--red); }
    .btn-ok { background: #16a34a; color: #fff; border-color: #16a34a; }
    .btn-warn { background: #d97706; color: #fff; border-color: #d97706; }
    .btn-ghost { background: transparent; color: var(--ink); }
    .btn-sm { padding: 0.32rem 0.62rem; font-size: 0.74rem; }
    table { width: 100%; border-collapse: collapse; font-size: 0.83rem; }
    th, td { text-align: left; padding: 0.65rem 0.5rem; border-bottom: 1px solid var(--border); vertical-align: middle; }
    th { color: var(--muted); font-size: 0.71rem; text-transform: uppercase; letter-spacing: 0.06em; }
    .tabs { display:flex; gap:0.5rem; margin-bottom:1.15rem; flex-wrap:wrap; }
    .tab { padding: 0.5rem 0.95rem; border-radius: 6px; border: 1px solid var(--border); background: var(--surface); color: var(--muted); cursor: pointer; font-size: 0.82rem; }
    .tab.active { background: var(--red); color: #fff; border-color: var(--red); font-weight: 600; }
    .pill { display:inline-block; padding: 0.18rem 0.5rem; border-radius: 999px; font-size: 0.7rem; font-weight: 600; border: 1px solid var(--border); }
    .pill-ok { color: #86efac; border-color: #16a34a; background: rgba(34,197,94,0.12); }
    .pill-warn { color: #fde68a; border-color: #d97706; background: rgba(245,158,11,0.12); }
    .pill-err { color: #fca5a5; border-color: #dc2626; background: rgba(220,38,38,0.14); }
    .pill-auto { color: #93c5fd; border-color: #2563eb; background: rgba(37,99,235,0.15); }
    .msg { padding: 0.75rem 1rem; border-radius: 6px; margin-bottom: 1rem; font-size: 0.85rem; display:none; }
    .msg.ok { display:block; background: rgba(34,197,94,0.12); border: 1px solid var(--ok); color: var(--ok); }
    .msg.err { display:block; background: rgba(239,68,68,0.12); border: 1px solid var(--red); color: #fca5a5; }
    .modal-backdrop { position: fixed; inset: 0; background: rgba(0,0,0,0.75); display: none; align-items: center; justify-content: center; z-index: 50; padding: 1rem; }
    .modal { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; max-width: 760px; width: 100%; max-height: 90vh; overflow-y: auto; padding: 1.5rem; }
    .actions-row { display:flex; gap:0.35rem; flex-wrap:wrap; }
    a { color: #93c5fd; }
  </style>
</head>
<body>
  <header>
    <h1>Ahmedabad &amp; Gujarat Pulse &bull; Automated &amp; Editorial Newsroom</h1>
    <div id="userBar" style="display:none; align-items:center; gap:0.75rem;">
      <span id="adminIdentity" style="font-size:0.8rem; color:var(--muted);"></span>
      <button class="btn btn-ghost btn-sm" onclick="logout()">Sign Out</button>
    </div>
  </header>

  <main>
    <div id="loginCard" class="card login-box">
      <h2 style="margin-top:0;">Admin Sign In</h2>
      <p style="font-size:0.82rem; color:var(--muted);">Restricted to Super Admin / Admin / Editor / Content Manager / Journalist roles.</p>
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
        <button class="tab active" onclick="switchTab('addArticle', this)">+ Manual Add News</button>
        <button class="tab" onclick="switchTab('autoHub', this)">Automated News Management</button>
        <button class="tab" onclick="switchTab('sources', this)">News Sources (RSS / API)</button>
        <button class="tab" onclick="switchTab('ads', this)">+ Advertisements</button>
        <button class="tab" onclick="switchTab('events', this)">+ Events</button>
        <button class="tab" onclick="switchTab('businesses', this)">+ Cafés &amp; Businesses</button>
        <button class="tab" onclick="switchTab('categories', this)">+ Categories</button>
      </div>

      <!-- TAB 1: MANUAL NEWS PUBLISHING -->
      <section id="tab-addArticle" class="card">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:1rem; flex-wrap:wrap; margin-bottom:0.75rem;">
          <h3 style="margin:0;">Manual News Publishing &amp; Multilingual Desk</h3>
          <button type="button" class="btn btn-ghost btn-sm" onclick="loadLookups()">Reload Categories &amp; Cities</button>
        </div>
        <form id="articleForm">
          <div class="form-grid">
            <div><label>News Title *</label><input id="aTitle" required placeholder="AMC Opens New Riverfront Promenade..." /></div>
            <div><label>Category *</label><select id="aCategory" required><option value="">Loading categories...</option></select></div>
            <div><label>City / Location *</label><select id="aLocation" required><option value="">Loading cities...</option></select></div>
            <div><label>Language</label>
              <select id="aLang"><option value="en">English (en)</option><option value="gu">Gujarati (gu)</option><option value="hinglish">Hinglish</option></select>
            </div>
            <div><label>Author Name</label><input id="aAuthorName" placeholder="Staff Reporter / Custom Byline" /></div>
            <div><label>Source Name (optional)</label><input id="aSourceName" placeholder="Original Reporting / External Credit" /></div>
            <div><label>Source URL (optional)</label><input id="aSourceUrl" placeholder="https://..." /></div>
            <div><label>Publication Date</label><input id="aPubDate" type="datetime-local" /></div>
            <div><label>Schedule Date/Time (optional)</label><input id="aScheduleAt" type="datetime-local" /></div>
            <div><label>Sub-Topic (optional)</label><input id="aSubTopic" placeholder="civic / infrastructure / ai" /></div>
            <div><label>Tags (comma-separated)</label><input id="aTags" placeholder="AMC, Ahmedabad, Gujarat" /></div>
            <div><label>Reading Time (mins)</label><input id="aReadTime" type="number" min="1" value="4" /></div>
            <div><label>Featured Image URL</label><input id="aImageUrl" placeholder="https://..." /></div>
            <div><label>Or Upload Featured Image</label><input id="aImageFile" type="file" accept="image/*" /></div>
          </div>
          <div style="margin-top:0.9rem;">
            <label>Short Description *</label>
            <textarea id="aSummary" rows="2" required placeholder="Concise lead summary shown on cards and hero..."></textarea>
          </div>
          <div style="margin-top:0.9rem;">
            <label>Full Article Content (separate paragraphs with a blank line) *</label>
            <textarea id="aContent" rows="6" required placeholder="Paragraph 1...&#10;&#10;Paragraph 2...&#10;&#10;Paragraph 3..."></textarea>
          </div>
          <div class="form-grid" style="margin-top:0.9rem;">
            <div><label>SEO Title (optional)</label><input id="aSeoTitle" placeholder="Search engine headline..." /></div>
            <div><label>SEO Description (optional)</label><input id="aSeoDesc" placeholder="Meta description (140-160 chars)..." /></div>
            <div><label>Gujarati Headline (optional)</label><input id="aTitleGu" placeholder="ગુજરાતી શીર્ષક..." /></div>
            <div><label>Gujarati Summary (optional)</label><input id="aSummaryGu" placeholder="ટૂંકો સારાંશ..." /></div>
            <div><label>Hinglish Headline (optional)</label><input id="aTitleHi" placeholder="Hinglish headline..." /></div>
            <div><label>Hinglish Summary (optional)</label><input id="aSummaryHi" placeholder="Hinglish summary..." /></div>
          </div>
          <div style="display:flex; gap:1.5rem; margin:1rem 0; flex-wrap:wrap; font-size:0.85rem;">
            <label style="display:flex; gap:0.4rem; align-items:center;"><input style="width:auto;" type="checkbox" id="aBreaking" /> Breaking News Toggle</label>
            <label style="display:flex; gap:0.4rem; align-items:center;"><input style="width:auto;" type="checkbox" id="aFeatured" /> Featured News Toggle</label>
          </div>
          <div class="actions-row" style="gap:0.65rem;">
            <button type="button" class="btn btn-ghost" onclick="submitManualArticle('Draft')">Save as Draft</button>
            <button type="button" class="btn" onclick="openPreview()">Preview</button>
            <button type="button" class="btn btn-red" onclick="submitManualArticle('Published')">Publish Now</button>
            <button type="button" class="btn btn-warn" onclick="submitManualArticle('Scheduled')">Schedule Publication</button>
          </div>
        </form>
      </section>

      <!-- TAB 2: AUTOMATED NEWS MANAGEMENT HUB -->
      <section id="tab-autoHub" class="card" style="display:none;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:1rem; margin-bottom:1rem;">
          <div>
            <h3 style="margin:0;">Automated News Management &amp; Publishing Controls</h3>
            <p id="scheduleTimestamps" style="margin:0.25rem 0 0; font-size:0.78rem; color:var(--muted);"></p>
          </div>
          <div class="actions-row">
            <button class="btn btn-red" id="fetchNowBtn" onclick="triggerFetchNow()">Fetch News Now</button>
            <button class="btn btn-warn" onclick="runDeduplicate()">Remove Duplicate News</button>
            <button class="btn btn-ghost" onclick="loadAutomationData()">Refresh</button>
          </div>
        </div>

        <div class="card" style="background:var(--bg); margin-bottom:1rem;">
          <div class="form-grid">
            <div>
              <label>Publishing Mode</label>
              <select id="cfgMode">
                <option value="manual_approval">Mode B — Manual Approval (Default: Pending Review)</option>
                <option value="automatic">Mode A — Automatic Publishing (Trusted Sources)</option>
                <option value="manual_only">Mode C — Manual Only (Disable Auto Publishing)</option>
              </select>
            </div>
            <div>
              <label>Scheduled Fetch Interval (minutes)</label>
              <input id="cfgInterval" type="number" min="15" max="1440" value="45" />
            </div>
            <div>
              <label>Max Articles Per Source / Run</label>
              <input id="cfgMaxItems" type="number" min="1" max="50" value="15" />
            </div>
            <div style="display:flex; align-items:center; gap:0.5rem; padding-top:1rem;">
              <input id="cfgAi" type="checkbox" style="width:auto;" checked />
              <label style="margin:0;">AI Factual Summary (when key configured)</label>
            </div>
            <div style="align-self:end;">
              <button class="btn btn-ok" onclick="saveAutomationSettings()">Save Publishing Settings</button>
            </div>
          </div>
        </div>

        <div class="tabs" id="bucketTabs" style="margin-bottom:0.85rem;">
          <button class="tab active" onclick="loadBucket('all', this)">All News</button>
          <button class="tab" onclick="loadBucket('automated', this)">Automatically Fetched</button>
          <button class="tab" onclick="loadBucket('pending', this)">Pending Approval</button>
          <button class="tab" onclick="loadBucket('published', this)">Published News</button>
          <button class="tab" onclick="loadBucket('rejected', this)">Rejected News</button>
          <button class="tab" onclick="loadBucket('duplicate', this)">Duplicate News</button>
          <button class="tab" onclick="loadBucket('failed', this)">Failed Fetches</button>
          <button class="tab" onclick="loadBucket('manual', this)">Manual News</button>
        </div>

        <div style="overflow-x:auto;">
          <table>
            <thead id="bucketHead"></thead>
            <tbody id="bucketBody"></tbody>
          </table>
        </div>

        <h4 style="margin-top:1.5rem; margin-bottom:0.5rem;">Recent Automated Fetch Jobs</h4>
        <div style="overflow-x:auto;">
          <table>
            <thead><tr><th>Started</th><th>Trigger</th><th>Source</th><th>Status</th><th>Found / Saved / Pub / Pend / Dup / Fail</th></tr></thead>
            <tbody id="jobsBody"></tbody>
          </table>
        </div>
      </section>

      <!-- TAB 3: NEWS SOURCE MANAGEMENT -->
      <section id="tab-sources" class="card" style="display:none;">
        <h3 style="margin-top:0;">RSS &amp; Authorized API News Sources</h3>
        <form id="sourceForm" onsubmit="saveSource(event)" class="form-grid" style="margin-bottom:1.25rem;">
          <input type="hidden" id="srcEditId" />
          <div><label>Source Name *</label><input id="srcName" required placeholder="Times of India — Ahmedabad" /></div>
          <div><label>Source Type</label>
            <select id="srcType"><option value="rss">RSS / Atom Feed</option><option value="api">Authorized JSON News API</option></select>
          </div>
          <div><label>Feed / API Endpoint URL *</label><input id="srcUrl" required placeholder="https://..." /></div>
          <div><label>API Key Env Var (optional)</label><input id="srcApiEnv" placeholder="GNEWS_API_KEY" /></div>
          <div><label>Default Category</label><select id="srcCat"></select></div>
          <div><label>Default City</label><select id="srcLoc"></select></div>
          <div><label>Fetch Interval (mins)</label><input id="srcInterval" type="number" min="15" max="1440" value="45" /></div>
          <div style="display:flex; flex-direction:column; gap:0.4rem; justify-content:center;">
            <label style="display:flex; gap:0.4rem; align-items:center; margin:0;"><input style="width:auto;" type="checkbox" id="srcEnabled" checked /> Enabled</label>
            <label style="display:flex; gap:0.4rem; align-items:center; margin:0;"><input style="width:auto;" type="checkbox" id="srcTrusted" checked /> Trusted Auto-Publish</label>
          </div>
          <div style="align-self:end;" class="actions-row">
            <button class="btn btn-red" type="submit" id="srcSaveBtn">Add / Update Source</button>
            <button class="btn btn-ghost" type="button" onclick="resetSourceForm()">Clear</button>
          </div>
        </form>
        <div style="overflow-x:auto;">
          <table>
            <thead><tr><th>Name</th><th>Type</th><th>Interval</th><th>Defaults</th><th>Status &amp; Last Error</th><th>Fetched</th><th>Actions</th></tr></thead>
            <tbody id="sourcesBody"></tbody>
          </table>
        </div>
      </section>

      <!-- TAB 4: ADVERTISEMENTS -->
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

      <!-- TAB 5: EVENTS -->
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

      <!-- TAB 6: BUSINESSES -->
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

      <!-- TAB 7: CATEGORIES -->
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

  <!-- PREVIEW / EDIT MODAL -->
  <div id="modalBackdrop" class="modal-backdrop" onclick="if(event.target===this) closeModal()">
    <div class="modal" id="modalContent"></div>
  </div>

  <script>
    const API = '/api/v1';
    const TOKEN_KEY = 'agp_admin_token';
    const REFRESH_KEY = 'agp_admin_refresh';
    const EMAIL_KEY = 'agp_admin_email';
    const ALLOWED_ROLES = ['Super Admin', 'Admin', 'Editor', 'Content Manager', 'Journalist'];

    let cachedCats = [];
    let cachedLocs = [];
    let cachedSources = [];
    let cachedBucketArticles = [];
    let activeBucket = 'all';

    function token() { return localStorage.getItem(TOKEN_KEY); }
    function escapeHtml(val) {
      return String(val ?? '')
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }
    function notify(text, isErr = false) {
      const el = document.getElementById('globalMsg');
      el.className = 'msg ' + (isErr ? 'err' : 'ok');
      el.textContent = text;
      el.style.display = 'block';
      setTimeout(() => { el.style.display = 'none'; }, 5500);
    }

    async function tryRefreshToken() {
      const rt = localStorage.getItem(REFRESH_KEY);
      if (!rt) return false;
      try {
        const res = await fetch(API + '/auth/refresh', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ refresh_token: rt }),
        });
        if (!res.ok) return false;
        const data = await res.json();
        if (data.access_token) {
          localStorage.setItem(TOKEN_KEY, data.access_token);
          if (data.refresh_token) localStorage.setItem(REFRESH_KEY, data.refresh_token);
          return true;
        }
      } catch {}
      return false;
    }

    async function apiFetch(path, opts = {}, retried = false) {
      const headers = { ...(opts.headers || {}) };
      if (token()) headers['Authorization'] = 'Bearer ' + token();
      if (!(opts.body instanceof FormData) && !headers['Content-Type']) {
        headers['Content-Type'] = 'application/json';
      }
      const res = await fetch(API + path, { ...opts, headers });
      if (res.status === 401 && !retried && path !== '/auth/login' && path !== '/auth/refresh') {
        const refreshed = await tryRefreshToken();
        if (refreshed) return apiFetch(path, opts, true);
      }
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        const err = new Error(data.detail || 'Request failed (' + res.status + ')');
        err.status = res.status;
        throw err;
      }
      return data;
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
        if (data.refresh_token) localStorage.setItem(REFRESH_KEY, data.refresh_token);
        localStorage.setItem(EMAIL_KEY, data.user.email + ' (' + data.user.role + ')');
        await showDashboard();
      } catch (err) {
        msg.className = 'msg err';
        msg.textContent = err.message;
      }
    }

    function logout(message = '') {
      localStorage.removeItem(TOKEN_KEY);
      localStorage.removeItem(REFRESH_KEY);
      localStorage.removeItem(EMAIL_KEY);
      document.getElementById('dashboard').style.display = 'none';
      document.getElementById('userBar').style.display = 'none';
      document.getElementById('loginCard').style.display = 'block';
      const msg = document.getElementById('loginMsg');
      msg.className = message ? 'msg err' : 'msg';
      msg.textContent = message || '';
    }

    function switchTab(name, btn) {
      document.querySelectorAll('main section[id^="tab-"]').forEach(el => el.style.display = 'none');
      document.querySelectorAll('.tabs > .tab').forEach(el => el.classList.remove('active'));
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
      const sCat = document.getElementById('srcCat');
      const sLoc = document.getElementById('srcLoc');

      if (catsRes.status === 'fulfilled' && Array.isArray(catsRes.value) && catsRes.value.length) {
        cachedCats = catsRes.value;
        const catOpts = cachedCats.map(c => `<option value="${escapeHtml(c.id)}">${escapeHtml(c.name)}</option>`).join('');
        aCat.innerHTML = catOpts;
        sCat.innerHTML = '<option value="">Auto-Detect by Keywords</option>' + catOpts;
        document.getElementById('catsBody').innerHTML = cachedCats.map(c => `
          <tr><td>${escapeHtml(c.name)}</td><td>${escapeHtml(c.slug)}</td><td>${c.is_active ? 'Active' : 'Inactive'}</td></tr>
        `).join('');
      } else {
        aCat.innerHTML = '<option value="">Unable to load categories</option>';
      }

      if (locsRes.status === 'fulfilled' && Array.isArray(locsRes.value) && locsRes.value.length) {
        cachedLocs = locsRes.value;
        const locOpts = cachedLocs.map(l => `<option value="${escapeHtml(l.id)}">${escapeHtml(l.city_name)}</option>`).join('');
        aLoc.innerHTML = locOpts;
        eLoc.innerHTML = locOpts;
        sLoc.innerHTML = '<option value="">Auto-Detect City</option>' + locOpts;
      } else {
        aLoc.innerHTML = '<option value="">Unable to load cities</option>';
        eLoc.innerHTML = '<option value="">Unable to load cities</option>';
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
      const [ovRes, adsRes, evtsRes, bizRes] = await Promise.allSettled([
        apiFetch('/automation/overview'),
        apiFetch('/advertisements'),
        apiFetch('/events'),
        apiFetch('/businesses'),
      ]);
      if (ovRes.status === 'rejected' && (ovRes.reason?.status === 401 || ovRes.reason?.status === 403)) {
        logout(ovRes.reason?.message || 'Session expired. Please sign in again.');
        return;
      }
      if (ovRes.status === 'fulfilled') renderOverview(ovRes.value);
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
      await loadAutomationData(false);
    }

    function fmtTime(iso) {
      if (!iso) return 'Never';
      try { return new Date(iso).toLocaleString(); } catch { return iso; }
    }

    function renderOverview(ov) {
      document.getElementById('statsGrid').innerHTML = [
        ['Published', ov.totalPublishedArticles],
        ['Pending Approval', ov.pendingArticles],
        ['Auto-Fetched Total', ov.totalArticlesFetched],
        ['Automated Stories', ov.totalAutomatedArticles],
        ['Manual Stories', ov.totalManualArticles],
        ['Duplicates Caught', ov.duplicateArticles],
        ['Failed Fetch Jobs', ov.failedFetchingJobs],
        ['Active RSS/API Sources', ov.activeSources],
      ].map(([k, v]) => `<div class="stat"><span>${k}</span><strong>${v}</strong></div>`).join('');

      document.getElementById('scheduleTimestamps').textContent =
        `Active Mode: ${ov.settings.publishing_mode.toUpperCase()} | Last Fetch: ${fmtTime(ov.lastSuccessfulFetchAt)} | Next Scheduled: ${fmtTime(ov.nextScheduledFetchAt)}`;
      document.getElementById('cfgMode').value = ov.settings.publishing_mode;
      document.getElementById('cfgInterval').value = ov.settings.global_fetch_interval_minutes;
      document.getElementById('cfgMaxItems').value = ov.settings.max_articles_per_fetch;
      document.getElementById('cfgAi').checked = !!ov.settings.ai_summary_enabled;
    }

    async function loadAutomationData(refreshOverview = true) {
      const jobsProm = apiFetch('/automation/jobs?limit=15');
      const srcProm = apiFetch('/automation/sources');
      const bucketProm = fetchBucketData(activeBucket);
      const ovProm = refreshOverview ? apiFetch('/automation/overview') : Promise.resolve(null);

      const [ovRes, jobsRes, srcRes] = await Promise.allSettled([ovProm, jobsProm, srcProm, bucketProm]);
      if (refreshOverview && ovRes.status === 'fulfilled' && ovRes.value) renderOverview(ovRes.value);
      if (jobsRes.status === 'fulfilled') {
        document.getElementById('jobsBody').innerHTML = jobsRes.value.map(j => `
          <tr>
            <td>${escapeHtml(fmtTime(j.started_at))}</td>
            <td>${escapeHtml(j.trigger_type)}</td>
            <td>${escapeHtml(j.source_name)}</td>
            <td><span class="pill ${j.status === 'completed' ? 'pill-ok' : (j.status === 'failed' ? 'pill-err' : 'pill-warn')}">${escapeHtml(j.status)}</span></td>
            <td>${j.items_found} / ${j.items_saved} / ${j.items_published} / ${j.items_pending} / ${j.items_duplicate} / ${j.items_failed}</td>
          </tr>
        `).join('');
      }
      if (srcRes.status === 'fulfilled') {
        cachedSources = srcRes.value;
        document.getElementById('sourcesBody').innerHTML = cachedSources.map(s => `
          <tr>
            <td><strong>${escapeHtml(s.name)}</strong><br><small style="color:var(--muted);">${escapeHtml(s.feed_url)}</small></td>
            <td>${escapeHtml(s.source_type.toUpperCase())}<br><small>${s.is_enabled ? 'Enabled' : 'Disabled'}</small></td>
            <td>${s.fetch_interval_minutes}m</td>
            <td>${escapeHtml(s.default_category_name)}<br><small>${escapeHtml(s.default_location_name)}</small></td>
            <td><span class="pill ${s.last_status === 'ok' ? 'pill-ok' : (s.last_status === 'error' ? 'pill-err' : 'pill-warn')}">${escapeHtml(s.last_status)}</span>${s.last_error ? `<br><small style="color:#fca5a5;">${escapeHtml(s.last_error)}</small>` : ''}</td>
            <td>${s.articles_fetched_count}</td>
            <td class="actions-row">
              <button class="btn btn-sm" onclick="testSource('${escapeHtml(s.id)}')">Test</button>
              <button class="btn btn-red btn-sm" onclick="fetchSingleSource('${escapeHtml(s.id)}')">Fetch</button>
              <button class="btn btn-ghost btn-sm" onclick="editSourceForm('${escapeHtml(s.id)}')">Edit</button>
              <button class="btn btn-ghost btn-sm" onclick="toggleSource('${escapeHtml(s.id)}', ${!s.is_enabled})">${s.is_enabled ? 'Disable' : 'Enable'}</button>
              <button class="btn btn-red btn-sm" onclick="deleteSource('${escapeHtml(s.id)}')">Delete</button>
            </td>
          </tr>
        `).join('');
      }
    }

    function loadBucket(bucket, btn) {
      activeBucket = bucket;
      document.querySelectorAll('#bucketTabs .tab').forEach(b => b.classList.remove('active'));
      if (btn) btn.classList.add('active');
      fetchBucketData(bucket);
    }

    async function fetchBucketData(bucket) {
      const head = document.getElementById('bucketHead');
      const body = document.getElementById('bucketBody');
      if (bucket === 'duplicate' || bucket === 'failed') {
        head.innerHTML = '<tr><th>Title</th><th>Source</th><th>Detected</th><th>Status / Error</th><th>Fetched At</th><th>Original URL</th></tr>';
        const data = await apiFetch('/automation/imported?ingest_status=' + bucket + '&page=1&page_size=50');
        body.innerHTML = (data.items || []).map(it => `
          <tr>
            <td><strong>${escapeHtml(it.rawTitle)}</strong></td>
            <td>${escapeHtml(it.sourceName)}</td>
            <td>${escapeHtml(it.detectedCategory)} / ${escapeHtml(it.detectedCity)}</td>
            <td><span class="pill ${bucket === 'failed' ? 'pill-err' : 'pill-warn'}">${escapeHtml(it.ingestStatus)}</span>${it.errorDetail ? `<br><small style="color:#fca5a5;">${escapeHtml(it.errorDetail)}</small>` : ''}</td>
            <td>${escapeHtml(fmtTime(it.fetchedAt))}</td>
            <td><a href="${escapeHtml(it.originalUrl)}" target="_blank" rel="noreferrer">Open Source</a></td>
          </tr>
        `).join('') || '<tr><td colspan="6" style="color:var(--muted);">No records in this view.</td></tr>';
        return;
      }

      head.innerHTML = '<tr><th>Headline &amp; Source</th><th>Category / City</th><th>Origin</th><th>Status</th><th>Flags</th><th>Actions</th></tr>';
      const data = await apiFetch('/automation/articles?bucket=' + bucket + '&page=1&page_size=50');
      cachedBucketArticles = data.items || [];
      body.innerHTML = cachedBucketArticles.map(a => `
        <tr>
          <td>
            <strong>${escapeHtml(a.headline?.en || a.localizedHeadline)}</strong>
            ${a.sourceName ? `<br><small style="color:var(--muted);">Source: ${escapeHtml(a.sourceName)} ${a.sourceUrl ? `• <a href="${escapeHtml(a.sourceUrl)}" target="_blank" rel="noreferrer">Link</a>` : ''}</small>` : ''}
          </td>
          <td>${escapeHtml(a.category)}<br><small style="color:var(--muted);">${escapeHtml(a.city)}</small></td>
          <td><span class="pill ${a.isAutomated ? 'pill-auto' : 'pill-ok'}">${a.isAutomated ? 'Automated' : 'Manual'}</span></td>
          <td>${escapeHtml(a.status)}</td>
          <td>${a.isBreaking ? 'Breaking ' : ''}${a.isFeaturedHero ? 'Featured' : ''}</td>
          <td class="actions-row">
            ${a.status !== 'Published' ? `<button class="btn btn-ok btn-sm" onclick="articleAction('${escapeHtml(a.id)}', 'approve')">Approve &amp; Publish</button>` : ''}
            ${a.status !== 'Rejected' ? `<button class="btn btn-warn btn-sm" onclick="articleAction('${escapeHtml(a.id)}', 'reject')">Reject</button>` : ''}
            ${a.status !== 'Archived' ? `<button class="btn btn-ghost btn-sm" onclick="archiveArticle('${escapeHtml(a.id)}')">Archive</button>` : ''}
            <button class="btn btn-sm" onclick="openEditArticleModal('${escapeHtml(a.id)}')">Edit</button>
            <button class="btn btn-ghost btn-sm" onclick="toggleFlag('${escapeHtml(a.id)}', 'breaking', ${!a.isBreaking})">${a.isBreaking ? 'Unbreak' : 'Breaking'}</button>
            <button class="btn btn-ghost btn-sm" onclick="toggleFlag('${escapeHtml(a.id)}', 'featured', ${!a.isFeaturedHero})">${a.isFeaturedHero ? 'Unfeature' : 'Feature'}</button>
            <button class="btn btn-red btn-sm" onclick="deleteArticle('${escapeHtml(a.id)}')">Delete</button>
          </td>
        </tr>
      `).join('') || '<tr><td colspan="6" style="color:var(--muted);">No articles in this category yet.</td></tr>';
    }

    async function saveAutomationSettings() {
      try {
        await apiFetch('/automation/settings', {
          method: 'PUT',
          body: JSON.stringify({
            publishing_mode: document.getElementById('cfgMode').value,
            global_fetch_interval_minutes: Number(document.getElementById('cfgInterval').value || 45),
            max_articles_per_fetch: Number(document.getElementById('cfgMaxItems').value || 15),
            ai_summary_enabled: document.getElementById('cfgAi').checked,
          }),
        });
        notify('Automated publishing settings updated!');
        await loadAutomationData(true);
      } catch (err) { notify(err.message, true); }
    }

    async function triggerFetchNow() {
      const btn = document.getElementById('fetchNowBtn');
      btn.disabled = true; btn.textContent = 'Fetching Feeds...';
      try {
        const res = await apiFetch('/automation/fetch-now', { method: 'POST', body: JSON.stringify({}) });
        notify(`Fetch finished (${res.status}): saved ${res.items_saved}, published ${res.items_published}, pending ${res.items_pending}, duplicate ${res.items_duplicate}`);
        await loadAutomationData(true);
      } catch (err) { notify(err.message, true); }
      finally { btn.disabled = false; btn.textContent = 'Fetch News Now'; }
    }

    async function runDeduplicate() {
      try {
        const res = await apiFetch('/automation/deduplicate', { method: 'POST' });
        notify(`Deduplication complete: removed ${res.removedCount} duplicate article(s).`);
        await loadAutomationData(true);
      } catch (err) { notify(err.message, true); }
    }

    async function fetchSingleSource(id) {
      try {
        const res = await apiFetch('/automation/fetch-now', { method: 'POST', body: JSON.stringify({ source_id: id }) });
        notify(`Source fetch (${res.status}): saved ${res.items_saved}, duplicate ${res.items_duplicate}`);
        await loadAutomationData(true);
      } catch (err) { notify(err.message, true); }
    }

    async function testSource(id) {
      try {
        const res = await apiFetch('/automation/sources/' + id + '/test', { method: 'POST' });
        if (res.ok) notify(`Connection OK (${res.source}): detected ${res.itemsDetected} items`);
        else notify(`Connection error (${res.source}): ${res.error}`, true);
        await loadAutomationData(false);
      } catch (err) { notify(err.message, true); }
    }

    async function saveSource(e) {
      e.preventDefault();
      const editId = document.getElementById('srcEditId').value;
      const body = {
        name: document.getElementById('srcName').value.trim(),
        source_type: document.getElementById('srcType').value,
        feed_url: document.getElementById('srcUrl').value.trim(),
        api_key_env_var: document.getElementById('srcApiEnv').value.trim() || null,
        default_category_id: document.getElementById('srcCat').value || null,
        default_location_id: document.getElementById('srcLoc').value || null,
        fetch_interval_minutes: Number(document.getElementById('srcInterval').value || 45),
        is_enabled: document.getElementById('srcEnabled').checked,
        is_trusted_auto_publish: document.getElementById('srcTrusted').checked,
      };
      try {
        if (editId) await apiFetch('/automation/sources/' + editId, { method: 'PUT', body: JSON.stringify(body) });
        else await apiFetch('/automation/sources', { method: 'POST', body: JSON.stringify(body) });
        resetSourceForm();
        notify('News source saved!');
        await loadAutomationData(true);
      } catch (err) { notify(err.message, true); }
    }

    function editSourceForm(id) {
      const s = cachedSources.find(x => x.id === id);
      if (!s) return;
      document.getElementById('srcEditId').value = s.id;
      document.getElementById('srcName').value = s.name;
      document.getElementById('srcType').value = s.source_type;
      document.getElementById('srcUrl').value = s.feed_url;
      document.getElementById('srcApiEnv').value = s.api_key_env_var || '';
      document.getElementById('srcCat').value = s.default_category_id || '';
      document.getElementById('srcLoc').value = s.default_location_id || '';
      document.getElementById('srcInterval').value = s.fetch_interval_minutes || 45;
      document.getElementById('srcEnabled').checked = !!s.is_enabled;
      document.getElementById('srcTrusted').checked = !!s.is_trusted_auto_publish;
    }

    function resetSourceForm() {
      document.getElementById('srcEditId').value = '';
      document.getElementById('sourceForm').reset();
    }

    async function toggleSource(id, enabled) {
      await apiFetch('/automation/sources/' + id, { method: 'PUT', body: JSON.stringify({ is_enabled: enabled }) });
      notify(enabled ? 'Source enabled' : 'Source disabled');
      await loadAutomationData(true);
    }

    async function deleteSource(id) {
      await apiFetch('/automation/sources/' + id, { method: 'DELETE' });
      notify('Source deleted');
      await loadAutomationData(true);
    }

    async function submitManualArticle(targetStatus) {
      try {
        const title = document.getElementById('aTitle').value.trim();
        const summary = document.getElementById('aSummary').value.trim();
        const rawBody = document.getElementById('aContent').value.trim();
        if (!title || !summary || !rawBody) {
          notify('Headline, Short Description, and Full Content are required.', true);
          return;
        }
        const schedVal = document.getElementById('aScheduleAt').value;
        if (targetStatus === 'Scheduled' && !schedVal) {
          notify('Please pick a Schedule Date/Time before clicking Schedule Publication.', true);
          return;
        }
        const imageUrl = await uploadOptional('aImageFile', 'aImageUrl', 'articles');
        const paragraphs = rawBody.split(/\n\s*\n|\n/).map(p => p.trim()).filter(Boolean);
        const translations = { en: { title, short_description: summary, content_paragraphs: paragraphs } };
        const guTitle = document.getElementById('aTitleGu').value.trim();
        const guSum = document.getElementById('aSummaryGu').value.trim();
        if (guTitle) translations.gu = { title: guTitle, short_description: guSum || summary, content_paragraphs: paragraphs };
        const hiTitle = document.getElementById('aTitleHi').value.trim();
        const hiSum = document.getElementById('aSummaryHi').value.trim();
        if (hiTitle) translations.hinglish = { title: hiTitle, short_description: hiSum || summary, content_paragraphs: paragraphs };

        const pubDateVal = document.getElementById('aPubDate').value;
        await apiFetch('/articles', {
          method: 'POST',
          body: JSON.stringify({
            title,
            short_description: summary,
            content: paragraphs.join('\n\n'),
            featured_image: imageUrl,
            category_id: document.getElementById('aCategory').value,
            location_id: document.getElementById('aLocation').value,
            sub_topic: document.getElementById('aSubTopic').value.trim(),
            reading_time: Number(document.getElementById('aReadTime').value || 4),
            language: document.getElementById('aLang').value,
            status: targetStatus,
            published_at: pubDateVal ? new Date(pubDateVal).toISOString() : null,
            scheduled_for: schedVal ? new Date(schedVal).toISOString() : null,
            author_name: document.getElementById('aAuthorName').value.trim() || null,
            source_name: document.getElementById('aSourceName').value.trim() || null,
            source_url: document.getElementById('aSourceUrl').value.trim() || null,
            seo_title: document.getElementById('aSeoTitle').value.trim() || null,
            seo_description: document.getElementById('aSeoDesc').value.trim() || null,
            is_breaking: document.getElementById('aBreaking').checked,
            is_featured: document.getElementById('aFeatured').checked,
            tags: document.getElementById('aTags').value.split(',').map(t => t.trim()).filter(Boolean),
            translations,
          })
        });
        document.getElementById('articleForm').reset();
        notify('Article saved as ' + targetStatus + '!');
        await loadAll();
      } catch (err) { notify(err.message, true); }
    }

    function openPreview() {
      const title = document.getElementById('aTitle').value.trim() || 'Untitled Story';
      const summary = document.getElementById('aSummary').value.trim();
      const paras = (document.getElementById('aContent').value || '').split(/\n\s*\n|\n/).map(p => p.trim()).filter(Boolean);
      const cat = document.getElementById('aCategory').selectedOptions[0]?.textContent || '';
      const city = document.getElementById('aLocation').selectedOptions[0]?.textContent || '';
      const fileInput = document.getElementById('aImageFile');
      const img = (fileInput && fileInput.files && fileInput.files[0])
        ? URL.createObjectURL(fileInput.files[0])
        : document.getElementById('aImageUrl').value.trim();
      document.getElementById('modalContent').innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span class="pill pill-auto">${escapeHtml(cat)} • ${escapeHtml(city)}</span>
          <button class="btn btn-ghost btn-sm" onclick="closeModal()">Close</button>
        </div>
        <h2 style="margin-bottom:0.5rem;">${escapeHtml(title)}</h2>
        <p style="color:var(--muted); margin-top:0;">${escapeHtml(summary)}</p>
        ${img ? `<img src="${escapeHtml(img)}" style="width:100%; max-height:280px; object-fit:cover; border-radius:6px; margin:0.75rem 0;" />` : ''}
        <div>${paras.map(p => `<p style="line-height:1.65;">${escapeHtml(p)}</p>`).join('')}</div>
      `;
      document.getElementById('modalBackdrop').style.display = 'flex';
    }

    function openEditArticleModal(id) {
      const a = cachedBucketArticles.find(x => x.id === id);
      if (!a) return;
      const catOpts = cachedCats.map(c => `<option value="${escapeHtml(c.id)}" ${c.id === a.categoryId ? 'selected' : ''}>${escapeHtml(c.name)}</option>`).join('');
      const locOpts = cachedLocs.map(l => `<option value="${escapeHtml(l.id)}" ${l.id === a.locationId ? 'selected' : ''}>${escapeHtml(l.city_name)}</option>`).join('');
      document.getElementById('modalContent').innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1rem;">
          <h3 style="margin:0;">Edit Article</h3>
          <button class="btn btn-ghost btn-sm" onclick="closeModal()">Close</button>
        </div>
        <form onsubmit="saveArticleEdit(event, '${escapeHtml(a.id)}')">
          <div class="form-grid">
            <div><label>Headline</label><input id="eArtTitle" value="${escapeHtml(a.headline?.en || a.localizedHeadline)}" required /></div>
            <div><label>Category</label><select id="eArtCat">${catOpts}</select></div>
            <div><label>City</label><select id="eArtLoc">${locOpts}</select></div>
            <div><label>Source Name</label><input id="eArtSrcName" value="${escapeHtml(a.sourceName || '')}" /></div>
            <div><label>Source URL</label><input id="eArtSrcUrl" value="${escapeHtml(a.sourceUrl || '')}" /></div>
            <div><label>Featured Image URL</label><input id="eArtImgUrl" value="${escapeHtml(a.image || '')}" /></div>
            <div><label>Or Upload Permanent Image</label><input id="eArtImgFile" type="file" accept="image/*" /></div>
          </div>
          <div style="margin-top:0.85rem;"><label>Short Description</label><textarea id="eArtSum" rows="2">${escapeHtml(a.summary?.en || a.localizedSummary)}</textarea></div>
          <div style="margin-top:0.85rem;"><label>Full Content (paragraphs separated by blank lines)</label><textarea id="eArtBody" rows="6">${escapeHtml((a.content || []).join('\n\n'))}</textarea></div>
          <div style="margin-top:1rem;" class="actions-row">
            <button class="btn btn-red" type="submit">Save Changes</button>
            <button class="btn btn-ghost" type="button" onclick="closeModal()">Cancel</button>
          </div>
        </form>
      `;
      document.getElementById('modalBackdrop').style.display = 'flex';
    }

    async function saveArticleEdit(e, id) {
      e.preventDefault();
      const title = document.getElementById('eArtTitle').value.trim();
      const summary = document.getElementById('eArtSum').value.trim();
      const paras = document.getElementById('eArtBody').value.split(/\n\s*\n|\n/).map(p => p.trim()).filter(Boolean);
      try {
        const imageUrl = await uploadOptional('eArtImgFile', 'eArtImgUrl', 'articles');
        await apiFetch('/articles/' + id, {
          method: 'PUT',
          body: JSON.stringify({
            title,
            short_description: summary,
            content: paras.join('\n\n'),
            featured_image: imageUrl,
            category_id: document.getElementById('eArtCat').value,
            location_id: document.getElementById('eArtLoc').value,
            source_name: document.getElementById('eArtSrcName').value.trim() || null,
            source_url: document.getElementById('eArtSrcUrl').value.trim() || null,
            translations: { en: { title, short_description: summary, content_paragraphs: paras } },
          }),
        });
        closeModal();
        notify('Article updated with permanent image!');
        await loadAutomationData(true);
      } catch (err) { notify(err.message, true); }
    }

    function closeModal() { document.getElementById('modalBackdrop').style.display = 'none'; }

    async function articleAction(id, action) {
      await apiFetch('/admin/articles/' + id + '/' + action, { method: 'POST', body: JSON.stringify({}) });
      notify(action === 'approve' ? 'Article approved & published!' : 'Article rejected');
      await loadAutomationData(true);
    }
    async function toggleFlag(id, flagType, nextVal) {
      await apiFetch('/articles/' + id + '/' + flagType + '?is_' + flagType + '=' + nextVal, { method: 'PATCH' });
      notify('Flag updated');
      await loadAutomationData(false);
    }
    async function archiveArticle(id) {
      await apiFetch('/articles/' + id + '/archive', { method: 'POST' });
      notify('Article archived'); await loadAutomationData(true);
    }
    async function deleteArticle(id) {
      await apiFetch('/articles/' + id, { method: 'DELETE' });
      notify('Article deleted'); await loadAutomationData(true);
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
    """Serve the protected Ahmedabad & Gujarat Pulse Editorial & Automated Newsroom Console."""
    return HTMLResponse(content=PULSE_ADMIN_HTML)
