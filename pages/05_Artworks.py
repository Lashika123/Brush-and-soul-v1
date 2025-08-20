import streamlit as st
import datetime
import os
from utils import load_json, get_new_artwork_id, save_artwork, add_to_cart, remove_artwork, update_artwork

ARTWORKS_FILE = "artworks.json"
UPLOADS_DIR = "uploads"

# --- CSS styling ---
st.markdown("""
<style>
    :root {
        --primary: #8B4513;        /* Earthy Brown */
        --secondary: #A0522D;      /* Rust */
        --accent: #5C4033;         /* Dark Brown */
        --light: #F8F4E8;          /* Cream */
        --dark: #343434;           /* Dark Gray */
    }
    body, .stApp, .stApp * {
        color: black !important;  /* All text black */
    }
    .stApp {
        background: linear-gradient(160deg, #f5f1e8 0%, #e8e0d0 100%);
        font-family: 'Segoe UI', system-ui, sans-serif;
    }
    .art-card {
        background-color: var(--light);
        border-radius: 12px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.12);
        border-left: 5px solid var(--primary);
        display: flex;
        flex-direction: column;
        height: 100%;
    }
    .art-title {
        color: var(--accent);
        font-size: 1.4rem;
        font-weight: bold;
        margin-bottom: 0.3rem;
    }
    .art-artist {
        font-size: 1.0rem;
        margin-bottom: 0.5rem;
        color: var(--secondary);
        font-style: italic;
    }
    .art-price {
        font-weight: 600;
        color: var(--primary);
        margin-top: 0.5rem;
    }
    /* Buttons styling */
    .stButton > button {
        background-color: var(--primary);
        color: white !important;
        border-radius: 6px;
        padding: 0.45rem 1.2rem;
        border: none;
        transition: all 0.3s ease;
        width: 100%;
        margin-top: 0.5rem;
        cursor: pointer;
    }
    .stButton > button:hover {
        background-color: var(--accent);
        color: white !important;
    }
    /* Expander button styled like a brown button */
    div[data-testid="stExpander"] > div[role="button"] {
        background-color: var(--primary);
        color: white;
        font-weight: 600;
        border-radius: 6px;
        padding: 0.35rem 1rem;
        user-select: none;
        cursor: pointer;
        transition: background-color 0.3s ease;
        margin-bottom: 0.5rem;
    }
    div[data-testid="stExpander"] > div[role="button"]:hover {
        background-color: var(--accent);
        color: white;
    }
</style>
""", unsafe_allow_html=True)

st.title("🎨 Artworks Gallery")

# --- Authentication check ---
if "user" not in st.session_state or not st.session_state.get("logged_in", False):
    st.warning("Please login to view or upload artworks.")
    st.stop()

user = st.session_state.user
user_type = user.get("user_type", "customer")
username = user.get("username", "")

# Load artworks
artworks = load_json(ARTWORKS_FILE)

# Initialize toggle states for edit forms
if 'show_edit_form' not in st.session_state:
    st.session_state['show_edit_form'] = {}
for art in artworks:
    art_id = art.get('id')
    if art_id is not None and art_id not in st.session_state['show_edit_form']:
        st.session_state['show_edit_form'][art_id] = False

def toggle_edit(art_id):
    st.session_state['show_edit_form'][art_id] = not st.session_state['show_edit_form'][art_id]

