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
        <button class="btn-checkout">Checkout</button>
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