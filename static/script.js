function productImage(product, width = 400, height = 500) {
  return product.image
    ? `/uploads/${product.image}`
    : `https://via.placeholder.com/${width}x${height}?text=${encodeURIComponent(product.name || 'Clothify')}`;
}

async function loadTrendingProducts() {
  const container = document.getElementById('trending-products');
  if (!container) return;

  try {
    const response = await fetch('/api/products?trending=true');
    const products = await response.json();
    const visibleProducts = (products.length ? products : await (await fetch('/api/products')).json()).slice(0, 4);

    if (!visibleProducts.length) {
      container.innerHTML = '<p class="col-span-full text-center text-gray-500">No products available yet.</p>';
      return;
    }

    container.innerHTML = visibleProducts.map(product => `
      <article class="bg-white border border-gray-200 rounded-sm overflow-hidden hover:shadow-md transition">
        <a href="/product-detail.html?id=${product.id}" class="block">
          <img src="${productImage(product)}" alt="${product.name}" class="w-full h-72 object-cover" onerror="this.src='https://via.placeholder.com/400x500?text=${encodeURIComponent(product.name)}'">
          <div class="p-4">
            <div class="flex items-start justify-between gap-3">
              <h3 class="font-semibold text-lg">${product.name}</h3>
              ${product.discount_percent > 0 ? `<span class="text-xs bg-red-100 text-red-700 px-2 py-1 rounded">${product.discount_percent}% OFF</span>` : ''}
            </div>
            <p class="text-sm text-gray-600">${product.category}</p>
            <p class="mt-3 font-bold">$${parseFloat(product.price).toFixed(2)}</p>
          </div>
        </a>
      </article>
    `).join('');
  } catch (error) {
    console.error('Unable to load trending products:', error);
    container.innerHTML = '<p class="col-span-full text-center text-red-600">Unable to load products right now.</p>';
  }
}

function setupContactForm() {
  const form = document.getElementById('contact-form');
  if (!form) return;

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const payload = {
      name: form.querySelector('#name')?.value || '',
      email: form.querySelector('#email')?.value || '',
      message: form.querySelector('#message')?.value || ''
    };

    try {
      const response = await fetch('/api/contact', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const data = await response.json();
      alert(data.message || (response.ok ? 'Message sent!' : 'Unable to send message.'));
      if (response.ok) form.reset();
    } catch (error) {
      console.error('Unable to send contact message:', error);
      alert('Unable to send message. Please try again.');
    }
  });
}

document.addEventListener('DOMContentLoaded', () => {
  loadTrendingProducts();
  setupContactForm();
});
