const cart = [];
let appliedCoupon = "";
const COUPON_RATES = { AURA10: 0.10, WELCOME15: 0.15 };

function showToast(message) {
    const toast = document.getElementById("toast");
    toast.textContent = message;
    toast.classList.add("show");
    setTimeout(() => toast.classList.remove("show"), 2600);
}

function toggleCart(open) {
    const drawer = document.getElementById("cart-drawer");
    const overlay = document.getElementById("drawer-overlay");
    if (open) {
        drawer.classList.add("open");
        overlay.classList.add("open");
        renderCart();
    } else {
        drawer.classList.remove("open");
        overlay.classList.remove("open");
    }
}

function addToCart(id, name, price) {
    const existing = cart.find(item => item.id === id);
    if (existing) existing.qty += 1;
    else cart.push({ id, name, price, qty: 1 });
    updateCartBadge();
    renderCart();
    showToast(`${name} added to cart`);
}

function changeQty(id, delta) {
    const item = cart.find(i => i.id === id);
    if (!item) return;
    item.qty += delta;
    if (item.qty <= 0) cart.splice(cart.indexOf(item), 1);
    updateCartBadge();
    renderCart();
}

function updateCartBadge() {
    document.getElementById("cart-count").textContent = cart.reduce((s, i) => s + i.qty, 0);
}

function applyCoupon() {
    const code = document.getElementById("coupon-input").value.trim().toUpperCase();
    if (COUPON_RATES[code]) {
        appliedCoupon = code;
        showToast(`Coupon ${code} applied (${COUPON_RATES[code] * 100}% off)!`);
        renderCart();
    } else {
        appliedCoupon = "";
        showToast("Invalid coupon code.");
        renderCart();
    }
}

function renderCart() {
    const container = document.getElementById("drawer-items");
    const totalEl = document.getElementById("cart-total");

    if (cart.length === 0) {
        container.innerHTML = `<p class="muted" style="text-align:center; margin-top:2rem;">Your cart is empty.</p>`;
        totalEl.textContent = "₹0";
        return;
    }

    let subtotal = 0;
    container.innerHTML = cart.map(item => {
        subtotal += item.price * item.qty;
        return `
            <div class="cart-item">
                <div>
                    <div style="font-weight:600;">${item.name}</div>
                    <div class="muted">₹${item.price} each</div>
                </div>
                <div class="qty-controls">
                    <button class="qty-btn" onclick="changeQty(${item.id}, -1)">-</button>
                    <span>${item.qty}</span>
                    <button class="qty-btn" onclick="changeQty(${item.id}, 1)">+</button>
                </div>
            </div>
        `;
    }).join("");

    const discount = appliedCoupon ? Math.floor(subtotal * COUPON_RATES[appliedCoupon]) : 0;
    totalEl.textContent = discount > 0 ? `₹${subtotal - discount} (Saved ₹${discount})` : `₹${subtotal}`;
}

async function checkout() {
    if (cart.length === 0) return showToast("Your cart is empty!");

    const res = await fetch("/api/create-order", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ items: cart, coupon: appliedCoupon })
    });

    const order = await res.json();
    if (!res.ok) return showToast(order.error || "Order failed");

    cart.length = 0;
    appliedCoupon = "";
    document.getElementById("coupon-input").value = "";
    updateCartBadge();
    renderCart();
    toggleCart(false);
    showToast(`Order ${order.order_id} placed (₹${order.amount}) — Payment Pending`);
}

// Wishlist (saved in localStorage)
function getWishlist() {
    return JSON.parse(localStorage.getItem("aura_wishlist") || "[]");
}

function toggleWishlist(id, btn) {
    let list = getWishlist();
    if (list.includes(id)) {
        list = list.filter(x => x !== id);
        btn.textContent = "♡";
        btn.classList.remove("saved");
        showToast("Removed from wishlist");
    } else {
        list.push(id);
        btn.textContent = "♥";
        btn.classList.add("saved");
        showToast("Saved to wishlist");
    }
    localStorage.setItem("aura_wishlist", JSON.stringify(list));
}

// Restore saved wishlist hearts on load
window.addEventListener("DOMContentLoaded", () => {
    const saved = getWishlist();
    document.querySelectorAll(".product-card").forEach(card => {
        const id = Number(card.dataset.id);
        const btn = card.querySelector(".wish-btn");
        if (btn && saved.includes(id)) {
            btn.textContent = "♥";
            btn.classList.add("saved");
        }
    });
});

// Live Search, Category Filter & Sorting
let activeCategory = "all";

function filterCategory(category, btn) {
    activeCategory = category.toLowerCase();
    document.querySelectorAll(".pill").forEach(p => p.classList.remove("active"));
    btn.classList.add("active");
    applyFilters();
}

function applyFilters() {
    const query = document.getElementById("search-input").value.toLowerCase().trim();
    document.querySelectorAll(".product-card").forEach(card => {
        const name = card.dataset.name.toLowerCase();
        const cat = card.dataset.category.toLowerCase();
        const matchCat = activeCategory === "all" || cat === activeCategory;
        const matchSearch = name.includes(query) || cat.includes(query);
        card.style.display = (matchCat && matchSearch) ? "flex" : "none";
    });
}

function applySort() {
    const mode = document.getElementById("sort-select").value;
    const grid = document.getElementById("product-grid");
    const cards = Array.from(grid.querySelectorAll(".product-card"));

    cards.sort((a, b) => {
        if (mode === "low") return Number(a.dataset.price) - Number(b.dataset.price);
        if (mode === "high") return Number(b.dataset.price) - Number(a.dataset.price);
        return Number(b.dataset.id) - Number(a.dataset.id);
    });

    cards.forEach(c => grid.appendChild(c));
}

// Quick View Modal
function openQuickView(id, name, category, price, image, description) {
    document.getElementById("modal-img").src = image;
    document.getElementById("modal-cat").textContent = category;
    document.getElementById("modal-title").textContent = name;
    document.getElementById("modal-desc").textContent = description || "Premium handcrafted quality from AuraStore.";
    document.getElementById("modal-price").textContent = `₹${price}`;
    document.getElementById("modal-add").onclick = () => {
        addToCart(id, name, price);
        closeQuickView();
    };
    document.getElementById("quick-modal").classList.add("open");
}
function closeQuickView() {
    document.getElementById("quick-modal").classList.remove("open");
}
// Dark / Light Mode Toggle
function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("aura_theme", theme);
    const btn = document.getElementById("theme-toggle");
    if (btn) btn.textContent = theme === "light" ? "🌙 Dark" : "☀️ Light";
}

function toggleTheme() {
    const current = document.documentElement.getAttribute("data-theme") || "dark";
    applyTheme(current === "light" ? "dark" : "light");
}

window.addEventListener("DOMContentLoaded", () => {
    const savedTheme = localStorage.getItem("aura_theme") || "dark";
    applyTheme(savedTheme);
});