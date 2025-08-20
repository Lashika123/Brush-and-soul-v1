import streamlit as st
import json
from utils import get_orders,remove_order_by_id, load_json, ARTWORKS_FILE
import datetime

# --- Page config ---
st.set_page_config(page_title="Dashboard", layout="wide")

# --- Custom CSS Styling ---
st.markdown("""
<style>
    /* -- your CSS exactly as you had it -- */
    :root {
        --primary: #8B4513;
        --secondary: #A0522D;
        --accent: #5C4033;
        --light: #F8F4E8;
        --dark: #343434;
    }
    .stApp {
        background: linear-gradient(160deg, #f5f1e8 0%, #e8e0d0 100%);
        font-family: 'Segoe UI', system-ui, sans-serif;
    }
    .card-3d {
        background: white;
        border-radius: 16px;
        padding: 25px;
        margin: 15px 0;
        box-shadow: 0 6px 12px rgba(139, 69, 19, 0.15), 0 10px 24px rgba(139, 69, 19, 0.1);
        position: relative;
        overflow: hidden;
        border: 1px solid rgba(255, 255, 255, 0.3);
    }
    .card-3d:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 24px rgba(139, 69, 19, 0.2), 0 16px 32px rgba(139, 69, 19, 0.15);
    }
    .card-3d::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 4px;
        background: linear-gradient(90deg, var(--primary), var(--secondary));
    }
    h1, h2, h3 {
        color: var(--accent);
        font-family: 'Playfair Display', serif;
        font-weight: 600;
    }
    .stButton>button {
        border-radius: 12px;
        padding: 10px 20px;
        font-weight: 500;
        transition: all 0.3s ease;
        border: none;
        background: linear-gradient(145deg, var(--primary), var(--secondary));
        color: white;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(139, 69, 19, 0.2);
    }
    .danger-btn {
        background: linear-gradient(145deg, #a52a2a, #8b0000);
    }
    .header {
        color: var(--accent);
        margin-bottom: 16px;
        font-family: 'Playfair Display', serif;
        position: relative;
    }
    .header:after {
        content: '';
        position: absolute;
        width: 100%; height: 3px;
        bottom: -5px; left: 0;
        background: linear-gradient(90deg, var(--primary), var(--secondary));
        border-radius: 3px;
    }
    .divider {
        height: 1px;
        margin: 24px 0;
        background: linear-gradient(90deg, transparent, rgba(139, 69, 19, 0.5), transparent);
    }
    .artwork-card {
        border-left: 4px solid var(--primary);
        padding-left: 20px;
        margin-bottom: 20px;
        background: rgba(139, 69, 19, 0.05);
    }
    .order-item {
        background: rgba(248, 244, 232, 0.7);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
        border-left: 3px solid var(--primary);
        transition: all 0.3s ease;
    }
    .order-item:hover {
        transform: translateX(5px);
        background: rgba(139, 69, 19, 0.05);
    }
    .action-card {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 16px;
        padding: 20px;
        text-align: center;
        cursor: pointer;
        transition: all 0.3s ease;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: center;
        box-shadow: 0 4px 8px rgba(139, 69, 19, 0.1);
        margin-bottom: 20px;
    }
    .action-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 16px rgba(139, 69, 19, 0.2);
    }
    .action-card h4 {
        color: var(--accent);
        margin-bottom: 8px;
        font-family: 'Playfair Display', serif;
    }
    .action-card p {
        color: #666;
        font-size: 0.9em;
    }
    .welcome-section {
        background: linear-gradient(135deg, rgba(139, 69, 19, 0.1), rgba(160, 82, 45, 0.1));
        border-radius: 20px;
        padding: 30px;
        margin-bottom: 40px;
        text-align: center;
        backdrop-filter: blur(5px);
        border: 1px solid rgba(255, 255, 255, 0.3);
    }
    .empty-state {
        text-align: center;
        padding: 40px 20px;
        border-radius: 16px;
        background: rgba(255, 255, 255, 0.8);
        margin: 20px 0;
        box-shadow: 0 4px 8px rgba(139, 69, 19, 0.1);
    }
    .empty-state-icon {
        font-size: 48px;
        margin-bottom: 16px;
        color: var(--primary);
    }
</style>
""", unsafe_allow_html=True)

# --- Authentication check ---
if "user" not in st.session_state or not st.session_state.logged_in:
    st.warning("Please login to access the dashboard.")
    st.stop()

user = st.session_state.user
username = user.get("username", "User").title()
role = user.get("user_type", "Visitor").lower()  # either 'artist' or 'customer'

