class CustomFooter extends HTMLElement {
  connectedCallback() {
    this.attachShadow({ mode: 'open' });
    this.shadowRoot.innerHTML = `
      <style>
        :host {
          display: block;
          background: #111;
          color: white;
          padding: 4rem 2rem;
          font-family: 'Poppins', sans-serif;
        }
        .footer-container {
          max-width: 1440px;
          margin: 0 auto;
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
          gap: 3rem;
        }
        .footer-logo {
          font-family: 'Playfair Display', serif;
          font-size: 1.8rem;
          font-weight: 700;
          margin-bottom: 1.5rem;
          display: block;
        }
        .footer-about p {
          color: #aaa;
          line-height: 1.6;
          margin-bottom: 1.5rem;
        }
        .social-links {
          display: flex;
          gap: 1rem;
        }
        .social-links a {
          color: white;
          transition: color 0.3s;
        }
        .social-links a:hover {
          color: #d4a373;
        }
        .footer-heading {
          font-size: 1.2rem;
          font-weight: 600;
          margin-bottom: 1.5rem;
          color: white;
        }
        .footer-links {
          display: flex;
          flex-direction: column;
          gap: 0.8rem;
        }
        .footer-links a {
          color: #aaa;
          text-decoration: none;
          transition: color 0.3s;
        }
        .footer-links a:hover {
          color: #d4a373;
        }
        .newsletter p {
          color: #aaa;
          margin-bottom: 1rem;
        }
        .newsletter-form {
          display: flex;
        }
        .newsletter-form input {
          flex: 1;
          padding: 0.75rem;
          border: none;
          outline: none;
        }
        .newsletter-form button {
          background: #d4a373;
          color: white;
          border: none;
          padding: 0 1rem;
          cursor: pointer;
          transition: background 0.3s;
        }
        .newsletter-form button:hover {
          background: #c1915e;
        }
        .copyright {
          max-width: 1440px;
          margin: 4rem auto 0;
          padding-top: 2rem;
          border-top: 1px solid #333;
          text-align: center;
          color: #aaa;
          font-size: 0.9rem;
        }
      </style>
      <div class="footer-container">
        <div class="footer-about">
          <a href="/index.html" class="footer-logo">CLOTHIFY</a>
          <p>Luxury fashion and accessories for the modern individual. Crafted with care, designed for life.</p>
          <div class="social-links">
            <a href="https://facebook.com" target="_blank" rel="noopener" aria-label="Facebook"><i data-feather="facebook"></i></a>
            <a href="https://instagram.com" target="_blank" rel="noopener" aria-label="Instagram"><i data-feather="instagram"></i></a>
            <a href="https://twitter.com" target="_blank" rel="noopener" aria-label="Twitter"><i data-feather="twitter"></i></a>
            <a href="https://youtube.com" target="_blank" rel="noopener" aria-label="YouTube"><i data-feather="youtube"></i></a>
          </div>
        </div>
        
        <div class="footer-links-section">
          <h3 class="footer-heading">Shop</h3>
          <div class="footer-links">
            <a href="/products.html">All Products</a>
            <a href="/products.html?sort=latest">New Arrivals</a>
            <a href="/products.html?sort=trending">Best Sellers</a>
            <a href="/products.html?discount=true">Sale Items</a>
            <a href="/contact.html">Gift Cards</a>
          </div>
        </div>
        
        <div class="footer-links-section">
          <h3 class="footer-heading">Information</h3>
          <div class="footer-links">
            <a href="/about.html">About Us</a>
            <a href="/about.html#careers">Careers</a>
            <a href="/privacy.html">Privacy Policy</a>
            <a href="/terms.html">Terms & Conditions</a>
            <a href="/shipping.html">Shipping & Returns</a>
          </div>
        </div>
        
        <div class="footer-links-section">
          <h3 class="footer-heading">Customer Service</h3>
          <div class="footer-links">
            <a href="/contact.html">Contact Us</a>
            <a href="/faq.html">FAQs</a>
            <a href="/size-guide.html">Size Guide</a>
            <a href="/my-orders.html">Track Order</a>
            <a href="/shipping.html#returns">Returns</a>
          </div>
        </div>
        
        <div class="newsletter">
          <h3 class="footer-heading">Newsletter</h3>
          <p>Subscribe for exclusive offers and updates</p>
          <form class="newsletter-form">
            <input type="email" placeholder="Your email address" required>
            <button type="submit">
              <i data-feather="arrow-right"></i>
            </button>
          </form>
        </div>
      </div>
      
      <div class="copyright">
        &copy; ${new Date().getFullYear()} Clothify. All rights reserved.
      </div>
    `;

    this.shadowRoot.querySelector('.newsletter-form').addEventListener('submit', async (event) => {
      event.preventDefault();
      const input = this.shadowRoot.querySelector('input[type="email"]');
      try {
        const response = await fetch('/api/newsletter', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ email: input.value })
        });
        const data = await response.json();
        alert(data.message || (response.ok ? 'Thanks for subscribing!' : 'Unable to subscribe.'));
        if (response.ok) input.value = '';
      } catch (error) {
        console.error('Newsletter signup failed:', error);
        alert('Unable to subscribe right now.');
      }
    });
  }
}
customElements.define('custom-footer', CustomFooter);
