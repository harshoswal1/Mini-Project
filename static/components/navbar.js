class CustomNavbar extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
  }

  connectedCallback() {
    this.shadowRoot.innerHTML = `
      <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        nav {
          background: white;
          border-bottom: 1px solid #e5e7eb;
          padding: 1rem 2rem;
        }

        .nav-container {
          max-width: 1280px;
          margin: 0 auto;
          display: flex;
          justify-content: space-between;
          align-items: center;
        }

        .logo {
          font-family: 'Playfair Display', serif;
          font-size: 1.5rem;
          font-weight: 700;
          color: #000;
          text-decoration: none;
        }

        .nav-links {
          display: flex;
          gap: 2rem;
          align-items: center;
        }

        .nav-link {
          position: relative;
          color: #6b7280;
          text-decoration: none;
          padding: 0.5rem 0;
          transition: color 0.3s;
        }

        .nav-link:hover {
          color: #000;
        }

        .nav-link.active {
          color: #000;
          font-weight: 500;
        }

        .nav-link.active::after {
          content: '';
          position: absolute;
          bottom: 0;
          left: 0;
          width: 100%;
          height: 2px;
          background-color: #000;
        }

        .nav-actions {
          display: flex;
          gap: 1.5rem;
          align-items: center;
        }

        .nav-actions a {
          position: relative;
          color: #000;
          text-decoration: none;
          display: flex;
          align-items: center;
          gap: 0.5rem;
          cursor: pointer;
        }

        .nav-actions a:hover {
          opacity: 0.7;
        }

        /* SVG icon styling */
        .icon {
          width: 20px;
          height: 20px;
          stroke: currentColor;
          stroke-width: 2;
          stroke-linecap: round;
          stroke-linejoin: round;
          fill: none;
        }

        .cart-count {
          position: absolute;
          top: -0.5rem;
          right: -0.7rem;
          min-width: 1.1rem;
          height: 1.1rem;
          padding: 0 0.25rem;
          border-radius: 999px;
          background: #000;
          color: #fff;
          font-size: 0.7rem;
          line-height: 1.1rem;
          text-align: center;
          display: none;
        }
      </style>

      <nav>
        <div class="nav-container">
          <a href="/index.html" class="logo">CLOTHIFY</a>

          <div class="nav-links">
            <a href="/index.html" class="nav-link" data-page="index">Home</a>
            <a href="/products.html" class="nav-link" data-page="products">Shop</a>
            <a href="/products.html?category=Men" class="nav-link" data-page="men">Men</a>
            <a href="/products.html?category=Women" class="nav-link" data-page="women">Women</a>
            <a href="/products.html?category=Kids" class="nav-link" data-page="kids">Kids</a>
          </div>

          <div class="nav-actions">
            <a href="/user-profile.html" id="profile-link" style="display: none;" title="Account">
              <svg class="icon" viewBox="0 0 24 24">
                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
                <circle cx="12" cy="7" r="4"></circle>
              </svg>
            </a>
            
            <a href="/login.html" id="login-link" title="Login">
              <svg class="icon" viewBox="0 0 24 24">
                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
                <circle cx="12" cy="7" r="4"></circle>
              </svg>
            </a>
            
            <a href="/cart.html" title="Cart">
              <svg class="icon" viewBox="0 0 24 24">
                <path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"></path>
                <line x1="3" y1="6" x2="21" y2="6"></line>
                <path d="M16 10a4 4 0 0 1-8 0"></path>
              </svg>
              <span id="cart-count" class="cart-count">0</span>
            </a>
            
            <a href="/my-orders.html" id="orders-link" style="display: none;" title="Orders">
              <svg class="icon" viewBox="0 0 24 24">
                <line x1="16.5" y1="9.4" x2="7.5" y2="4.21"></line>
                <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"></path>
                <polyline points="3.27 6.96 12 12.01 20.73 6.96"></polyline>
                <line x1="12" y1="22.08" x2="12" y2="12"></line>
              </svg>
            </a>
            
            <a href="/index.html" id="logout-btn" style="display: none;" title="Logout">
              <svg class="icon" viewBox="0 0 24 24">
                <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path>
                <polyline points="16 17 21 12 16 7"></polyline>
                <line x1="21" y1="12" x2="9" y2="12"></line>
              </svg>
            </a>
          </div>
        </div>
      </nav>
    `;

    // Highlight active page
    const currentPath = window.location.pathname;
    const currentParams = new URLSearchParams(window.location.search);
    const currentCategory = currentParams.get('category');
    const links = this.shadowRoot.querySelectorAll('.nav-link');

    links.forEach(link => {
      const page = link.getAttribute('data-page');
      const href = link.getAttribute('href');
      let isActive = false;

      // Home page
      if (page === 'index' && (currentPath === '/' || currentPath.includes('index.html'))) {
        isActive = true;
      }
      
      // Shop page (no category)
      else if (page === 'products' && currentPath.includes('products.html') && !currentCategory) {
        isActive = true;
      }
      
      // Category pages (Men, Women, Kids)
      else if (currentCategory && href.includes(`category=${currentCategory}`)) {
        isActive = true;
      }

      if (isActive) {
        link.classList.add('active');
      } else {
        link.classList.remove('active');
      }
    });

    // Check login status
    this.checkLoginStatus();

    // Setup logout
    const logoutBtn = this.shadowRoot.getElementById('logout-btn');
    logoutBtn?.addEventListener('click', this.handleLogout.bind(this));
  }

  async checkLoginStatus() {
    try {
      const response = await fetch('/api/cart');
      const loginLink = this.shadowRoot.getElementById('login-link');
      const profileLink = this.shadowRoot.getElementById('profile-link');
      const logoutBtn = this.shadowRoot.getElementById('logout-btn');
      const ordersLink = this.shadowRoot.getElementById('orders-link');
      
      if (response.ok) {
        // User is logged in
        loginLink.style.display = 'none';
        profileLink.style.display = 'flex';
        logoutBtn.style.display = 'flex';
        ordersLink.style.display = 'flex';
        this.updateCartCount(await response.json());
      } else {
        // User is not logged in
        loginLink.style.display = 'flex';
        profileLink.style.display = 'none';
        logoutBtn.style.display = 'none';
        ordersLink.style.display = 'none';
        this.updateCartCount([]);
      }
    } catch (error) {
      // Error or not logged in - show login option
      const loginLink = this.shadowRoot.getElementById('login-link');
      const profileLink = this.shadowRoot.getElementById('profile-link');
      const logoutBtn = this.shadowRoot.getElementById('logout-btn');
      const ordersLink = this.shadowRoot.getElementById('orders-link');
      
      loginLink.style.display = 'flex';
      profileLink.style.display = 'none';
      logoutBtn.style.display = 'none';
      ordersLink.style.display = 'none';
      this.updateCartCount([]);
    }
  }

  updateCartCount(items = []) {
    const countEl = this.shadowRoot.getElementById('cart-count');
    if (!countEl) return;
    const count = items.reduce((sum, item) => sum + Number(item.quantity || 0), 0);
    countEl.textContent = count;
    countEl.style.display = count > 0 ? 'inline-block' : 'none';
  }

  async handleLogout(e) {
    e.preventDefault();
    try {
      await fetch('/api/logout', { method: 'POST' });
      window.location.href = '/index.html';
    } catch (error) {
      console.error('Logout failed:', error);
      alert('Logout failed. Please try again.');
    }
  }
}

customElements.define('custom-navbar', CustomNavbar);

window.updateNavbarCartCount = async function updateNavbarCartCount() {
  const navbar = document.querySelector('custom-navbar');
  if (!navbar || typeof navbar.checkLoginStatus !== 'function') return;
  await navbar.checkLoginStatus();
};