if user_type == "artist":
    # Upload new artwork form
    st.subheader("Upload New Artwork")
    with st.form("upload_artwork", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            title = st.text_input("Title*")
            materials = st.text_input("Materials")
            state = st.text_input("State / Condition")
        with col2:
            price = st.number_input("Price (INR)*", min_value=0, step=1)
            style = st.text_input("Art Style / Genre")
            image_file = st.file_uploader("Artwork Image*", type=["png", "jpg", "jpeg"])

        description = st.text_area("Description")
        submitted = st.form_submit_button("Upload Artwork")

        if submitted:
            if not title or not image_file or price == 0:
                st.warning("Please fill all required fields (marked with *)")
            else:
                # Ensure uploads folder exists
                if not os.path.exists(UPLOADS_DIR):
                    os.makedirs(UPLOADS_DIR)

                filename = f"{username}_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}_{image_file.name}"
                filepath = os.path.join(UPLOADS_DIR, filename)
                try:
                    with open(filepath, "wb") as f:
                        f.write(image_file.getbuffer())
                except Exception as e:
                    st.error(f"Failed to save image file: {e}")
                    st.stop()

                new_id = get_new_artwork_id()
                artwork = {
                    "id": new_id,
                    "artist": username,
                    "title": title,
                    "description": description,
                    "materials": materials,
                    "state": state,
                    "style": style,
                    "price": price,
                    "image": filepath,
                    "upload_date": str(datetime.date.today()),
                }
                save_artwork(artwork)
                st.success("Artwork uploaded successfully!")
                st.balloons()
                # Reload artworks after upload
                artworks = load_json(ARTWORKS_FILE)
                st.session_state['show_edit_form'][new_id] = False

    # Display artist's artworks with edit/delete buttons
    st.subheader("Your Artworks")
    artist_artworks = [a for a in artworks if a.get('artist') == username]

    if not artist_artworks:
        st.info("You haven't uploaded any artworks yet.")
    else:
        cols = st.columns(3)
        for idx, art in enumerate(artist_artworks):
            col = cols[idx % 3]
            art_id = art.get('id')
            with col:
                st.markdown('<div class="art-card">', unsafe_allow_html=True)
                st.markdown(f'<div class="art-title">{art.get("title", "Untitled")}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="art-artist">by {art.get("artist", "Unknown Artist")}</div>', unsafe_allow_html=True)

                if art.get('image') and os.path.exists(art['image']):
                    st.image(art['image'], use_container_width=True)
                else:
                    st.markdown(
                        '<div style="width:100%;height:180px;background:#f5f1e8;border-radius:8px;display:flex;'
                        'align-items:center;justify-content:center;color:#A0522D;font-style:italic;">No Image Available</div>',
                        unsafe_allow_html=True)

                with st.expander("View Details", expanded=False):
                    st.markdown(f"**Description:** {art.get('description', 'N/A')}")
                    st.markdown(f"**Materials:** {art.get('materials', 'Not specified')}")
                    st.markdown(f"**State:** {art.get('state', 'Unknown')}")
                    st.markdown(f"**Style:** {art.get('style', 'Unknown')}")
                    st.markdown(f"**Price:** ₹{art.get('price', 'N/A')}")
                    st.markdown(f"**Upload Date:** {art.get('upload_date', '-')}")
                    
                    if st.button("Add to Cart", key=f"addtocart_{art_id}"):
                        add_to_cart(art)
                        st.success(f"Added '{art.get('title', 'artwork')}' to cart!")

                    edit_col, del_col = st.columns(2)
                    with edit_col:
                        if not st.session_state['show_edit_form'].get(art_id, False):
                            if st.button("Edit", key=f"edit_{art_id}"):
                                toggle_edit(art_id)
                    with del_col:
                        if st.button("Delete", key=f"delete_{art_id}"):
                            if remove_artwork(art_id):
                                st.success("Artwork deleted!")
                                st.rerun()

                # Show edit form if toggled on
                if st.session_state['show_edit_form'].get(art_id, False):
                    with st.form(key=f"edit_form_{art_id}"):
                        new_title = st.text_input("Title", value=art.get('title', ''), key=f"title_{art_id}")
                        new_description = st.text_area("Description", value=art.get('description', ''), key=f"desc_{art_id}")
                        new_materials = st.text_input("Materials", value=art.get('materials', ''), key=f"mat_{art_id}")
                        new_state = st.text_input("State", value=art.get('state', ''), key=f"state_{art_id}")
                        new_style = st.text_input("Art Style", value=art.get('style', ''), key=f"style_{art_id}")
                        new_price = st.number_input("Price (INR)", min_value=0, value=art.get('price', 0), key=f"price_{art_id}")
                        new_image_file = st.file_uploader(
                            "Change Image (leave empty to keep current)",
                            type=["png", "jpg", "jpeg"],
                            key=f"img_{art_id}")

                        submitted = st.form_submit_button("Save")
                        cancel = st.form_submit_button("Cancel")

                        if submitted:
                            updated_artwork = {
                                "id": art_id,
                                "artist": username,
                                "title": new_title.strip(),
                                "description": new_description.strip(),
                                "materials": new_materials.strip(),
                                "state": new_state.strip(),
                                "style": new_style.strip(),
                                "price": new_price,
                                "image": art['image'],  # keep old image by default
                                "upload_date": art.get('upload_date', str(datetime.date.today()))
                            }

                            if new_image_file:
                                if not os.path.exists(UPLOADS_DIR):
                                    os.makedirs(UPLOADS_DIR)
                                filename = f"{username}_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}_{new_image_file.name}"
                                filepath = os.path.join(UPLOADS_DIR, filename)
                                with open(filepath, "wb") as f:
                                    f.write(new_image_file.getbuffer())
                                updated_artwork['image'] = filepath

                            if update_artwork(art_id, updated_artwork):
                                st.success("Artwork updated successfully!")
                                st.session_state['show_edit_form'][art_id] = False
                                st.rerun()

                        if cancel:
                            st.session_state['show_edit_form'][art_id] = False
                            st.rerun()

                st.markdown('</div>', unsafe_allow_html=True)

else:
    # Customers and others see all artworks readonly gallery
    st.subheader("Artworks Gallery")

    if not artworks:
        st.info("No artworks available at the moment.")
    else:
        cols = st.columns(3)
        for idx, art in enumerate(artworks):
            col = cols[idx % 3]
            art_id = art.get('id')
            with col:
                st.markdown('<div class="art-card">', unsafe_allow_html=True)
                st.markdown(f'<div class="art-title">{art.get("title", "Untitled")}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="art-artist">by {art.get("artist", "Unknown Artist")}</div>', unsafe_allow_html=True)

                if art.get('image') and os.path.exists(art['image']):
                    st.image(art['image'], use_container_width=True)
                else:
                    st.markdown(
                        '<div style="width:100%;height:180px;background:#f5f1e8;border-radius:8px;display:flex;'
                        'align-items:center;justify-content:center;color:#A0522D;font-style:italic;">No Image Available</div>',
                        unsafe_allow_html=True)

                with st.expander("View Details"):
                    st.markdown(f"**Description:** {art.get('description', 'N/A')}")
                    st.markdown(f"**Materials:** {art.get('materials', 'Not specified')}")
                    st.markdown(f"**State:** {art.get('state', 'Unknown')}")
                    st.markdown(f"**Style:** {art.get('style', 'Unknown')}")
                    st.markdown(f"**Price:** ₹{art.get('price', 'N/A')}")
                    st.markdown(f"**Upload Date:** {art.get('upload_date', '-')}")
                    # Add to cart button
                    if st.button("Add to Cart", key=f"addtocart_{art_id}"):
                        add_to_cart(username, art)
                        st.success(f"Added '{art.get('title', 'artwork')}' to cart!")

                st.markdown('</div>', unsafe_allow_html=True)
