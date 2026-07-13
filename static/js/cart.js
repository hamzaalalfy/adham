// cart.js - Handles Cart and Wishlist Logic via LocalStorage

let cart = JSON.parse(localStorage.getItem('ruwaa_cart')) || [];
let wishlist = JSON.parse(localStorage.getItem('ruwaa_wishlist')) || [];

function saveCart() {
    localStorage.setItem('ruwaa_cart', JSON.stringify(cart));
    updateCartCount();
}

function saveWishlist() {
    localStorage.setItem('ruwaa_wishlist', JSON.stringify(wishlist));
    updateWishlistCount();
}

function addToCart(productId, quantity = 1, size = null) {
    const product = products.find(p => p.id === parseInt(productId));
    if (!product) return;
    
    let selectedSize = size;
    let price = product.price;

    if (product.sizes && product.sizes.length > 0) {
        if (!selectedSize) {
            selectedSize = product.sizes[0].size;
        }
        const sizeObj = product.sizes.find(s => s.size === selectedSize);
        if (sizeObj) {
            price = sizeObj.price;
        }
    }

    const existingItem = cart.find(item => item.id === product.id && item.size === selectedSize);
    if (existingItem) {
        existingItem.quantity += quantity;
    } else {
        cart.push({
            id: product.id,
            name: product.name,
            price: price,
            image: product.image,
            size: selectedSize,
            quantity: quantity
        });
    }
    saveCart();
    alert('تم إضافة المنتج إلى السلة بنجاح!'); // Will be replaced by a nice toast in a real app
}

function removeFromCart(productId, size) {
    cart = cart.filter(item => !(item.id === productId && item.size === size));
    saveCart();
}

function updateCartQuantity(productId, size, quantity) {
    const item = cart.find(item => item.id === productId && item.size === size);
    if (item) {
        item.quantity = parseInt(quantity);
        if (item.quantity <= 0) {
            removeFromCart(productId, size);
        } else {
            saveCart();
        }
    }
}

function getCartTotal() {
    return cart.reduce((total, item) => total + (item.price * item.quantity), 0);
}

function updateCartCount() {
    const count = cart.reduce((sum, item) => sum + item.quantity, 0);
    const countElements = document.querySelectorAll('.cart-count');
    countElements.forEach(el => el.textContent = count);
}

function addToWishlist(productId) {
    if (!wishlist.includes(parseInt(productId))) {
        wishlist.push(parseInt(productId));
        saveWishlist();
        alert('تم إضافة المنتج إلى المفضلة!');
    } else {
        alert('المنتج موجود بالفعل في المفضلة.');
    }
}

function updateWishlistCount() {
    const count = wishlist.length;
    const countElements = document.querySelectorAll('.wishlist-count');
    countElements.forEach(el => el.textContent = count);
}

// Event Listeners for globally added items
document.addEventListener('DOMContentLoaded', () => {
    updateCartCount();
    updateWishlistCount();

    document.body.addEventListener('click', function(e) {
        if (e.target.closest('.add-to-cart-btn')) {
            e.preventDefault();
            const btn = e.target.closest('.add-to-cart-btn');
            addToCart(btn.dataset.id);
        }
        if (e.target.closest('.add-to-wishlist-btn')) {
            e.preventDefault();
            const btn = e.target.closest('.add-to-wishlist-btn');
            addToWishlist(btn.dataset.id);
        }
    });
});
