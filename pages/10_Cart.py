import streamlit as st
from utils import load_json, clear_cart, place_order, CART_FILE, save_json
import os
st.set_page_config(page_title="Shopping Cart", layout="wide")

# --- Theme Setup ---
st.markdown(f"""
<style>
    :root {{
        --primary: #8B4513;       /* Earthy Brown */
        --secondary: #A0522D;     /* Rust */
        --accent: #5C4033;        /* Dark Brown */
        --light: #F8F4E8;         /* Cream */
        --dark: #343434;          /* Dark Gray */
    }}

    .stApp {{
        background: linear-gradient(160deg, #f5f1e8 0%, #e8e0d0 100%);
        font-family: 'Segoe UI', system-ui, sans-serif;
    }}
    
    .cart-container {{
        max-width: 900px;
        margin: 0 auto;
    }}
    
    .cart-item {{
        background: rgba(255, 255, 255, 0.9);
        border-radius: 12px;
        margin: 1rem 0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        border-left: 4px solid var(--primary);
        transition: all 0.3s ease;
    }}
    
    .cart-item:hover {{
        transform: translateY(-3px);
        box-shadow: 0 6px 16px rgba(0,0,0,0.15);
    }}
    
    .item-title {{
        color: var(--accent);
        font-size: 1.4rem;
        margin-bottom: 0.5rem;
    }}
    
    .item-price {{
        color: var(--primary);
        font-weight: bold;
        font-size: 1.2rem;
    }}
    
    .total-section {{
        background: rgba(255, 255, 255, 0.9);
        border-radius: 12px;
        margin: 2rem 0;
        border-top: 4px solid var(--primary);
    }}
    
    .total-amount {{
        color: var(--accent);
        font-size: 1.5rem;
        font-weight: bold;
    }}
    
    .empty-cart {{
        color: var(--secondary);
        text-align: center;
        font-size: 1.2rem;
        padding: 3rem;
        background: rgba(255,255,255,0.7);
        border-radius: 12px;
    }}
    
    .stButton>button {{
        background-color: var(--primary);
        color: white;
        border-radius: 8px;
        padding: 0.7rem 1.5rem;
        border: none;
        transition: all 0.3s ease;
        font-size: 1rem;
    }}
    
    .stButton>button:hover {{
        background-color: var(--accent);
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }}
    
    .remove-btn {{
        background-color: #f5f1e8 !important;
        color: var(--accent) !important;
        border: 1px solid var(--accent) !important;
    }}
    
    .remove-btn:hover {{
        background-color: #e8e0d0 !important;
    }}
    
    .page-title {{
        color: var(--accent);
        text-align: center;
        margin-bottom: 2rem;
        position: relative;
    }}
    
    .page-title:after {{
        content: "";
        display: block;
        width: 100px;
        height: 3px;
        background: var(--primary);
        margin: 0.5rem auto;
    }}
</style>
""", unsafe_allow_html=True)

# --- Authentication Check ---
if "user" not in st.session_state or not st.session_state.logged_in:
    st.warning("Please login to view your cart.")
    st.stop()

user = st.session_state.user

# --- Main Content ---
st.markdown("<div class='cart-container'>", unsafe_allow_html=True)
st.markdown("<h1 class='page-title'>🛒 Your Shopping Cart</h1>", unsafe_allow_html=True)

cart_items = [c for c in load_json(CART_FILE) if c.get('username') == user['username']]

def remove_from_cart(username, item_id):
    cart = load_json(CART_FILE)
    cart = [c for c in cart if not (c.get('username') == username and c['item'].get('id') == item_id)]
    save_json(CART_FILE, cart)

if not cart_items:
    st.markdown('<div class="empty-cart">Your cart is empty.<br>Browse our collection to find something special!</div>', unsafe_allow_html=True)
else:
    total_price = 0
    
    for i, entry in enumerate(cart_items):
        item = entry['item']
        with st.container():
            st.markdown("<div class='cart-item'>", unsafe_allow_html=True)
            
            col1, col2 = st.columns([4, 1])
            with col1:
                st.markdown(f"<div class='item-title'>{item.get('name', item.get('title', 'Untitled'))}</div>", unsafe_allow_html=True)
                st.markdown(f"<div class='item-price'>₹{item.get('price', 'N/A')}</div>", unsafe_allow_html=True)
                
                # Display image if available
                if item.get('image') and os.path.exists(item['image']):
                    st.image(item['image'], width=200)
            
            with col2:
                if st.button("✕ Remove", key=f"remove_{item.get('id', i)}"):
                    remove_from_cart(user['username'], item.get('id'))
                    st.rerun()
            
            total_price += item.get('price', 0)
            st.markdown("</div>", unsafe_allow_html=True)

    # Total and Checkout Section
    with st.container():
        st.markdown("<div class='total-section'>", unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### Order Summary")
            st.markdown(f"<div class='total-amount'>Total: ₹{total_price}</div>", unsafe_allow_html=True)
        with col2:
            if st.button("🚀 Proceed to Checkout", use_container_width=True):
                if total_price > 0:
                    place_order(user['username'], [entry['item'] for entry in cart_items])
                    clear_cart(user['username'])
                    st.success("🎉 Order placed successfully! Thank you for your purchase.")
                    st.balloons()
                    st.rerun()
                else:
                    st.warning("Your cart is empty. Please add items before checking out.")
        st.markdown("</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)  # Close cart-container