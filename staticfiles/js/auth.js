// =======================
// Authentication
// =======================

async function login() {
  const username = document.getElementById('loginUsername').value;
  const password = document.getElementById('loginPassword').value;

  if (!username || !password) {
    alert('⚠️ Please enter both username and password');
    return;
  }

  try {
    const resp = await fetch('/api/auth/login/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password })
    });

    const data = await resp.json();

    if (!resp.ok) throw new Error(data.detail || "Login failed");

    window.setTokens(data.access, data.refresh);
    localStorage.setItem('user', JSON.stringify(data.user));

    updateAuthUI();
    closeAuthModal();
    showNotification('✅ Login successful!', 'success');

  } catch (error) {
    showNotification('❌ ' + error.message, 'error');
  }
}

async function register() {
  const username = document.getElementById('registerUsername').value;
  const email = document.getElementById('registerEmail').value;
  const password = document.getElementById('registerPassword').value;
  const educationLevel = document.getElementById('registerEducationLevel').value;

  if (!username || !email || !password || !educationLevel) {
    alert('⚠️ Please fill in all required fields');
    return;
  }

  try {
    const resp = await fetch('/api/auth/register/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username,
        email,
        password,
        education_level: educationLevel
      })
    });

    const data = await resp.json();
    if (!resp.ok) {
      const errMsg = data.errors
        ? JSON.stringify(data.errors)
        : data.detail || "Registration failed";
      throw new Error(errMsg);
    }

    window.setTokens(data.access, data.refresh);
    localStorage.setItem('user', JSON.stringify(data.user));

    updateAuthUI();
    closeAuthModal();
    showNotification('🎉 Registration successful!', 'success');

  } catch (error) {
    showNotification('❌ ' + error.message, 'error');
  }
}


function logout() {
  window.clearTokens();
  localStorage.removeItem('user');
  updateAuthUI();
  showNotification('👋 Logged out successfully', 'info');
}

function updateAuthUI() {
  const authButtons = document.getElementById('authButtons');
  const userInfo = document.getElementById('userInfo');
  const welcomeMessage = document.getElementById('welcomeMessage');
  const savedUser = localStorage.getItem('user');

  if (savedUser) {
    const user = JSON.parse(savedUser);
    authButtons.classList.add('hidden');
    userInfo.classList.remove('hidden');
    welcomeMessage.textContent = `Welcome, ${user.username}!`;
  } else {
    authButtons.classList.remove('hidden');
    userInfo.classList.add('hidden');
  }
}

// =======================
// Authentication UI Helpers
// =======================

function showAuthModal() {
  const modal = document.getElementById("authModal");
  if (modal) modal.showModal();
}

function closeAuthModal() {
  const modal = document.getElementById("authModal");
  if (modal) modal.close();
}

function showLoginForm() {
  document.getElementById("loginForm").classList.remove("hidden");
  document.getElementById("registerForm").classList.add("hidden");
}

function showRegisterForm() {
  document.getElementById("registerForm").classList.remove("hidden");
  document.getElementById("loginForm").classList.add("hidden");
}