# --- Welcome Section ---
st.markdown(f"""
    <div class="welcome-section">
        <h2 style='color: var(--accent); font-family: "Playfair Display", serif;'>Welcome, {username}! 👋</h2>
        <h4 style='color: var(--secondary); font-weight: 400;'>Role: {role.capitalize()}</h4>
        <div class="divider"></div>
    </div>
""", unsafe_allow_html=True)

# ---- SHOW ONLY THE DASHBOARD FOR THE LOGGED-IN USER TYPE ----

if role == "artist":
    # ---------- ARTIST DASHBOARD ----------
    spacer1, main_col, spacer2 = st.columns([1, 3, 1])

    with main_col:
        st.markdown("<h2 class='header'>🎨 Artist's Hub</h2>", unsafe_allow_html=True)
        st.markdown("<div style='margin-bottom:30px;'></div>", unsafe_allow_html=True)  # Adds vertical space after header

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("""
            <div class="action-card">
                <h4>🆕 Upload New Artwork</h4>
                <p>Add your new artwork to the gallery</p>
            """, unsafe_allow_html=True)
            if st.button("➕ Add Artwork", key="upload_artwork_btn"):
                st.switch_page("pages/05_Artworks.py")
            st.markdown("</div>", unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div class="action-card">
                <h4>📝 Manage Your Blogs</h4>
                <p>Create or edit your art blogs</p>
            """, unsafe_allow_html=True)
            if st.button("📝 Open Blog Manager", key="manage_blogs_btn"):
                st.switch_page("pages/06_Blogs.py")
            st.markdown("</div>", unsafe_allow_html=True)
        with col3:
            st.markdown("""
            <div class="action-card">
                <h4>🖼️ View Portfolio</h4>
                <p>See your complete portfolio</p>
            """, unsafe_allow_html=True)
            if st.button("🎨 View My Portfolio", key="view_portfolio_btn"):
                st.switch_page("pages/09_Portfolio.py")
            st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

        # Artworks Section for artist
        st.markdown("<h3 class='header'>🗂 Your Artwork Collection</h3>", unsafe_allow_html=True)
        artworks_all = load_json(ARTWORKS_FILE)
        my_artworks = [art for art in artworks_all if art.get('artist') == user['username']]

        if my_artworks:
            for idx, art in enumerate(my_artworks):
                title = art.get('title', 'Untitled')
                price = art.get('price', 'N/A')
                description = art.get('description', '')

                with st.container():
                    st.markdown(f"""
                        <div class="card-3d artwork-card">
                            <h4>🎨 {title}</h4>
                            <p><strong>Price:</strong> ₹{price}</p>
                            <p>{description[:100]}...</p>
                        </div>
                    """, unsafe_allow_html=True)

                    with st.expander("✏️ Edit Artwork Details", expanded=False):
                        new_title = st.text_input("Title", value=title, key=f"title-{idx}")
                        new_price = st.number_input(
                            "Price (INR)",
                            value=float(price) if str(price).replace(".", "", 1).isdigit() else 0,
                            key=f"price-{idx}",
                            min_value=0.0,
                            step=100.0
                        )
                        new_description = st.text_area("Description", value=description, key=f"desc-{idx}")

                        col_edit, col_delete = st.columns(2)
                        with col_edit:
                            if st.button("💾 Save Changes", key=f"save-{idx}"):
                                artworks_all = load_json(ARTWORKS_FILE)
                                for i, a in enumerate(artworks_all):
                                    if a.get('artist') == user['username'] and a.get('title') == title:
                                        artworks_all[i]['title'] = new_title
                                        artworks_all[i]['price'] = new_price
                                        artworks_all[i]['description'] = new_description
                                        break
                                with open(ARTWORKS_FILE, 'w') as f:
                                    json.dump(artworks_all, f, indent=2)
                                st.success(f"Artwork '{new_title}' updated successfully!")
                                st.rerun()
                        with col_delete:
                            if st.button("🗑️ Delete Artwork", key=f"delete-{idx}"):
                                confirm = st.checkbox(
                                    f"Are you sure you want to delete '{title}'?", key=f"confirm-{idx}")
                                if confirm:
                                    artworks_all = [a for a in artworks_all if not (
                                        a.get('artist') == user['username'] and a.get('title') == title)]
                                    with open(ARTWORKS_FILE, 'w') as f:
                                        json.dump(artworks_all, f, indent=2)
                                    st.success(f"Artwork '{title}' deleted.")
                                    st.rerun()
        else:
            st.markdown("""
                <div class="empty-state">
                    <div class="empty-state-icon">✨</div>
                    <h4 style="color: var(--accent);">No Artworks Yet</h4>
                    <p>You haven't uploaded any artworks yet.</p>
                </div>
            """, unsafe_allow_html=True)
            if st.button("➕ Add Artwork", key="empty_upload_artwork_btn"):
                st.switch_page("pages/05_Artworks.py")

elif role == "customer":
    # ---------- CUSTOMER DASHBOARD ----------
    
    st.markdown("<h2 class='header'>🛍️ Customer's Corner</h2>", unsafe_allow_html=True)
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
        <div class="action-card" style="pointer-events:none;">
            <h4>🎨 Browse Art</h4>
            <p>Explore beautiful artworks</p>
        </div>
    """, unsafe_allow_html=True)
    if st.button("🎨 Browse Art", key="browse_art_btn"):
        st.switch_page("pages/05_Artworks.py")

