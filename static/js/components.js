// components.js - Reusable UI Components

const NavbarComponent = `
<nav class="navbar navbar-expand-lg fixed-top">
    <div class="container">
        <a class="navbar-brand" href="index.html">رُوَاء</a>
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
            <i class="fas fa-bars text-primary-gold"></i>
        </button>
        <div class="collapse navbar-collapse" id="navbarNav">
            <ul class="navbar-nav mx-auto mb-2 mb-lg-0">
                <li class="nav-item"><a class="nav-link" href="index.html">الرئيسية</a></li>
                <li class="nav-item"><a class="nav-link" href="shop.html">المتجر</a></li>
                <li class="nav-item"><a class="nav-link" href="about.html">من نحن</a></li>
                <li class="nav-item"><a class="nav-link" href="contact.html">تواصل معنا</a></li>
            </ul>
            <div class="d-flex align-items-center gap-3">
                <a href="#" class="text-text-light position-relative" title="البحث"><i class="fas fa-search"></i></a>
                <a href="#" class="text-text-light position-relative" title="المفضلة">
                    <i class="fas fa-heart"></i>
                    <span class="position-absolute top-0 start-100 translate-middle badge rounded-pill bg-primary-gold wishlist-count">0</span>
                </a>
                <a href="cart.html" class="text-text-light position-relative" title="عربة التسوق">
                    <i class="fas fa-shopping-cart"></i>
                    <span class="position-absolute top-0 start-100 translate-middle badge rounded-pill bg-primary-gold cart-count">0</span>
                </a>
            </div>
        </div>
    </div>
</nav>
`;

const FooterComponent = `
<footer>
    <div class="container">
        <div class="row">
            <div class="col-md-4 mb-4">
                <h3 class="footer-title">رُوَاء للعود والعطور</h3>
                <p class="text-muted">عطرك يعبر عن شخصيتك. نقدم لكم أفخم أنواع العطور المصممة لتناسب أصحاب الذوق الرفيع، بجودة عالية ومكونات طبيعية مختارة بعناية.</p>
                <div class="social-links mt-3">
                    <a href="https://www.facebook.com/profile.php?id=61570096051352&mibextid=ZbWKwL" target="_blank"><i class="fab fa-facebook"></i></a>
                    <a href="#"><i class="fab fa-instagram"></i></a>
                    <a href="#"><i class="fab fa-snapchat"></i></a>
                    <a href="https://www.tiktok.com/@ruwaa306" target="_blank"><i class="fab fa-tiktok"></i></a>
                </div>
            </div>
            <div class="col-md-2 mb-4">
                <h4 class="text-white mb-3">روابط سريعة</h4>
                <ul class="footer-links">
                    <li><a href="index.html">الرئيسية</a></li>
                    <li><a href="shop.html">المتجر</a></li>
                    <li><a href="about.html">من نحن</a></li>
                    <li><a href="contact.html">تواصل معنا</a></li>
                </ul>
            </div>
            <div class="col-md-3 mb-4">
                <h4 class="text-white mb-3">خدمة العملاء</h4>
                <ul class="footer-links">
                    <li><a href="#">الشحن والتوصيل</a></li>
                    <li><a href="#">سياسة الاسترجاع</a></li>
                    <li><a href="#">الأسئلة الشائعة</a></li>
                    <li><a href="#">تتبع الطلب</a></li>
                </ul>
            </div>
            <div class="col-md-3 mb-4">
                <h4 class="text-white mb-3">تواصل معنا</h4>
                <ul class="footer-links">
                    <li><span class="text-muted"><i class="fas fa-map-marker-alt text-primary-gold me-2"></i> دمياط ـ فارسكور</span></li>
                    <li><span class="text-muted"><i class="fas fa-phone text-primary-gold me-2"></i> 01022550532</span></li>
                    <li><span class="text-muted"><i class="fas fa-envelope text-primary-gold me-2"></i> adhamazmy123@gmail.com</span></li>
                </ul>
            </div>
        </div>
        <div class="row mt-4 pt-4" style="border-top: 1px solid rgba(255,255,255,0.1);">
            <div class="col-12 text-center">
                <p class="text-muted mb-0">جميع الحقوق محفوظة &copy; 2026 رُوَاء للعطور</p>
            </div>
        </div>
    </div>
</footer>
`;

const WhatsAppBtnComponent = `
<a href="https://wa.me/201022550532" class="floating-whatsapp" target="_blank" title="تواصل معنا عبر واتساب">
    <i class="fab fa-whatsapp"></i>
</a>
`;

const LoaderComponent = `
<div id="loader">
    <div class="loader-spinner"></div>
</div>
`;

function injectComponents() {
    // Inject Loader
    document.body.insertAdjacentHTML('afterbegin', LoaderComponent);
    
    // Inject Navbar
    const navPlaceholder = document.getElementById('navbar-placeholder');
    if (navPlaceholder) navPlaceholder.innerHTML = NavbarComponent;

    // Inject Footer
    const footerPlaceholder = document.getElementById('footer-placeholder');
    if (footerPlaceholder) footerPlaceholder.innerHTML = FooterComponent;

    // Inject WhatsApp
    document.body.insertAdjacentHTML('beforeend', WhatsAppBtnComponent);
    
    // Set active nav link
    const currentPath = window.location.pathname.split('/').pop() || 'index.html';
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });
}

document.addEventListener('DOMContentLoaded', injectComponents);
