class AdminNavbar extends HTMLElement {
    constructor() {
        super();
        this.attachShadow({ mode: 'open' });
    }

    connectedCallback() {
        this.render();
        this.checkLoginStatus();
    }

    render() {
        this.shadowRoot.innerHTML = `
            <style>
                * { margin: 0; padding: 0; box-sizing: border-box; }
                nav {
                    background: white;
                    border-bottom: 1px solid #e5e5e5;
                    padding: 1rem 2rem;
                    position: sticky;
                    top: 0;
                    z-index: 100;
                }
                .nav-container {
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    max-width: 1280px;
                    margin: 0 auto;
                }
                .logo {
                    font-family: 'Playfair Display', serif;
                    font-size: 1.75rem;
                    font-weight: 700;
                    color: #000;
                    text-decoration: none;
                }
                .nav-links {
                    display: flex;
                    gap: 2rem;
                    align-items: center;
                    list-style: none;
                }
                .nav-links a {
                    color: #333;
                    text-decoration: none;
                    font-weight: 500;
                    transition: color 0.3s;
                }
                .nav-links a:hover {
                    color: #d4a373;
                }
                .nav-actions {
                    display: flex;
                    gap: 1.5rem;
                    align-items: center;
                }
                .nav-actions a, .nav-actions button {
                    display: flex;
                    align-items: center;
                    gap: 0.25rem;
                    color: #333;
                    text-decoration: none;
                    background: none;
                    border: none;
                    cursor: pointer;
                    font-size: 1rem;
                    transition: color 0.3s;
                }
                .nav-actions a:hover, .nav-actions button:hover {
                    color: #d4a373;
                }
                .admin-badge {
                    background: #3b82f6;
                    color: white;
                    padding: 0.25rem 0.75rem;
                    border-radius: 9999px;
                    font-size: 0.75rem;
                    font-weight: 600;
                }
            </style>
            
            <nav>
                <div class="nav-container">
                    <a href="/admin.html" class="logo">CLOTHIFY ADMIN</a>
                    
                    <ul class="nav-links">
                        <li><a href="/admin.html">Dashboard</a></li>
                        <li><a href="/admin-orders.html">Orders</a></li>
                        <li><a href="/admin-products.html">Products</a></li>
                        <li><a href="/admin-users.html">Users</a></li>
                    </ul>
                    
                    <div class="nav-actions">
                        <span class="admin-badge">ADMIN</span>
                        <a href="/index.html" title="View Store">
                            <i data-feather="external-link"></i>
                            <span class="text-sm hidden md:inline">View Store</span>
                        </a>
                        <button id="logout-btn" title="Logout">
                            <i data-feather="log-out"></i>
                            <span class="text-sm hidden md:inline">Logout</span>
                        </button>
                    </div>
                </div>
            </nav>
        `;

        // Initialize feather icons
        if (window.feather) {
            window.feather.replace();
        }

        // Logout functionality
        this.shadowRoot.getElementById('logout-btn').addEventListener('click', async () => {
            try {
                await fetch('/api/logout', { method: 'POST' });
                window.location.href = '/login.html';
            } catch (error) {
                console.error('Logout error:', error);
            }
        });
    }

    async checkLoginStatus() {
        try {
            const response = await fetch('/api/admin/stats');
            if (!response.ok) {
                window.location.href = '/login.html';
            }
        } catch (error) {
            window.location.href = '/login.html';
        }
    }
}

customElements.define('admin-navbar', AdminNavbar);
