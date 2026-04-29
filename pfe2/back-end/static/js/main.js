// ==============================================
// Global UI Logic
// ==============================================
document.addEventListener('DOMContentLoaded', () => {
    console.debug('Main.js loaded');

    // ==============================================
    // Sidebar Toggle Functionality
    // ==============================================
    const sidebarToggle = document.getElementById('sidebarToggle');
    const sidebar = document.querySelector('.sidebar');
    const widgetsToggle = document.getElementById('widgetsToggle');
    const widgets = document.querySelector('.widgets');
    const container = document.querySelector('.container');
    
    // Check for saved sidebar state
    const savedSidebarState = localStorage.getItem('edushare-sidebar-collapsed');
    const isCollapsed = savedSidebarState === 'true';
    
    // Initialize sidebar state
    if (sidebar && container) {
        if (isCollapsed) {
            // Sidebar is collapsed (hidden) - show toggle on left
            sidebar.classList.add('collapsed');
            container.classList.add('sidebar-collapsed');
            if (sidebarToggle) {
                sidebarToggle.classList.remove('collapsed');
                sidebarToggle.classList.add('expanded'); // expanded = collapsed sidebar
            }
        } else {
            // Sidebar is expanded (visible) - show toggle on right of sidebar
            if (sidebarToggle) {
                sidebarToggle.classList.add('collapsed'); // collapsed = expanded sidebar
                sidebarToggle.classList.remove('expanded');
            }
        }
    }
    
    // Toggle click handler
    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', () => {
            const isCurrentlyCollapsed = sidebar.classList.contains('collapsed');
            
            if (isCurrentlyCollapsed) {
                // Sidebar was collapsed - now expand (show it)
                sidebar.classList.remove('collapsed');
                container.classList.remove('sidebar-collapsed');
                // Move toggle to right (collapsed class = sidebar visible)
                sidebarToggle.classList.add('collapsed');
                sidebarToggle.classList.remove('expanded');
                localStorage.setItem('edushare-sidebar-collapsed', 'false');
            } else {
                // Sidebar was expanded - now collapse (hide it)
                sidebar.classList.add('collapsed');
                container.classList.add('sidebar-collapsed');
                // Move toggle to left (expanded class = sidebar hidden)
                sidebarToggle.classList.remove('collapsed');
                sidebarToggle.classList.add('expanded');
                localStorage.setItem('edushare-sidebar-collapsed', 'true');
            }
        });
    }

    // ==============================================
    // Right Widgets Toggle Functionality
    // ==============================================
    const savedWidgetsState = localStorage.getItem('edushare-widgets-collapsed');
    const setWidgetsState = (collapsed) => {
        if (!widgets || !widgetsToggle || !container) return;

        widgets.classList.toggle('collapsed', collapsed);
        container.classList.toggle('widgets-collapsed', collapsed);
        widgetsToggle.classList.toggle('visible', !collapsed);
        widgetsToggle.classList.toggle('hidden', collapsed);
        widgetsToggle.setAttribute(
            'title',
            collapsed ? 'Afficher le panneau droit' : 'Masquer le panneau droit'
        );

        const icon = widgetsToggle.querySelector('i');
        if (icon) {
            icon.classList.toggle('fa-chevron-right', !collapsed);
            icon.classList.toggle('fa-chevron-left', collapsed);
        }

        localStorage.setItem('edushare-widgets-collapsed', collapsed ? 'true' : 'false');
    };

    if (widgets && widgetsToggle && container) {
        setWidgetsState(savedWidgetsState === 'true');
        widgetsToggle.addEventListener('click', () => {
            setWidgetsState(!widgets.classList.contains('collapsed'));
        });
    }

    // ==============================================
    // Feed controls: visible on scroll up, hidden on scroll down
    // ==============================================
    const feedControls = document.querySelector('.feed-tabs-container');
    if (feedControls) {
        let lastScrollY = window.scrollY;
        let ticking = false;
        const topRevealLimit = 140;
        const scrollDelta = 8;

        const updateFeedControls = () => {
            const currentScrollY = window.scrollY;
            const difference = currentScrollY - lastScrollY;

            if (currentScrollY <= topRevealLimit) {
                feedControls.classList.remove('feed-controls-hidden');
            } else if (difference > scrollDelta) {
                feedControls.classList.add('feed-controls-hidden');
            } else if (difference < -scrollDelta) {
                feedControls.classList.remove('feed-controls-hidden');
            }

            lastScrollY = Math.max(currentScrollY, 0);
            ticking = false;
        };

        window.addEventListener('scroll', () => {
            if (!ticking) {
                window.requestAnimationFrame(updateFeedControls);
                ticking = true;
            }
        }, { passive: true });
    }

    // ==============================================
    // Theme toggle (dark / light)
    const themeToggle = document.getElementById('themeToggle');
    const themeIcon = document.getElementById('themeIcon');
    const applyThemeIcon = (theme) => {
        if (!themeIcon) return;
        themeIcon.classList.remove('fa-moon', 'fa-sun');
        themeIcon.classList.add(theme === 'dark' ? 'fa-sun' : 'fa-moon');
    };

    const currentTheme = document.documentElement.getAttribute('data-theme') || 'light';
    applyThemeIcon(currentTheme);

    if (themeToggle) {
        themeToggle.addEventListener('click', () => {
            const current = document.documentElement.getAttribute('data-theme') || 'light';
            const next = current === 'dark' ? 'light' : 'dark';
            document.documentElement.setAttribute('data-theme', next);
            localStorage.setItem('edushare-theme', next);
            applyThemeIcon(next);
        });
    }
    
    // Like functionality using data attributes
    document.querySelectorAll('.like-btn').forEach(btn => {
        btn.addEventListener('click', function () {
            if (this.dataset.loading === '1') return;
            this.dataset.loading = '1';
            const pubId = this.getAttribute('data-pub-id');
            fetch(`/like/${pubId}`, { method: 'POST' })
                .then(response => {
                    if (response.redirected) {
                        window.location.href = response.url;
                        return;
                    }
                    return response.json();
                })
                .then(data => {
                    if (!data) return;
                    const icon = this.querySelector('i');
                    const count = this.querySelector('.like-count');
                    count.innerText = data.likes;
                    if (data.liked) {
                        icon.classList.remove('far');
                        icon.classList.add('fas');
                        this.classList.add('liked');
                    } else {
                        icon.classList.remove('fas');
                        icon.classList.add('far');
                        this.classList.remove('liked');
                    }
                })
                .catch(err => console.error('Like error:', err))
                .finally(() => {
                    this.dataset.loading = '0';
                });
        });
    });

    // Comment Section Toggle
    document.querySelectorAll('.comment-toggle-btn').forEach(btn => {
        btn.addEventListener('click', function () {
            const targetId = this.getAttribute('data-target');
            const target = document.getElementById(targetId);
            if (target) {
                // Keep only one publication comment pane open at a time
                document.querySelectorAll('.comments-section.active').forEach(openSection => {
                    if (openSection.id !== targetId) {
                        openSection.classList.remove('active');
                    }
                });
                target.classList.toggle('active');
            }
        });
    });

    // Share publication (copy permalink to clipboard)
    document.querySelectorAll('.share-btn').forEach(btn => {
        btn.addEventListener('click', async function () {
            const targetId = this.getAttribute('data-share-target');
            const shareUrl = `${window.location.origin}${window.location.pathname}#${targetId}`;
            const original = this.innerHTML;
            try {
                if (navigator.clipboard && navigator.clipboard.writeText) {
                    await navigator.clipboard.writeText(shareUrl);
                } else {
                    window.prompt('Copiez ce lien :', shareUrl);
                }
                this.classList.add('shared-ok');
                this.innerHTML = '<i class="fas fa-check"></i> Lien copié';
                setTimeout(() => {
                    this.innerHTML = original;
                    this.classList.remove('shared-ok');
                }, 1400);
            } catch (err) {
                console.error('Share error:', err);
            }
        });
    });

    // Notification Dropdown - FIXED
    const bell = document.getElementById('notifBell');
    const dropdown = document.getElementById('notifDropdown');

    if (bell && dropdown) {
        console.debug('Notification bell found, setting up listener');
        
        bell.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            console.debug('Bell clicked, toggling dropdown');
            dropdown.classList.toggle('active');
        });

        // Close dropdown when clicking anywhere else
        document.addEventListener('click', (e) => {
            if (!bell.contains(e.target) && !dropdown.contains(e.target)) {
                console.debug('Click outside, closing dropdown');
                dropdown.classList.remove('active');
            }
        });
    } else {
        console.debug('Bell or dropdown not found');
    }

    // Chat Auto Scroll
    const chatHistory = document.getElementById('chatHistory');
    if (chatHistory) {
        chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    // Chat File Upload Display
    const fileInput = document.getElementById('file-upload');
    const fileDisplay = document.getElementById('file-name-display');
    if (fileInput && fileDisplay) {
        fileInput.addEventListener('change', function () {
            if (this.files && this.files[0]) {
                fileDisplay.textContent = "Fichier : " + this.files[0].name;
                fileDisplay.style.display = 'block';
            } else {
                fileDisplay.style.display = 'none';
            }
        });
    }

    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.animation = 'slideOut 0.3s ease-out forwards';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });

    // Advanced Search Toggle
    window.toggleAdvancedSearch = function() {
        const dropdown = document.getElementById('advancedSearch');
        if (dropdown) {
            dropdown.classList.toggle('active');
        }
    };
    
    // Close search dropdown when clicking outside
    document.addEventListener('click', (e) => {
        const searchContainer = document.querySelector('.search-container');
        const dropdown = document.getElementById('advancedSearch');
        if (searchContainer && dropdown && !searchContainer.contains(e.target)) {
            dropdown.classList.remove('active');
        }
    });

    // Set active nav link based on current page
    const currentPath = window.location.pathname;
    document.querySelectorAll('.nav-link').forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });
});

// Event listeners pour les boutons de rejet (publications)
document.addEventListener('click', function(e) {
    if (e.target.classList.contains('reject-btn')) {
        const pubId = e.target.dataset.pubId;
        const form = document.getElementById('reject-form-' + pubId);
        if (form) form.style.display = 'block';
    }
    if (e.target.classList.contains('cancel-reject-btn')) {
        const pubId = e.target.dataset.pubId;
        const form = document.getElementById('reject-form-' + pubId);
        if (form) form.style.display = 'none';
    }
    if (e.target.classList.contains('reject-skill-btn')) {
        const skillId = e.target.dataset.skillId;
        const form = document.getElementById('reject-form-' + skillId);
        if (form) form.style.display = 'block';
    }
    if (e.target.classList.contains('cancel-reject-skill-btn')) {
        const skillId = e.target.dataset.skillId;
        const form = document.getElementById('reject-form-' + skillId);
        if (form) form.style.display = 'none';
    }
});
