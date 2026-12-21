from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["Admin Portal"])

ADMIN_PORTAL_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>THE DRIP VAULT — Backend Admin Console</title>
  <style>
    :root {
      --bg: #0c0c0e; --surface: #151519; --border: #27272e;
      --ink: #f4f4f6; --muted: #a1a1aa; --accent: #ffffff; --danger: #ef4444; --ok: #22c55e;
    }
    * { box-sizing: border-box; font-family: Inter, system-ui, -apple-system, sans-serif; }
    body { margin: 0; background: var(--bg); color: var(--ink); }
    header { display:flex; justify-content:space-between; align-items:center; padding: 1rem 2rem; border-bottom: 1px solid var(--border); background: var(--surface); }
    h1 { font-size: 1rem; letter-spacing: 0.14em; text-transform: uppercase; margin: 0; }
    main { max-width: 1200px; margin: 2rem auto; padding: 0 1.25rem; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 1.5rem; margin-bottom: 1.5rem; }
    .login-box { max-width: 420px; margin: 5rem auto; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 1rem; margin-bottom: 1.5rem; }
    .stat { background: var(--bg); border: 1px solid var(--border); border-radius: 6px; padding: 1rem; }
    .stat span { font-size: 0.75rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.08em; }
    .stat strong { display:block; font-size: 1.6rem; margin-top: 0.35rem; }
    label { display:block; font-size: 0.75rem; color: var(--muted); margin-bottom: 0.35rem; text-transform: uppercase; letter-spacing: 0.06em; }
    input, select, textarea { width: 100%; padding: 0.6rem 0.75rem; background: var(--bg); border: 1px solid var(--border); border-radius: 6px; color: var(--ink); font-size: 0.875rem; }
    .form-grid { display:grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 1rem; }
    .btn { padding: 0.6rem 1rem; border-radius: 6px; border: 1px solid var(--border); background: var(--accent); color: #000; font-weight: 600; cursor: pointer; font-size: 0.8125rem; }
    .btn-ghost { background: transparent; color: var(--ink); }
    .btn-danger { background: var(--danger); color: #fff; border-color: var(--danger); }
    .btn-sm { padding: 0.35rem 0.65rem; font-size: 0.75rem; }
    table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
    th, td { text-align: left; padding: 0.75rem 0.5rem; border-bottom: 1px solid var(--border); vertical-align: middle; }
    th { color: var(--muted); font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.06em; }
    .tabs { display:flex; gap:0.5rem; margin-bottom:1.25rem; flex-wrap:wrap; }
    .tab { padding: 0.5rem 1rem; border-radius: 6px; border: 1px solid var(--border); background: var(--surface); color: var(--muted); cursor: pointer; }
    .tab.active { background: var(--accent); color: #000; font-weight: 600; }
    .msg { padding: 0.75rem 1rem; border-radius: 6px; margin-bottom: 1rem; font-size: 0.85rem; display:none; }
    .msg.ok { display:block; background: rgba(34,197,94,0.12); border: 1px solid var(--ok); color: var(--ok); }
    .msg.err { display:block; background: rgba(239,68,68,0.12); border: 1px solid var(--danger); color: var(--danger); }
    .inline-input { width: 92px; padding: 0.35rem 0.5rem; }
  </style>
</head>
<body>
  <header>
    <h1>THE DRIP VAULT &bull; Admin Console</h1>
    <div id="userBar" style="display:none; align-items:center; gap:0.75rem;">
      <span id="adminEmail" style="font-size:0.8rem; color:var(--muted);"></span>
      <button class="btn btn-ghost btn-sm" onclick="logout()">Sign Out</button>
    </div>
  </header>

  <main>
    <div id="loginCard" class="card login-box">
      <h2 style="margin-top:0;">Admin Sign In</h2>
      <p style="font-size:0.82rem; color:var(--muted);">Authorized administrators only. Customers cannot access these endpoints.</p>
      <div id="loginMsg" class="msg"></div>
      <form onsubmit="handleLogin(event)">
        <div style="margin-bottom:0.9rem;">
          <label>Admin Email</label>
          <input id="loginEmail" type="email" required placeholder="admin@thedripvault.com" />
        </div>
        <div style="margin-bottom:1.1rem;">
          <label>Password</label>
          <input id="loginPassword" type="password" required placeholder="••••••••" />
        </div>
        <button class="btn" style="width:100%;" type="submit">Sign In to Admin Portal</button>
      </form>
    </div>

    <div id="dashboard" style="display:none;">
      <div id="globalMsg" class="msg"></div>
      <div class="grid" id="statsGrid"></div>

      <div class="tabs">
        <button class="tab active" onclick="switchTab('products', this)">Products &amp; Pricing</button>
        <button class="tab" onclick="switchTab('addProduct', this)">+ Add Product</button>
        <button class="tab" onclick="switchTab('inventory', this)">Stock &amp; Inventory</button>
        <button class="tab" onclick="switchTab('brands', this)">Brands</button>
        <button class="tab" onclick="switchTab('orders', this)">Orders</button>
      </div>

      <section id="tab-products" class="card">
        <h3 style="margin-top:0;">Manage Products &amp; Prices</h3>
        <div style="overflow-x:auto;">
          <table>
            <thead>
              <tr>
                <th>Code</th><th>Name</th><th>Brand</th><th>Regular ($)</th><th>Discount (%)</th><th>Final ($)</th><th>Stock</th><th>Status</th><th>Actions</th>
              </tr>
            </thead>
            <tbody id="productsBody"></tbody>
          </table>
        </div>
      </section>

      <section id="tab-addProduct" class="card" style="display:none;">
        <h3 style="margin-top:0;">Add New Product</h3>
        <form id="createProductForm" onsubmit="createProduct(event)">
          <div class="form-grid">
            <div><label>Product Name</label><input id="pName" required placeholder="Amiri Silk Bowling Shirt" /></div>
            <div><label>SKU / Code</label><input id="pSku" required placeholder="TDV-AMR-099" /></div>
            <div><label>Brand</label><select id="pBrand" required></select></div>
            <div><label>Category</label><select id="pCategory" required></select></div>
            <div><label>Regular Price (USD)</label><input id="pPrice" type="number" step="0.01" min="0" required /></div>
            <div><label>Discount (%)</label><input id="pDiscount" type="number" min="0" max="100" value="0" /></div>
            <div><label>Initial Stock</label><input id="pStock" type="number" min="0" value="10" required /></div>
            <div><label>Sizes (comma-separated)</label><input id="pSizes" value="S, M, L, XL" required /></div>
            <div><label>Color Name</label><input id="pColor" value="Onyx Black" required /></div>
            <div><label>Color Hex</label><input id="pColorHex" value="#111111" required /></div>
            <div><label>Image URL</label><input id="pImageUrl" placeholder="https://..." /></div>
            <div><label>Or Upload Image</label><input id="pImageFile" type="file" accept="image/*" /></div>
          </div>
          <div style="margin-top:1rem;">
            <label>Description</label>
            <textarea id="pDesc" rows="3" placeholder="Detailed luxury product description..."></textarea>
          </div>
          <div style="display:flex; gap:1.25rem; margin:1rem 0; flex-wrap:wrap; font-size:0.85rem;">
            <label style="display:flex; gap:0.4rem; align-items:center;"><input style="width:auto;" type="checkbox" id="pFeatured" /> Featured</label>
            <label style="display:flex; gap:0.4rem; align-items:center;"><input style="width:auto;" type="checkbox" id="pTrending" /> Trending</label>
            <label style="display:flex; gap:0.4rem; align-items:center;"><input style="width:auto;" type="checkbox" id="pNew" checked /> New Arrival</label>
            <label style="display:flex; gap:0.4rem; align-items:center;"><input style="width:auto;" type="checkbox" id="pBest" /> Best Seller</label>
          </div>
          <button class="btn" id="createProdBtn" type="submit">Create Product</button>
        </form>
      </section>

      <section id="tab-inventory" class="card" style="display:none;">
        <h3 style="margin-top:0;">Variant Stock Management</h3>
        <div style="overflow-x:auto;">
          <table>
            <thead><tr><th>SKU</th><th>Product</th><th>Variant</th><th>Available</th><th>Quantity</th><th>Action</th></tr></thead>
            <tbody id="inventoryBody"></tbody>
          </table>
        </div>
      </section>

      <section id="tab-brands" class="card" style="display:none;">
        <h3 style="margin-top:0;">Brands</h3>
        <form onsubmit="createBrand(event)" class="form-grid" style="margin-bottom:1.25rem;">
          <div><label>Brand Name</label><input id="bName" required placeholder="Rick Owens" /></div>
          <div><label>Origin</label><input id="bOrigin" placeholder="Paris, France" /></div>
          <div><label>Founded</label><input id="bFounded" placeholder="1994" /></div>
          <div><label>Tagline</label><input id="bTagline" placeholder="Architectural luxury" /></div>
          <div style="align-self:end;"><button class="btn" type="submit">+ Add Brand</button></div>
        </form>
        <table><thead><tr><th>Name</th><th>Slug</th><th>Origin</th><th>Status</th></tr></thead><tbody id="brandsBody"></tbody></table>
      </section>

      <section id="tab-orders" class="card" style="display:none;">
        <h3 style="margin-top:0;">Customer Orders</h3>
        <div style="overflow-x:auto;">
          <table>
            <thead><tr><th>Order</th><th>Total ($)</th><th>Payment</th><th>Status</th><th>Update</th></tr></thead>
            <tbody id="ordersBody"></tbody>
          </table>
        </div>
      </section>
    </div>
  </main>

  <script>
    const API = '/api/v1';
    const TOKEN_KEY = 'tdv_admin_token';
    const EMAIL_KEY = 'tdv_admin_email';
    const ORDER_STATUSES = ['Pending','Confirmed','Processing','Shipped','Out for Delivery','Delivered','Cancelled','Returned','Refunded'];

    function token() { return localStorage.getItem(TOKEN_KEY); }
    function notify(text, isErr = false) {
      const el = document.getElementById('globalMsg');
      el.className = 'msg ' + (isErr ? 'err' : 'ok');
      el.textContent = text;
      setTimeout(() => { el.style.display = 'none'; }, 4000);
      el.style.display = 'block';
    }

    async function apiFetch(path, opts = {}) {
      const headers = opts.headers || {};
      if (token()) headers['Authorization'] = 'Bearer ' + token();
      if (!(opts.body instanceof FormData) && !headers['Content-Type']) {
        headers['Content-Type'] = 'application/json';
      }
      const res = await fetch(API + path, { ...opts, headers });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || 'Request failed (' + res.status + ')');
      return data;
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
        if (!['Admin', 'Super Admin'].includes(data.user?.role)) {
          throw new Error('Access denied: Admin privileges required.');
        }
        localStorage.setItem(TOKEN_KEY, data.access_token);
        localStorage.setItem(EMAIL_KEY, data.user.email);
        showDashboard();
      } catch (err) {
        msg.className = 'msg err';
        msg.textContent = err.message;
      }
    }

    function logout() {
      localStorage.removeItem(TOKEN_KEY);
      localStorage.removeItem(EMAIL_KEY);
      document.getElementById('dashboard').style.display = 'none';
      document.getElementById('userBar').style.display = 'none';
      document.getElementById('loginCard').style.display = 'block';
    }

    function switchTab(name, btn) {
      document.querySelectorAll('[id^="tab-"]').forEach(el => el.style.display = 'none');
      document.querySelectorAll('.tab').forEach(el => el.classList.remove('active'));
      document.getElementById('tab-' + name).style.display = 'block';
      btn.classList.add('active');
    }

    async function showDashboard() {
      document.getElementById('loginCard').style.display = 'none';
      document.getElementById('dashboard').style.display = 'block';
      document.getElementById('userBar').style.display = 'flex';
      document.getElementById('adminEmail').textContent = localStorage.getItem(EMAIL_KEY) || '';
      await loadAll();
    }

    async function loadAll() {
      try {
        const [stats, prods, brands, cats, inv, orders] = await Promise.all([
          apiFetch('/admin/stats'),
          apiFetch('/admin/products?page=1&page_size=100'),
          apiFetch('/admin/brands'),
          apiFetch('/admin/categories'),
          apiFetch('/admin/inventory'),
          apiFetch('/admin/orders?limit=50'),
        ]);

        document.getElementById('statsGrid').innerHTML = [
          ['Customers', stats.totalCustomers],
          ['Products', stats.totalProducts],
          ['Brands', stats.totalBrands],
          ['Orders', stats.totalOrders],
          ['Revenue', '$' + Number(stats.totalRevenue || 0).toLocaleString()],
        ].map(([k, v]) => `<div class="stat"><span>${k}</span><strong>${v}</strong></div>`).join('');

        document.getElementById('pBrand').innerHTML = brands.map(b => `<option value="${b.id}">${b.name}</option>`).join('');
        document.getElementById('pCategory').innerHTML = cats.map(c => `<option value="${c.id}">${c.name}</option>`).join('');

        document.getElementById('productsBody').innerHTML = (prods.items || []).map(p => `
          <tr>
            <td>${p.code}</td>
            <td>${p.name}</td>
            <td>${p.brand}</td>
            <td><input class="inline-input" type="number" step="0.01" id="price-${p.code}" value="${p.regularPrice}" /></td>
            <td><input class="inline-input" type="number" min="0" max="100" id="disc-${p.code}" value="${p.discount}" /></td>
            <td>$${p.discountPrice}</td>
            <td>${p.stockQuantity}</td>
            <td>${p.status}</td>
            <td style="white-space:nowrap;">
              <button class="btn btn-sm" onclick="savePrice('${p.code}')">Save Price</button>
              <button class="btn btn-danger btn-sm" onclick="archiveProduct('${p.code}')">Archive</button>
            </td>
          </tr>
        `).join('');

        document.getElementById('inventoryBody').innerHTML = inv.map(i => `
          <tr>
            <td>${i.sku}</td>
            <td>${i.productName}</td>
            <td>${i.size} / ${i.color}</td>
            <td>${i.available}</td>
            <td><input class="inline-input" type="number" min="0" id="inv-${i.variantId}" value="${i.quantity}" /></td>
            <td><button class="btn btn-sm" onclick="saveInventory('${i.variantId}')">Update</button></td>
          </tr>
        `).join('');

        document.getElementById('brandsBody').innerHTML = brands.map(b => `
          <tr><td>${b.name}</td><td>${b.slug}</td><td>${b.origin}</td><td>${b.isActive ? 'Active' : 'Inactive'}</td></tr>
        `).join('');

        document.getElementById('ordersBody').innerHTML = orders.map(o => `
          <tr>
            <td><strong>${o.id}</strong></td>
            <td>$${o.total}</td>
            <td>${o.paymentMethod} (${o.paymentStatus})</td>
            <td><select id="ord-${o.id}">${ORDER_STATUSES.map(s => `<option ${s === o.status ? 'selected' : ''}>${s}</option>`).join('')}</select></td>
            <td><button class="btn btn-sm" onclick="saveOrderStatus('${o.id}')">Save</button></td>
          </tr>
        `).join('');
      } catch (err) {
        notify(err.message, true);
        if (err.message.includes('401') || err.message.includes('403')) logout();
      }
    }

    async function savePrice(code) {
      try {
        const regular_price = Number(document.getElementById('price-' + code).value);
        const discount_percent = Number(document.getElementById('disc-' + code).value);
        await apiFetch('/admin/products/' + encodeURIComponent(code), {
          method: 'PATCH',
          body: JSON.stringify({ regular_price, discount_percent })
        });
        notify('Updated price for ' + code);
        await loadAll();
      } catch (err) { notify(err.message, true); }
    }

    async function archiveProduct(code) {
      try {
        await apiFetch('/admin/products/' + encodeURIComponent(code), { method: 'DELETE' });
        notify('Archived ' + code);
        await loadAll();
      } catch (err) { notify(err.message, true); }
    }

    async function createProduct(e) {
      e.preventDefault();
      const btn = document.getElementById('createProdBtn');
      if (btn) { btn.disabled = true; btn.textContent = 'Creating...'; }
      try {
        let imageUrl = document.getElementById('pImageUrl').value.trim();
        const fileInput = document.getElementById('pImageFile');
        if (fileInput.files.length > 0) {
          const fd = new FormData();
          fd.append('file', fileInput.files[0]);
          fd.append('folder', 'products');
          const up = await apiFetch('/uploads/image', { method: 'POST', body: fd });
          imageUrl = up.url && up.url.startsWith('/') ? (window.location.origin + up.url) : up.url;
        }
        const sku = document.getElementById('pSku').value.trim();
        const sizes = Array.from(new Set(document.getElementById('pSizes').value.split(',').map(s => s.trim()).filter(Boolean)));
        const colorName = document.getElementById('pColor').value.trim();
        const colorHex = document.getElementById('pColorHex').value.trim();
        const stockQty = Number(document.getElementById('pStock').value);

        const variants = sizes.map(sz => ({
          sku: `${sku}-${sz.replace(/[^a-zA-Z0-9]/g, '').toUpperCase()}`,
          size: sz,
          color_name: colorName,
          color_hex: colorHex,
          stock_quantity: stockQty
        }));

        await apiFetch('/admin/products', {
          method: 'POST',
          body: JSON.stringify({
            code: sku,
            sku,
            name: document.getElementById('pName').value.trim(),
            brand_id: document.getElementById('pBrand').value,
            category_id: document.getElementById('pCategory').value,
            description: document.getElementById('pDesc').value.trim(),
            regular_price: document.getElementById('pPrice').value,
            discount_percent: Number(document.getElementById('pDiscount').value || 0),
            is_featured: document.getElementById('pFeatured').checked,
            is_trending: document.getElementById('pTrending').checked,
            is_new_arrival: document.getElementById('pNew').checked,
            is_best_seller: document.getElementById('pBest').checked,
            images: imageUrl ? [imageUrl] : [],
            variants
          })
        });
        document.getElementById('createProductForm').reset();
        notify('Created product ' + sku);
        await loadAll();
      } catch (err) { notify(err.message, true); }
      finally {
        if (btn) { btn.disabled = false; btn.textContent = 'Create Product'; }
      }
    }

    async function saveInventory(variantId) {
      try {
        const quantity = Number(document.getElementById('inv-' + variantId).value);
        await apiFetch('/admin/inventory/' + variantId, {
          method: 'PATCH',
          body: JSON.stringify({ quantity })
        });
        notify('Updated inventory');
        await loadAll();
      } catch (err) { notify(err.message, true); }
    }

    async function createBrand(e) {
      e.preventDefault();
      try {
        await apiFetch('/admin/brands', {
          method: 'POST',
          body: JSON.stringify({
            name: document.getElementById('bName').value.trim(),
            origin: document.getElementById('bOrigin').value.trim(),
            founded: document.getElementById('bFounded').value.trim(),
            tagline: document.getElementById('bTagline').value.trim(),
          })
        });
        e.target.reset();
        notify('Brand added');
        await loadAll();
      } catch (err) { notify(err.message, true); }
    }

    async function saveOrderStatus(orderId) {
      try {
        const status = document.getElementById('ord-' + orderId).value;
        await apiFetch('/admin/orders/' + encodeURIComponent(orderId) + '/status', {
          method: 'PATCH',
          body: JSON.stringify({ status })
        });
        notify('Updated order ' + orderId);
        await loadAll();
      } catch (err) { notify(err.message, true); }
    }

    if (token()) showDashboard();
  </script>
</body>
</html>
"""


@router.get("/admin", response_class=HTMLResponse, include_in_schema=False)
def admin_portal():
    """Serve the backend Admin Management Console UI (API actions require Admin JWT)."""
    return HTMLResponse(content=ADMIN_PORTAL_HTML)
