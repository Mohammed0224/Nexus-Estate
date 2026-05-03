const API = 'http://localhost:5000/api';
let accessToken = localStorage.getItem('access_token');
let isRegister = false;
let currentPropId = null;

function init() {
    if (accessToken) {
        fetchUserProfile();
        document.getElementById('btn-logout').style.display = 'inline';
        document.getElementById('btn-auth').style.display = 'none';
    }
    fetchProperties();
}

async function fetchUserProfile() {
    const res = await fetch(`${API}/auth/profile`, { headers: { 'Authorization': `Bearer ${accessToken}` } });
    if (res.ok) {
        const data = await res.json();
        document.getElementById('user-display').textContent = data.username;
    }
}

function showModal(id) { document.getElementById(id).style.display = 'flex'; }
function closeModal(id) { document.getElementById(id).style.display = 'none'; }

function toggleAuthMode() {
    isRegister = !isRegister;
    document.getElementById('auth-title').textContent = isRegister ? 'Create Account' : 'Login';
    document.getElementById('auth-submit').textContent = isRegister ? 'Register' : 'Login';
    document.getElementById('auth-toggle').textContent = isRegister ? 'Already have an account?' : 'Create account';
    document.getElementById('auth-username').style.display = isRegister ? 'block' : 'none';
}

async function handleAuth() {
    const email = document.getElementById('auth-email').value;
    const password = document.getElementById('auth-password').value;
    const username = document.getElementById('auth-username').value;
    const endpoint = isRegister ? 'register' : 'login';
    
    const body = isRegister ? { email, password, username } : { email, password };
    const res = await fetch(`${API}/auth/${endpoint}`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body)
    });
    
    if (res.ok) {
        const data = await res.json();
        if (!isRegister) {
            accessToken = data.access_token;
            localStorage.setItem('access_token', accessToken);
            localStorage.setItem('refresh_token', data.refresh_token);
            init();
        }
        closeModal('auth-modal');
    } else {
        alert(await res.text());
    }
}

async function logout() {
    localStorage.removeItem('access_token');
    accessToken = null;
    document.getElementById('btn-logout').style.display = 'none';
    document.getElementById('btn-auth').style.display = 'inline';
    document.getElementById('user-display').textContent = 'Guest';
    alert('Logged out');
}

function router(view) {
    document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
    document.getElementById(`view-${view}`).classList.add('active');
    if (view === 'home') fetchProperties();
}

async function fetchProperties() {
    const params = new URLSearchParams({
        search: document.getElementById('search').value,
        listing_type: document.getElementById('listing-type').value,
        min_price: document.getElementById('min-price').value,
        max_price: document.getElementById('max-price').value,
        sort: document.getElementById('sort').value
    });
    
    const res = await fetch(`${API}/properties?${params}`);
    const props = await res.json();
    const grid = document.getElementById('property-grid');
    grid.innerHTML = props.map(p => `
        <div class="card" onclick="openDetail('${p.id}')">
            <img src="${p.primary_image || 'https://via.placeholder.com/300'}" alt="${p.title}">
            <div class="card-body">
                <h3>${p.title}</h3>
                <p>$${p.price.toLocaleString()} • ${p.listing_type}</p>
                <div class="meta"><span>👁 ${p.view_count}</span><span>💬 ${p.comment_count}</span></div>
            </div>
        </div>
    `).join('');
}

async function openDetail(id) {
    currentPropId = id;
    router('detail');
    const res = await fetch(`${API}/properties/${id}`);
    const p = await res.json();
    
    document.getElementById('detail-content').innerHTML = `
        <div style="display:flex;gap:2rem;flex-wrap:wrap;">
            <img src="${p.images.find(i=>i.primary)?.url || p.images[0]?.url}" style="max-width:400px;border-radius:16px;">
            <div>
                <h2>${p.title}</h2>
                <h1 style="color:var(--accent)">$${p.price.toLocaleString()}</h1>
                <p>${p.location_name} • ${p.listing_type} • ${p.bedrooms}bd / ${p.bathrooms}ba</p>
                <p style="margin-top:1rem;color:#94a3b8">${p.description}</p>
                <p style="margin-top:1rem">Owner: ${p.owner.username}</p>
            </div>
        </div>
    `;
    
    const cRes = await fetch(`${API}/comments/${id}`);
    const comments = await cRes.json();
    renderComments(comments);
}

function renderComments(comments) {
    const container = document.getElementById('comments-list');
    const html = comments.map(c => `
        <div class="comment">
            <div class="author">${c.author.username}</div>
            <p>${c.content}</p>
            ${c.replies.length ? `<div class="replies">${c.replies.map(r => `<div class="comment"><div class="author">${r.author.username}</div><p>${r.content}</p></div>`).join('')}</div>` : ''}
        </div>
    `).join('');
    container.innerHTML = html;
}

async function postComment() {
    const text = document.getElementById('comment-text').value;
    if (!text) return;
    const res = await fetch(`${API}/comments/${currentPropId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${accessToken}` },
        body: JSON.stringify({ content: text })
    });
    if (res.ok) {
        document.getElementById('comment-text').value = '';
        openDetail(currentPropId);
    }
}

async function uploadProperty() {
    const formData = new FormData();
    formData.append('title', document.getElementById('add-title').value);
    formData.append('description', document.getElementById('add-desc').value);
    formData.append('price', document.getElementById('add-price').value);
    formData.append('location_name', document.getElementById('add-location').value);
    formData.append('listing_type', document.getElementById('add-listing').value);
    formData.append('property_type', 'House');
    formData.append('bedrooms', 3);
    formData.append('bathrooms', 2);
    formData.append('category_id', '1');
    
    for (let file of document.getElementById('add-images').files) {
        formData.append('images', file);
    }
    
    const res = await fetch(`${API}/properties`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${accessToken}` },
        body: formData
    });
    
    if (res.ok) { alert('Published!'); router('home'); }
    else alert('Upload failed');
}

window.onclick = (e) => { if (e.target.classList.contains('modal')) e.target.style.display = 'none'; };
init();