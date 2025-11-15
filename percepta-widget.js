/**
 * Percepta AI Widget
 * إضافة محرك التوصيات إلى أي متجر إلكتروني
 */

(function() {
    'use strict';
    
    // إعدادات الاتصال بـ API
    const PERCEPTA_CONFIG = {
        apiEndpoint: 'YOUR_CLOUD_FUNCTION_URL',  // استبدل بـ URL الفعلي
        userId: null,
        sessionId: null
    };
    
    // توليد أو استرجاع معرف الجلسة
    function getSessionId() {
        let sessionId = sessionStorage.getItem('percepta_session_id');
        if (!sessionId) {
            sessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
            sessionStorage.setItem('percepta_session_id', sessionId);
        }
        return sessionId;
    }
    
    // توليد أو استرجاع معرف المستخدم
    function getUserId() {
        let userId = localStorage.getItem('percepta_user_id');
        if (!userId) {
            userId = 'user_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
            localStorage.setItem('percepta_user_id', userId);
        }
        return userId;
    }
    
    // تسجيل حدث
    async function trackEvent(eventType, productId, additionalData = {}) {
        const eventData = {
            user_id: PERCEPTA_CONFIG.userId,
            product_id: productId,
            event_type: eventType,
            session_id: PERCEPTA_CONFIG.sessionId,
            device_type: /Mobile|Android|iPhone/i.test(navigator.userAgent) ? 'mobile' : 'desktop',
            ...additionalData
        };
        
        try {
            await fetch(`${PERCEPTA_CONFIG.apiEndpoint}/api/v1/events`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(eventData)
            });
        } catch (error) {
            console.error('Percepta AI: خطأ في تسجيل الحدث', error);
        }
    }
    
    // الحصول على توصيات
    async function getRecommendations(pageType, additionalParams = {}) {
        try {
            const response = await fetch(`${PERCEPTA_CONFIG.apiEndpoint}/api/v1/recommendations/page`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    page_type: pageType,
                    user_id: PERCEPTA_CONFIG.userId,
                    ...additionalParams
                })
            });
            
            const data = await response.json();
            return data.recommendations;
        } catch (error) {
            console.error('Percepta AI: خطأ في استرجاع التوصيات', error);
            return {};
        }
    }
    
    // عرض التوصيات في الصفحة
    function displayRecommendations(recommendations, containerId) {
        const container = document.getElementById(containerId);
        if (!container) return;
        
        let html = '<div class="percepta-recommendations">';
        
        Object.keys(recommendations).forEach(section => {
            const items = recommendations[section];
            if (!items || items.length === 0) return;
            
            html += `<div class="percepta-section">`;
            html += `<h3 class="percepta-title">${getSectionTitle(section)}</h3>`;
            html += `<div class="percepta-products">`;
            
            items.forEach(product => {
                html += `
                    <div class="percepta-product" data-product-id="${product.product_id}">
                        <img src="${product.image_url || 'https://via.placeholder.com/200'}" alt="${product.product_name}">
                        <h4>${product.product_name}</h4>
                        <p class="price">${product.price} USD</p>
                        <button onclick="Percepta.addToCart('${product.product_id}')">أضف إلى السلة</button>
                    </div>
                `;
            });
            
            html += `</div></div>`;
        });
        
        html += '</div>';
        container.innerHTML = html;
        
        // إضافة أحداث التتبع
        container.querySelectorAll('.percepta-product').forEach(el => {
            el.addEventListener('click', function() {
                trackEvent('view', this.dataset.productId);
            });
        });
    }
    
    function getSectionTitle(section) {
        const titles = {
            'for_you': 'موصى به لك',
            'trending': 'رائج الآن',
            'new_arrivals': 'وصل حديثاً',
            'similar_products': 'منتجات مشابهة',
            'customers_also_bought': 'المشترون اشتروا أيضاً',
            'complete_your_look': 'أكمل إطلالتك'
        };
        return titles[section] || section;
    }
    
    // تهيئة Percepta AI
    function init() {
        PERCEPTA_CONFIG.userId = getUserId();
        PERCEPTA_CONFIG.sessionId = getSessionId();
        
        console.log('Percepta AI initialized:', PERCEPTA_CONFIG);
        
        // تحديد نوع الصفحة وتحميل التوصيات
        const pageType = detectPageType();
        loadRecommendationsForPage(pageType);
    }
    
    // اكتشاف نوع الصفحة
    function detectPageType() {
        const path = window.location.pathname;
        if (path === '/' || path.includes('home')) return 'home';
        if (path.includes('product')) return 'product';
        if (path.includes('cart')) return 'cart';
        if (path.includes('checkout')) return 'checkout';
        return 'home';
    }
    
    // تحميل التوصيات حسب نوع الصفحة
    async function loadRecommendationsForPage(pageType) {
        let params = {};
        
        if (pageType === 'product') {
            // استخراج product_id من الصفحة
            const productId = getProductIdFromPage();
            if (productId) {
                params.product_id = productId;
                trackEvent('view', productId);
            }
        } else if (pageType === 'cart') {
            // استخراج cart_items
            const cartItems = getCartItemsFromPage();
            if (cartItems.length > 0) {
                params.cart_items = cartItems;
            }
        }
        
        const recommendations = await getRecommendations(pageType, params);
        displayRecommendations(recommendations, 'percepta-container');
    }
    
    // استخراج product_id من الصفحة (يجب تخصيصه حسب موقعك)
    function getProductIdFromPage() {
        // مثال: البحث في meta tags أو data attributes
        const meta = document.querySelector('meta[property="product:id"]');
        if (meta) return meta.content;
        
        // أو من URL
        const match = window.location.pathname.match(/product\/([^\/]+)/);
        return match ? match[1] : null;
    }
    
    // استخراج عناصر السلة (يجب تخصيصه)
    function getCartItemsFromPage() {
        // مثال: البحث في data attributes
        const items = document.querySelectorAll('[data-cart-item-id]');
        return Array.from(items).map(el => el.dataset.cartItemId);
    }
    
    // API عامة
    window.Percepta = {
        init: init,
        trackEvent: trackEvent,
        getRecommendations: getRecommendations,
        addToCart: function(productId) {
            trackEvent('add_to_cart', productId);
            // أضف الكود الخاص بإضافة المنتج إلى السلة هنا
            console.log('إضافة المنتج إلى السلة:', productId);
        },
        setApiEndpoint: function(url) {
            PERCEPTA_CONFIG.apiEndpoint = url;
        }
    };
    
    // تهيئة تلقائية عند تحميل الصفحة
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();

