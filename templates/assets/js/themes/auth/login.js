document.addEventListener('DOMContentLoaded', function() {
            const loginForm = document.getElementById('loginForm');
            const loginBtn = document.getElementById('loginBtn');

            // =====================================================
            // Loading state on form submit
            // =====================================================
            loginForm.addEventListener('submit', function(e) {
                // Check if form is valid
                if (!loginForm.checkValidity()) {
                    return;
                }

                // Show loading state
                loginBtn.classList.add('loading');
                loginBtn.disabled = true;

                // Optional: Hide any previous alerts
                const alerts = document.querySelectorAll('.login-alert');
                alerts.forEach(alert => alert.style.display = 'none');
            });

            // =====================================================
            // Auto-dismiss alerts after 5 seconds
            // =====================================================
            const alerts = document.querySelectorAll('.login-alert');
            alerts.forEach(alert => {
                setTimeout(function() {
                    alert.style.opacity = '0';
                    alert.style.transition = 'opacity 0.5s ease';
                    setTimeout(function() {
                        alert.style.display = 'none';
                    }, 500);
                }, 5000);
            });

            // =====================================================
            // Remove loading state if back button is pressed
            // =====================================================
            window.addEventListener('pageshow', function(event) {
                if (event.persisted) {
                    loginBtn.classList.remove('loading');
                    loginBtn.disabled = false;
                }
            });

            // =====================================================
            // Keyboard shortcut: press Ctrl+Enter to submit
            // =====================================================
            document.addEventListener('keydown', function(e) {
                if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
                    const form = document.getElementById('loginForm');
                    if (form) {
                        form.submit();
                    }
                }
            });

            // =====================================================
            // Show password toggle (optional)
            // =====================================================
            // Add toggle visibility if needed
            const passwordInput = document.getElementById('password');

            // You can add a toggle button here if desired
            // Example: Create toggle button dynamically
            const toggleBtn = document.createElement('button');
            toggleBtn.type = 'button';
            toggleBtn.className = 'password-toggle';
            toggleBtn.innerHTML = '<span class="material-symbols-rounded" style="font-size:20px;">visibility_off</span>';
            toggleBtn.style.cssText = `
                        position: absolute;
                        right: 14px;
                        top: 50%;
                        transform: translateY(-50%);
                        background: none;
                        border: none;
                        color: rgba(255,255,255,0.3);
                        cursor: pointer;
                        padding: 4px;
                        transition: color 0.3s ease;
                    `;

            // Only add if we're not on a touch device (optional)
            if ('ontouchstart' in window === false) {
                const wrapper = passwordInput.closest('.input-wrapper');
                if (wrapper) {
                    wrapper.style.position = 'relative';
                    wrapper.appendChild(toggleBtn);

                    toggleBtn.addEventListener('click', function() {
                        const isPassword = passwordInput.type === 'password';
                        passwordInput.type = isPassword ? 'text' : 'password';
                        toggleBtn.innerHTML = isPassword
                            ? '<span class="material-symbols-rounded" style="font-size:20px;">visibility</span>'
                            : '<span class="material-symbols-rounded" style="font-size:20px;">visibility_off</span>';
                        toggleBtn.style.color = isPassword ? '#6366f1' : 'rgba(255,255,255,0.3)';
                    });
                }
            }
        });
