let authMode = 'login';
let currentUser = localStorage.getItem('trustlens_user') || '';

function encodeUTF8Base64(str) {
  const bytes = new TextEncoder().encode(str);
  let bin = '';
  bytes.forEach(b => bin += String.fromCharCode(b));
  return btoa(bin);
}

function showView(viewId) {
  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  document.getElementById(viewId).classList.add('active');
}

function updateNav() {
  if (currentUser) {
    document.getElementById('navGuest').style.display = 'none';
    document.getElementById('navUser').style.display = 'flex';
    document.getElementById('userBadge').innerText = currentUser;
    loadHistory();
  } else {
    document.getElementById('navGuest').style.display = 'flex';
    document.getElementById('navUser').style.display = 'none';
  }
}

function startNow() {
  if (currentUser) showView('dashView');
  else openAuth('login');
}

function openAuth(mode) {
  authMode = mode;
  document.getElementById('authError').innerText = '';
  document.getElementById('authTitle').innerText = mode === 'login' ? 'Login to TrustLens AI' : 'Create Your Account';
  document.getElementById('authSubmitBtn').innerText = mode === 'login' ? 'Login' : 'Sign Up';
  document.getElementById('authSwitchText').innerHTML = mode === 'login'
    ? `Don't have an account? <a onclick="openAuth('signup')">Create one</a>`
    : `Already have an account? <a onclick="openAuth('login')">Login here</a>`;
  showView('authView');
}

async function submitAuth() {
  const user = document.getElementById('authUser').value.trim();
  const pass = document.getElementById('authPass').value.trim();
  if (!user || !pass) {
    document.getElementById('authError').innerText = "Please enter both username and password.";
    return;
  }
  const payload = `${authMode}|${encodeUTF8Base64(user)}|${encodeUTF8Base64(pass)}`;
  const res = await fetch('/api/auth', { method: 'POST', body: payload });
  const data = await res.json();

  if (data.status === 'OK') {
    currentUser = data.message;
    localStorage.setItem('trustlens_user', currentUser);
    document.getElementById('authUser').value = '';
    document.getElementById('authPass').value = '';
    updateNav();
    showView('dashView');
  } else {
    document.getElementById('authError').innerText = data.message;
  }
}

function logout() {
  currentUser = '';
  localStorage.removeItem('trustlens_user');
  document.getElementById('results').style.display = 'none';
  updateNav();
  showView('homeView');
}

async function loadHistory() {
  if (!currentUser) return;
  const res = await fetch('/api/history', { method: 'POST', body: encodeUTF8Base64(currentUser) });
  const list = await res.json();
  renderHistory(list);
}

function renderHistory(list) {
  const tbody = document.getElementById('historyBody');
  if (!list || list.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5" class="muted">No saved scans yet.</td></tr>`;
    return;
  }
  tbody.innerHTML = list.map(item => `
    <tr>
      <td>${item.time}</td>
      <td>${item.category}</td>
      <td><strong>${item.score}</strong></td>
      <td>${item.verdict}</td>
      <td>${item.spam}</td>
    </tr>
  `).join('');
}

const imageInput = document.getElementById('imageInput');
const preview = document.getElementById('preview');
imageInput.onchange = () => {
  const file = imageInput.files[0];
  if (file) {
    preview.src = URL.createObjectURL(file);
    preview.style.display = 'block';
  }
};

function loadSample() {
  document.getElementById('category').value = "running shoe";
  document.getElementById('reviews').value = [
    "Best product ever buy now amazing 100% wow super!",
    "Best product ever buy now amazing 100% wow super!",
    "Super fast delivery great item must buy today awesome",
    "Comfortable sole for morning jogs, though laces are a bit short.",
    "Good cushioning and lightweight fit after two weeks of daily use."
  ].join("\n");
}

async function analyze() {
  const file = imageInput.files[0];
  const reviews = document.getElementById('reviews').value.trim();
  const category = document.getElementById('category').value.trim();

  if (!file || !reviews) {
    alert("Please select a product image and enter at least one review.");
    return;
  }

  const btn = document.getElementById('analyzeBtn');
  const loader = document.getElementById('scanLoader');
  btn.innerText = "Running C++ & Python AI...";
  btn.disabled = true;
  loader.style.display = 'block';

  const reader = new FileReader();
  reader.onload = async () => {
    const imgB64 = reader.result.split(',')[1];
    const payload = `${encodeUTF8Base64(currentUser)}|${encodeUTF8Base64(category)}|${encodeUTF8Base64(reviews)}|${imgB64}`;

    const res = await fetch('/api/analyze', { method: 'POST', body: payload });
    const data = await res.json();

    document.getElementById('results').style.display = 'block';

    // Animated Circular Gauge & Verdict
    const score = parseInt(data.TRUST_SCORE || 0);
    const color = score >= 70 ? '#4ade80' : (score >= 40 ? '#facc15' : '#f87171');
    const trustBox = document.getElementById('trustDisplay');
    trustBox.innerText = score >= 70 ? 'High Authenticity Verified' : (score >= 40 ? 'Moderate Risk Detected' : 'High Fraud Risk Flagged');
    trustBox.style.color = color;

    const arc = document.getElementById('gaugeArc');
    arc.style.stroke = color;
    arc.setAttribute('stroke-dasharray', `${score}, 100`);
    document.getElementById('gaugeText').textContent = `${score}%`;
    document.getElementById('reportMeta').innerText = `Scanned by ${currentUser || 'Guest'} • ${new Date().toLocaleString()}`;

    // Forensics Metrics
    document.getElementById('detObj').innerText = data.DETECTED_OBJECT || '-';
    document.getElementById('catMatch').innerText = data.CATEGORY_MATCH || '-';
    document.getElementById('blurScore').innerText = data.BLUR_SCORE || '-';
    document.getElementById('elaScore').innerText = data.ELA_SCORE || '-';
    document.getElementById('imgVerdict').innerText = data.IMAGE_VERDICT || '-';
    document.getElementById('totRev').innerText = data.TOTAL_REVIEWS || '-';
    document.getElementById('dupRate').innerText = data.DUPLICATE_RATE || '-';
    document.getElementById('topWord').innerText = data.TOP_SPAM_WORD || '-';
    document.getElementById('sentPat').innerText = data.SENTIMENT_PATTERN || '-';
    document.getElementById('fakeCount').innerText = data.FAKE_COUNT || '-';
    document.getElementById('gptSummary').innerText = data.GPT_VERDICT || '-';

    if (data.HISTORY) renderHistory(data.HISTORY);

    btn.innerText = "Analyze Authenticity";
    btn.disabled = false;
    loader.style.display = 'none';
  };
  reader.readAsDataURL(file);
}

updateNav();
