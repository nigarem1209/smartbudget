// Settings JS
requireAuth();

document.addEventListener('DOMContentLoaded', async () => {
  await loadProfile();
  await loadCards();
});

async function loadProfile() {
  try {
    const u = await API.get('/auth/me/');
    document.getElementById('sidebarName').textContent = u.first_name || u.email.split('@')[0];
    document.getElementById('sidebarAvatar').textContent = (u.first_name || u.email)[0].toUpperCase();
    
    document.getElementById('setAvatar').textContent = (u.first_name || u.email)[0].toUpperCase();
    document.getElementById('setName').textContent = (u.first_name + ' ' + u.last_name).trim() || u.email.split('@')[0];
    document.getElementById('setEmail').textContent = u.email;
    
    document.getElementById('setFirstName').value = u.first_name || '';
    document.getElementById('setLastName').value = u.last_name || '';
    document.getElementById('setPhone').value = u.phone || '';
    if (u.profile) {
       document.getElementById('setCurrency').value = u.profile.currency || 'UZS';
    }
  } catch(e) {}
}

async function updateProfile() {
  const data = {
    first_name: document.getElementById('setFirstName').value,
    last_name: document.getElementById('setLastName').value,
    phone: document.getElementById('setPhone').value,
  };
  try {
    await API.patch('/auth/me/', data);
    alert('✅ Profil saqlandi!');
    location.reload();
  } catch(e) {
    alert('Xato: ' + e.message);
  }
}

async function loadCards() {
  try {
    const cards = await API.get('/auth/cards/');
    const container = document.getElementById('cardsList');
    if (!cards || cards.length === 0) {
       container.innerHTML = '<p class="text-muted small">Kartalar qo\'shilmagan.</p>';
       return;
    }
    container.innerHTML = cards.map(c => `
      <div class="card-glass p-3 mb-2 d-flex align-items-center justify-content-between" style="border-left:4px solid ${c.color || 'var(--accent-primary)'}">
        <div class="d-flex align-items-center gap-3">
           <div style="font-size:1.5rem">${c.card_type === 'visa' ? '💳' : '💳'}</div>
           <div>
              <div style="font-weight:600;font-size:.9rem">${c.card_name}</div>
              <div style="font-size:.75rem;color:var(--text-muted)">${c.card_type.toUpperCase()} · **** ${c.card_number_last4}</div>
           </div>
        </div>
        <div style="font-weight:700;color:var(--text-primary)">${formatMoneyFull(c.balance)}</div>
      </div>
    `).join('');
  } catch(e) {}
}

function showAddCard() {
  new bootstrap.Modal(document.getElementById('addCardModal')).show();
}

async function saveCard() {
  const name = document.getElementById('cardName').value;
  const num = document.getElementById('cardNumber').value;
  const type = document.getElementById('cardType').value;
  const bal = document.getElementById('cardBalance').value;
  
  if (!name || num.length < 4) return alert('Barcha maydonlarni to\'g\'ri to\'ldiring!');
  
  try {
    await API.post('/auth/cards/', {
      card_name: name,
      card_number_last4: num,
      card_type: type,
      balance: bal || 0
    });
    bootstrap.Modal.getInstance(document.getElementById('addCardModal')).hide();
    await loadCards();
    alert('✅ Karta qo\'shildi!');
  } catch(e) {
    alert('Xatolik: ' + e.message);
  }
}

function toggleSidebar(){document.getElementById('sidebar').classList.toggle('mobile-open');document.getElementById('sidebarOverlay').classList.toggle('active');}
function closeSidebar(){document.getElementById('sidebar').classList.remove('mobile-open');document.getElementById('sidebarOverlay').classList.remove('active');}
