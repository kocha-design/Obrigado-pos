let cart = [];

function addToCart(id, name, price) {
    // Angalia kama bidhaa ipo tayari kwenye cart
    let existingItem = cart.find(item => item.id === id);
    
    if (existingItem) {
        existingItem.qty += 1;
    } else {
        cart.push({
            id: id,
            name: name,
            price: parseFloat(price),
            qty: 1
        });
    }
    
    renderCart();
}

function renderCart() {
    const cartItemsContainer = document.querySelector('.cart-items');
    const cartHeader = document.querySelector('.cart-header h3');
    
    cartItemsContainer.innerHTML = '';
    let subtotal = 0;

    cart.forEach(item => {
        let itemTotal = item.price * item.qty;
        subtotal += itemTotal;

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

    // Hesabu VAT na Total (VAT 18% kwa mfano)
    let vat = subtotal * 0.18;
    let total = subtotal + vat;

    // Update UI ya jumla
    document.querySelector('.cart-summary').innerHTML = `
        <div class="summary-row">
            <span>Subtotal</span>
            <span>TZS ${subtotal.toLocaleString()}</span>
        </div>
        <div class="summary-row">
            <span>VAT (18%)</span>
            <span>TZS ${vat.toLocaleString()}</span>
        </div>
        <div class="summary-row">
            <span>Discount</span>
            <span>TZS 0</span>
        </div>
        <div class="summary-row total-row">
            <span>TOTAL</span>
            <span>TZS ${total.toLocaleString()}</span>
        </div>
        <button class="btn-checkout" onclick="openCheckoutModal(${total})">Checkout</button>
    `;

    // Update idadi ya vitu kwenye kichwa cha cart
    let totalItems = cart.reduce((sum, item) => sum + item.qty, 0);
    cartHeader.textContent = `Cart (${totalItems})`;
}

function updateQty(id, change) {
    let item = cart.find(item => item.id === id);
    if (item) {
        item.qty += change;
        if (item.qty <= 0) {
            cart = cart.filter(i => i.id !== id); // Ondoa kama qty ni 0
        }
    }
    renderCart();
}

// --- MODAL LOGIC ---
let currentTotal = 0;

function openCheckoutModal(total) {
    if (cart.length === 0) return;
    currentTotal = total;
    document.getElementById('modalTotalAmount').innerText = `TZS ${total.toLocaleString()}`;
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
        changeElement.style.color = '#28A745'; // Green
    } else {
        changeElement.innerText = `TZS ${change.toLocaleString()}`;
        changeElement.style.color = '#DC3545'; // Red
    }
}

function submitSale() {
    let amountPaid = parseFloat(document.getElementById('amountPaidInput').value) || 0;
    
    if (amountPaid < currentTotal) {
        alert("Amount paid is less than total!");
        return;
    }

    // Tuma data kwenda Django
    fetch('/api/checkout/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken') // Tutaunda hii function chini
        },
        body: JSON.stringify({
            cart: cart,
            amount_paid: amountPaid
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert(`Sale Completed!\nReceipt: ${data.receipt_no}\nChange: TZS ${data.change.toLocaleString()}`);
window.location.reload(); // Refresh ukurasa ili stock mpya ionekane
            cart = []; // Safisha cart
            renderCart();
            closeCheckoutModal();
            // TODO: Print Receipt
        } else {
            alert("Error: " + data.error);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert("An error occurred. Please try again.");
    });
}

// Helper function kupata CSRF token kutoka kwenye cookies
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


function togglePaymentType() {
    let paymentType = document.querySelector('input[name="paymentType"]:checked').value;
    let customerSelect = document.getElementById('customerSelect');
    
    if (paymentType === 'credit') {
        customerSelect.required = true;
    } else {
        customerSelect.required = false;
    }
}

// Badilisha submitSale ili itume taarifa za mteja na aina ya malipo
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
            window.location.reload();
        } else {
            alert("Error: " + data.error);
        }
    })
    .catch(error => {
        console.error('Error:', error);
    });
}