with col2:
    st.markdown("""
        <div class="action-card" style="pointer-events:none;">
            <h4>🛒 Shop Supplies</h4>
            <p>Find art materials</p>
        </div>
    """, unsafe_allow_html=True)
    if st.button("🛒 Shop Supplies", key="shop_supplies_btn"):
        st.switch_page("pages/07_Materials.py")

with col3:
    st.markdown("""
        <div class="action-card" style="pointer-events:none;">
            <h4>📚 Learn</h4>
            <p>Access tutorials</p>
        </div>
    """, unsafe_allow_html=True)
    if st.button("📚 Learn", key="learn_btn"):
        st.switch_page("pages/08_Tutorials.py")

with col4:
    st.markdown("""
        <div class="action-card" style="pointer-events:none;">
            <h4>🛍️ View Cart</h4>
            <p>Check your cart</p>
        </div>
    """, unsafe_allow_html=True)
    if st.button("🛍️ View Cart", key="view_cart_btn"):
        st.switch_page("pages/10_Cart.py")

st.markdown("<div class='divider'></div>", unsafe_allow_html=True)


# --- Fetch orders for the logged-in user ---
username = st.session_state.user.get("username", "User").title()
my_orders = get_orders(username)

st.markdown("<h3 class='header'>📦 Your Order History</h3>", unsafe_allow_html=True)

if my_orders:
    # Cache orders in session state for smooth UI updates
    if 'orders_cache' not in st.session_state:
        st.session_state.orders_cache = my_orders.copy()

    orders_to_show = st.session_state.orders_cache
    deleted_any = False

    for idx, order in enumerate(orders_to_show):
        order_id = order.get("order_id", f"unknown_{idx}")
        raw_order_date = order.get('date') or order.get('order_date') or None

        # Format the order date as dd-mm-yyyy (no time)
        if raw_order_date:
            try:
                parsed_date = datetime.datetime.fromisoformat(raw_order_date)
                order_date = parsed_date.strftime("%d-%m-%Y")
            except Exception:
                order_date = raw_order_date
        else:
            order_date = "Date Unknown"

        # Calculate total if missing
        order_total = order.get('total')
        if order_total is None:
            order_total = sum(item.get('price', 0) for item in order.get('items', []))

        with st.container():
            st.markdown(f"""
                <div class="card-3d">
                    <h4>📅 Order Date: {order_date}</h4>
                    <h5>🧑 Username: {username}</h5>
                    <p><strong>Total: ₹{order_total}</strong></p>
                    <div style='margin-top: 10px;'>
            """, unsafe_allow_html=True)

            for item in order.get('items', []):
                item_title = item.get('title', 'Untitled')
                item_price = item.get('price', 'N/A')
                st.markdown(f"""
                    <div class="order-item">
                        <p><strong>{item_title}</strong> (₹{item_price})</p>
                    </div>
                """, unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)

            # Delete Order button
            delete_key = f"delete_order_{order_id}"
            if st.button("🗑️ Delete Order", key=delete_key):
                # Remove from visual cache
                st.session_state.orders_cache = [
                    o for o in st.session_state.orders_cache if o.get("order_id") != order_id
                ]
                # Remove from backend persistent store
                try:
                    remove_order_by_id(order_id)
                    st.success(f"Order {order_id} deleted successfully!")
                except Exception as e:
                    st.error(f"Failed to delete order {order_id}: {e}")

                deleted_any = True

            st.markdown("</div>", unsafe_allow_html=True)

    if deleted_any:
        st.rerun()

else:
    st.markdown("""
        <div class="empty-state">
            <div class="empty-state-icon">🛒</div>
            <h4 style="color: var(--accent);">No Orders Yet</h4>
            <p>You haven't placed any orders yet.</p>
        </div>
    """, unsafe_allow_html=True)

    if st.button("🎨 Browse Artworks"):
        st.switch_page("pages/05_Artworks.py")