import { API_Nieym, API_Guojz } from './config.js';
// 检查登录状态
console.log('main.js 加载成功');

function checkLoginStatus() {
    const username = localStorage.getItem('username');
    const loginElement = document.querySelector('.login');

    if (username) {
        if (loginElement) {
            loginElement.textContent = `欢迎 ${username}`;
            loginElement.removeAttribute('href');
        }
    } else {
        if (loginElement) {
            loginElement.textContent = '登录';
            loginElement.setAttribute('href', '/login');
        }
    }
}

// 显示登录模态框
function showLoginModal() {
    const modal = document.getElementById('loginModal');
    modal.style.display = 'block';
}

// 关闭登录模态框
function closeLoginModal() {
    const modal = document.getElementById('loginModal');
    modal.style.display = 'none';
}

// 从模态框登录
function loginFromModal() {
    const username = document.getElementById('modalUsername').value;
    const password = document.getElementById('modalPassword').value;
    
    if (username && password) {
        // 这里可以添加实际的登录验证逻辑
        localStorage.setItem('isLoggedIn', 'true');
        localStorage.setItem('username', username);
        
        // 更新按钮状态
        const loginBtn = document.getElementById('loginBtn');
        loginBtn.textContent = `欢迎, ${username}`;
        loginBtn.classList.add('welcome-text');
        loginBtn.onclick = null;
        
        // 关闭模态框
        closeLoginModal();
    } else {
        alert('请输入用户名和密码');
    }
}

// 搜索景点
function searchSpots() {
    const searchInput = document.getElementById('spotSearch');
    const searchResults = document.getElementById('searchResults');
    const query = searchInput.value.trim();
    
    if (query) {
        // 这里可以添加实际的搜索逻辑
        // 示例数据
        const mockResults = [
            { name: '西湖', type: '自然类', rating: 4.8 },
            { name: '灵隐寺', type: '人文类', rating: 4.5 },
            { name: '千岛湖', type: '自然类', rating: 4.7 }
        ];
        
        displaySearchResults(mockResults);
    } else {
        searchResults.innerHTML = '<p>请输入搜索关键词</p>';
    }
}

// 显示搜索结果
function displaySearchResults(results) {
    const searchResults = document.getElementById('searchResults');
    searchResults.innerHTML = '';
    
    results.forEach(spot => {
        const spotCard = document.createElement('div');
        spotCard.className = 'spot-card';
        spotCard.innerHTML = `
            <h3>${spot.name}</h3>
            <p>类型：${spot.type}</p>
            <p>评分：${spot.rating}</p>
            <button onclick="addToCart('${spot.name}')">添加到行程</button>
        `;
        searchResults.appendChild(spotCard);
    });
}

let cart = [];

function loadCartFromLocalStorage() {
    const storedCart = JSON.parse(localStorage.getItem('cart'));
    if (Array.isArray(storedCart)) {
        cart = storedCart;
    } else {
        cart = [];
    }
}

function addToCart(attraction) {
    cart.push(attraction);
    updateCartCount();
    saveCartToLocalStorage();
    displayCartContents();
}

function updateCartCount() {
    const cartCountElement = document.querySelector('.cart-count');
    if (cartCountElement) {
        cartCountElement.textContent = cart.length;
    } else {
        console.warn('Cart count element not found');
    }
}

function saveCartToLocalStorage() {
    localStorage.setItem('cart', JSON.stringify(cart));
}

function displayCartContents() {
    const cartContentsElement = document.getElementById('cartItems');
    if (!cartContentsElement) return;
    cartContentsElement.innerHTML = '';
    cart.forEach((attraction, idx) => {
        const item = document.createElement('div');
        item.className = 'cart-item';
        item.innerHTML = `<span>${attraction}</span>
            <button class="delete-btn" data-idx="${idx}">删除</button>`;
        cartContentsElement.appendChild(item);
    });

    // 绑定删除按钮
    document.querySelectorAll('.delete-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const idx = parseInt(this.getAttribute('data-idx'));
            cart.splice(idx, 1);
            saveCartToLocalStorage();
            updateCartCount();
            displayCartContents();
        });
    });
}

// 开始规划路线
function startPlanning() {
    const cartItems = document.getElementById('cartItems');
    const spots = Array.from(cartItems.children).map(item => item.querySelector('span').textContent);
    
    if (spots.length > 0) {
        // 这里可以添加路线规划逻辑
        alert('开始规划路线：' + spots.join(' -> '));
    } else {
        alert('请先添加景点到购物车');
    }
}

// 页面加载完成后执行
document.addEventListener('DOMContentLoaded', function() {
    // 检查登录状态
    checkLoginStatus();
    
    // 绑定搜索按钮事件
    const searchBtn = document.querySelector('.search-button');
    if (searchBtn) {
        searchBtn.addEventListener('click', function() {
            window.location.href = '/search'; // 跳转到景点搜索页面
        });
    }
    
    // 绑定所有"加入"按钮
    document.querySelectorAll('.add-btn').forEach((button) => {
        button.addEventListener('click', function() {
            const attraction = this.closest('.attraction-card').querySelector('.attraction-title').textContent;
            addToCart(attraction);
            console.log(`Added ${attraction} to cart`);
        });
    });

    // 购物车弹窗和按钮事件绑定（只保留一组）
    const cartBtn = document.querySelector('.cart-btn');
    const cartModal = document.getElementById('cartModal');
    const clearBtn = document.querySelector('.clear-btn');
    const planBtn = document.querySelector('.plan-btn');
    if (cartBtn && cartModal) {
        cartBtn.addEventListener('click', function (e) {
            e.stopPropagation();
            cartModal.style.display = cartModal.style.display === 'block' ? 'none' : 'block';
        });
        document.addEventListener('click', function () {
            cartModal.style.display = 'none';
        });
        cartModal.addEventListener('click', function (e) {
            e.stopPropagation();
        });
    }
    if (clearBtn) {
        clearBtn.addEventListener('click', function() {
            cart = [];
            saveCartToLocalStorage();
            updateCartCount();
            displayCartContents();
        });
    }
    if (planBtn) {
        planBtn.addEventListener('click', startPlanning);
    }

    // 初始化购物车内容
    loadCartFromLocalStorage();
    updateCartCount();
    displayCartContents();

    // 路线规划页拖拽排序功能，直接作用于 cartItems
    const cartItems = document.getElementById('cartItems');
    if (cartItems && window.Sortable) {
        Sortable.create(cartItems, {
            animation: 150,
            handle: '.cart-item',
            onEnd: function (evt) {
                const newOrder = Array.from(cartItems.children)
                    .map(item => item.querySelector('span').textContent);
                localStorage.setItem('cart', JSON.stringify(newOrder));
            }
        });
    }

    console.log('DOM fully loaded');
}); 