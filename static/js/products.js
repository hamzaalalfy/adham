let products = [];

async function fetchProducts() {
    try {
        const response = await fetch('/api/products');
        products = await response.json();
        document.dispatchEvent(new Event('productsLoaded'));
    } catch (e) {
        console.error('Failed to load products', e);
    }
}

// Helper functions for UI
function renderStars(rating) {
    let starsHtml = '';
    for (let i = 1; i <= 5; i++) {
        if (i <= Math.floor(rating)) {
            starsHtml += '<i class="fas fa-star"></i>';
        } else if (i === Math.ceil(rating) && !Number.isInteger(rating)) {
            starsHtml += '<i class="fas fa-star-half-alt"></i>';
        } else {
            starsHtml += '<i class="far fa-star"></i>';
        }
    }
    return starsHtml;
}

function getBadgesHtml(badges) {
    if (!badges || badges.length === 0) return '';
    let html = '';
    if (badges.includes('new')) {
        html += '<span class="badge badge-custom badge-new">جديد</span>';
    }
    if (badges.includes('discount')) {
        html += '<span class="badge badge-custom badge-discount">خصم</span>';
    }
    if (badges.includes('best-seller')) {
        html += '<span class="badge badge-custom badge-new" style="background-color: #ffc107;">الأكثر مبيعاً</span>';
    }
    if (badges.includes('premium')) {
        html += '<span class="badge badge-custom badge-new" style="background-color: #1a1a1a; border: 1px solid #D4AF37; color: #D4AF37;">فاخر</span>';
    }
    return html;
}

function renderProductCard(product) {
    return `
    <div class="col-lg-3 col-md-6 mb-4">
        <div class="product-card glass-panel">
            <div class="product-img-wrapper">
                <div class="product-badges">
                    ${getBadgesHtml(product.badges)}
                </div>
                <img src="/${product.image}" alt="${product.name}" class="product-img">
                <div class="product-actions-overlay">
                    <a href="#" class="btn-icon add-to-cart-btn" data-id="${product.id}" title="إضافة للسلة"><i class="fas fa-shopping-cart"></i></a>
                    <a href="#" class="btn-icon add-to-wishlist-btn" data-id="${product.id}" title="المفضلة"><i class="fas fa-heart"></i></a>
                    <a href="/product.html?id=${product.id}" class="btn-icon" title="عرض التفاصيل"><i class="fas fa-eye"></i></a>
                </div>
            </div>
            <div class="product-info">
                <a href="/product.html?id=${product.id}" class="product-title">${product.name}</a>
                <span class="product-category">${product.category}</span>
                <div class="stars mb-2">
                    ${renderStars(product.rating)}
                </div>
                <div class="product-price">
                    ${product.oldPrice ? `<span class="price-old">${product.oldPrice} ج.م</span>` : ''}
                    ${(product.sizes && product.sizes.length > 1) ? '<span style="font-size: 0.8rem; color: #aaa;">يبدأ من</span> ' : ''}
                    ${product.price} ج.م
                </div>
            </div>
        </div>
    </div>
    `;
}

// Fetch products when script loads
fetchProducts();
