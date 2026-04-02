const menuToggle = document.querySelector('.menu-toggle');
const siteNav = document.querySelector('.site-nav');
const form = document.querySelector('.contact-form');
const status = document.querySelector('.form-status');
const productList = document.getElementById('productList');
const searchInput = document.getElementById('searchInput');
const cartItemsContainer = document.getElementById('cartItems');
const cartCount = document.getElementById('cartCount');
const cartTotal = document.getElementById('cartTotal');
const clearCartBtn = document.getElementById('clearCartBtn');

const STORAGE_KEY = 'shopCartSession';

const products = [
  {
    id: 1,
    title: 'Умные наушники',
    price: 5990,
    description: 'Комфортные наушники с шумоподавлением и долгим временем работы.',
  },
  {
    id: 2,
    title: 'Спортивные кроссовки',
    price: 7490,
    description: 'Легкие кроссовки для бега и повседневной носки.',
  },
  {
    id: 3,
    title: 'Рюкзак для путешествий',
    price: 4290,
    description: 'Вместительный рюкзак с удобными карманами и влагозащитой.',
  },
  {
    id: 4,
    title: 'Смарт-часы',
    price: 8990,
    description: 'Умные часы с мониторингом сна и уведомлениями на экран.',
  },
  {
    id: 5,
    title: 'Bluetooth-колонка',
    price: 3490,
    description: 'Портативная колонка с насыщенным звуком и Bluetooth-соединением.',
  },
  {
    id: 6,
    title: 'Кофейный набор',
    price: 2190,
    description: 'Набор для приготовления идеального кофе дома.',
  },
];

let cart = [];

function toggleMenu() {
  if (siteNav) {
    siteNav.classList.toggle('open');
  }
}

function saveCart() {
  sessionStorage.setItem(STORAGE_KEY, JSON.stringify(cart));
}

function loadCart() {
  const stored = sessionStorage.getItem(STORAGE_KEY);
  cart = stored ? JSON.parse(stored) : [];
}

function formatPrice(value) {
  return value.toLocaleString('ru-RU');
}

function renderProducts(items) {
  if (!productList) return;
  productList.innerHTML = items
    .map(
      (product) => `
      <article class="product-card">
        <h3>${product.title}</h3>
        <p>${product.description}</p>
        <p class="price">${formatPrice(product.price)} ₽</p>
        <button type="button" data-product-id="${product.id}">Добавить в корзину</button>
      </article>
    `
    )
    .join('');
}

function renderCart() {
  if (!cartItemsContainer || !cartCount || !cartTotal) return;
  if (cart.length === 0) {
    cartItemsContainer.innerHTML = '<p>Корзина пуста. Добавьте товары из каталога.</p>';
  } else {
    cartItemsContainer.innerHTML = cart
      .map(
        (item) => `
        <article class="cart-item">
          <h3>${item.title}</h3>
          <p>Цена: ${formatPrice(item.price)} ₽ × ${item.quantity}</p>
          <p class="price">Сумма: ${formatPrice(item.price * item.quantity)} ₽</p>
          <button type="button" data-remove-id="${item.id}">Удалить</button>
        </article>
      `
      )
      .join('');
  }

  const totalCount = cart.reduce((sum, item) => sum + item.quantity, 0);
  const totalPrice = cart.reduce((sum, item) => sum + item.price * item.quantity, 0);

  cartCount.textContent = totalCount;
  cartTotal.textContent = `${formatPrice(totalPrice)}`;
}

function addProductToCart(productId) {
  const product = products.find((item) => item.id === productId);
  if (!product) return;

  const cartItem = cart.find((item) => item.id === productId);
  if (cartItem) {
    cartItem.quantity += 1;
  } else {
    cart.push({ ...product, quantity: 1 });
  }

  saveCart();
  renderCart();
}

function removeProductFromCart(productId) {
  cart = cart.filter((item) => item.id !== productId);
  saveCart();
  renderCart();
}

function clearCart() {
  cart = [];
  saveCart();
  renderCart();
}

function filterProducts(value) {
  const search = value.trim().toLowerCase();
  const filtered = products.filter((product) => {
    return (
      product.title.toLowerCase().includes(search) ||
      product.description.toLowerCase().includes(search)
    );
  });
  renderProducts(filtered);
}

function handleProductClick(event) {
  const target = event.target;
  if (!target) return;

  const productId = target.dataset.productId;
  const removeId = target.dataset.removeId;

  if (productId) {
    addProductToCart(Number(productId));
  }

  if (removeId) {
    removeProductFromCart(Number(removeId));
  }
}

function init() {
  if (menuToggle && siteNav) {
    menuToggle.addEventListener('click', toggleMenu);
  }

  if (form) {
    form.addEventListener('submit', (event) => {
      event.preventDefault();
      if (status) {
        status.textContent = 'Спасибо! Ваше сообщение отправлено.';
      }
      form.reset();
    });
  }

  if (searchInput) {
    searchInput.addEventListener('input', () => {
      filterProducts(searchInput.value);
    });
  }

  if (productList) {
    productList.addEventListener('click', handleProductClick);
  }

  if (cartItemsContainer) {
    cartItemsContainer.addEventListener('click', handleProductClick);
  }

  if (clearCartBtn) {
    clearCartBtn.addEventListener('click', clearCart);
  }

  loadCart();
  renderProducts(products);
  renderCart();
}

document.addEventListener('DOMContentLoaded', init);
