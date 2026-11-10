let cart = [];
let currentTotal = 0;

// ==========================================
// CART LOGIC
// ==========================================
function addToCart(id, name, price) {
    let existingItem = cart.find(item => item.id === id);
    
    if (existingItem) {
        existingItem.qty += 1;
    } else {
        cart.push({ id: id, name: name, price: parseFloat(price), qty: 1 });
    }
    renderCart();
}

function updateQty(id, change) {
    let item = cart.find(item => item.id === id);
    if (item) {
        item.qty += change;
        if (item.qty <= 0) {
            cart = cart.filter(i => i.id !== id);
        }
    }
    renderCart();
}

function clearCart() {
    if(confirm("Are you sure you want to clear the cart?")) {
        cart = [];
        renderCart();
    }
}

function renderCart() {
    const cartItemsContainer = document.getElementById('cartItems');
    const cartCount = document.getElementById('cartCount');
    
    if (cart.length === 0) {
        cartItemsContainer.innerHTML = '<p class="empty-cart-msg">Cart is empty</p>';
    } else {
        cartItemsContainer.innerHTML = '';
        cart.forEach(item => {
            let itemTotal = item.price * item.qty;
            cartItemsContainer.innerHTML += `
                <div class="cart-item">
                    <div class="item-info">
                        <h4>${item.name}</h4>
                        <p>TZS ${item.price.toLocaleString()}</p>
                    </div>
                    <div class="item-qty">
                        <button onclick="updateQty('${item.id}', -1)">-</button>
                        <span>${item.qty}</span>
                        <button onclick="updateQty('${item.id}', 1)">+</button>
                    </div>
                    <div class="item-total">TZS ${itemTotal.toLocaleString()}</div>
                </div>
            `;
        });
    }

    // Hesabu jumla
    let subtotal = cart.reduce((sum, item) => sum + (item.price * item.qty), 0);
    let vat = subtotal * 0.18;
    let total = subtotal + vat;
    currentTotal = total;

    // Update UI ya jumla
    document.getElementById('cartSubtotal').innerText = `TZS ${subtotal.toLocaleString()}`;
    document.getElementById('cartVat').innerText = `TZS ${vat.toLocaleString()}`;
    document.getElementById('cartTotal').innerText = `TZS ${total.toLocaleString()}`;

    // Update idadi ya vitu
    let totalItems = cart.reduce((sum, item) => sum + item.qty, 0);
    cartCount.textContent = totalItems;
}

// ==========================================
// FILTER LOGIC (Search & Category)
// ==========================================
function filterProducts() {
    const searchValue = document.getElementById('productSearch').value.toLowerCase();
    const products = document.querySelectorAll('.product-card');
    
    products.forEach(product => {
        const name = product.getAttribute('data-name');
        if (name.includes(searchValue)) {
            product.style.display = 'flex';
        } else {
            product.style.display = 'none';
        }
    });
}

function filterCategory(categoryName, btnElement) {
    // Badilisha active button
    document.querySelectorAll('.category-filters button').forEach(btn => btn.classList.remove('active'));
    btnElement.classList.add('active');

    const products = document.querySelectorAll('.product-card');
    products.forEach(product => {
        const category = product.getAttribute('data-category');
        if (categoryName === 'All' || category === categoryName) {
            product.style.display = 'flex';
        } else {
            product.style.display = 'none';
        }
    });
}

// ==========================================
// MODAL & CHECKOUT LOGIC
// ==========================================
function togglePaymentType() {
    let paymentType = document.querySelector('input[name="paymentType"]:checked').value;
    let cashSection = document.getElementById('cashPaymentSection');
    let creditSection = document.getElementById('creditPaymentSection');
    
    if (paymentType === 'credit') {
        cashSection.style.display = 'none';
        creditSection.style.display = 'block';
    } else {
        cashSection.style.display = 'block';
        creditSection.style.display = 'none';
    }
}

function openCheckoutModal() {
    if (cart.length === 0) {
        alert("Cart is empty!");
        return;
    }
    document.getElementById('modalTotalAmount').innerText = `TZS ${currentTotal.toLocaleString()}`;
    document.getElementById('amountPaidInput').value = '';
    document.getElementById('modalChange').innerText = `TZS 0`;
    document.getElementById('checkoutModal').style.display = 'flex';
}

function closeCheckoutModal() {
    document.getElementById('checkoutModal').style.display = 'none';
}

function calculateChange() {
    let amountPaid = parseFloat(document.getElementById('amountPaidInput').value) || 0;
    let change = amountPaid - currentTotal;
    let changeElement = document.getElementById('modalChange');
    
    if (change >= 0) {
        changeElement.innerText = `TZS ${change.toLocaleString()}`;
        changeElement.style.color = 'var(--success)';
    } else {
        changeElement.innerText = `TZS ${change.toLocaleString()}`;
        changeElement.style.color = 'var(--danger)';
    }
}

function submitSale() {
    let amountPaid = parseFloat(document.getElementById('amountPaidInput').value) || 0;
    let paymentType = document.querySelector('input[name="paymentType"]:checked').value;
    let customerId = document.getElementById('customerSelect').value;

    if (paymentType === 'credit' && !customerId) {
        alert("Please select a customer for credit sale!");
        return;
    }

    if (paymentType === 'cash' && amountPaid < currentTotal) {
        alert("Amount paid is less than total!");
        return;
    }

    fetch('/api/checkout/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({
            cart: cart,
            amount_paid: amountPaid,
            payment_type: paymentType,
            customer_id: customerId
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert(`Sale Completed!\nReceipt: ${data.receipt_no}\nChange: TZS ${data.change.toLocaleString()}`);
            window.location.href = `/sales-history/`; // Peleka kwenye Sales History baada ya kuuza
        } else {
            alert("Error: " + data.error);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert("An error occurred. Please try again.");
    });
}

// CSRF Helper
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}