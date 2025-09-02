
   // Role:
   // you are an expect in software web mangemn

        // Authentication functions
         // Authentication functions
        function showAuthModal() {
            document.getElementById('authModal').classList.add('active');
            showLoginForm();
        }

        function closeAuthModal() {
            document.getElementById('authModal').classList.remove('active');
        }

        function showLoginForm() {
            document.getElementById('loginForm').classList.remove('hidden');
            document.getElementById('registerForm').classList.add('hidden');
        }

        function showRegisterForm() {
            document.getElementById('loginForm').classList.add('hidden');
            document.getElementById('registerForm').classList.remove('hidden');
        }
        async function login() {
            const username = document.getElementById('loginUsername').value;
            const password = document.getElementById('loginPassword').value;

            if (!username || !password) {
                alert('Please enter both username and password');
                return;
            }

            try {
                // Simulate API call
                const response = await simulateAPICall('/api/auth/login/', {
                    username: username,
                    password: password
                });

                if (response.success) {
                    currentUser = response.user;
                    localStorage.setItem('user', JSON.stringify(currentUser));
                    localStorage.setItem('access_token', response.access_token);
                    
                    updateAuthUI();
                    closeAuthModal();
                    updateStats();
                    showNotification('Login successful!', 'success');
                } else {
                    showNotification('Login failed: ' + response.message, 'error');
                }
            } catch (error) {
                showNotification('Login error: ' + error.message, 'error');
            }
        }

        async function register() {
            const username = document.getElementById('registerUsername').value;
            const email = document.getElementById('registerEmail').value;
            const password = document.getElementById('registerPassword').value;
            const educationLevel = document.getElementById('registerEducationLevel').value;

            if (!username || !email || !password) {
                alert('Please fill in all required fields');
                return;
            }

            try {
                // Simulate API call
                const response = await simulateAPICall('/api/auth/register/', {
                    username: username,
                    email: email,
                    password: password,
                    education_level: educationLevel
                });

                if (response.success) {
                    currentUser = response.user;
                    localStorage.setItem('user', JSON.stringify(currentUser));
                    localStorage.setItem('access_token', response.access_token);
                    
                    updateAuthUI();
                    closeAuthModal();
                    updateStats();
                    showNotification('Registration successful!', 'success');
                } else {
                    showNotification('Registration failed: ' + response.message, 'error');
                }
            } catch (error) {
                showNotification('Registration error: ' + error.message, 'error');
            }
        }

        function logout() {
            currentUser = null;
            localStorage.removeItem('user');
            localStorage.removeItem('access_token');
            updateAuthUI();
            updateStats();
            showNotification('Logged out successfully', 'info');
        }

        function updateAuthUI() {
            const authButtons = document.getElementById('authButtons');
            const userInfo = document.getElementById('userInfo');
            const welcomeMessage = document.getElementById('welcomeMessage');

            if (currentUser) {
                authButtons.classList.add('hidden');
                userInfo.classList.remove('hidden');
                welcomeMessage.textContent = `Welcome, ${currentUser.username}!`;
            } else {
                authButtons.classList.remove('hidden');
                userInfo.classList.add('hidden');
            }
        }

        function loadUserData() {
            const savedUser = localStorage.getItem('user');
            if (savedUser) {
                currentUser = JSON.parse(savedUser);
                updateAuthUI();
            }
        }
        
        function showNotification(message, type = 'info') {
            const notification = document.createElement('div');
            notification.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                padding: 1rem 1.5rem;
                background: ${type === 'success' ? 'var(--success)' : 
                           type === 'error' ? 'var(--danger)' : 'var(--info)'};
                color: white;
                border-radius: 8px;
                z-index: 3000;
                animation: slideIn 0.3s ease-out;
            `;
            notification.textContent = message;
            
            document.body.appendChild(notification);
            
            setTimeout(() => {
                notification.remove();
            }, 3000);
        }

        // Simulation functions (replace with actual API calls)
        async function simulateAPICall(url, data) {
            await new Promise(resolve => setTimeout(resolve, 1000)); // Simulate network delay
            
            if (url.includes('login')) {
                if (data.username === 'demo' && data.password === 'demo') {
                    return {
                        success: true,
                        user: { id: 1, username: 'demo', email: 'demo@example.com', education_level: 'secondary' },
                        access_token: 'demo-token'
                    };
                }
                return { success: false, message: 'Invalid credentials' };
            }
            
            if (url.includes('register')) {
                return {
                    success: true,
                    user: { id: 2, username: data.username, email: data.email, education_level: data.education_level },
                    access_token: 'new-user-token'
                };
            }
            
            return { success: true };
        }

