import streamlit as st
from utils import load_json, add_to_cart, save_json, save_uploaded_file
import os
from datetime import datetime


MATERIALS_FILE = "materials.json"
UPLOAD_DIR = "uploads/materials"


st.set_page_config(page_title="Art Materials", layout="wide")


# --- Consistent Theme with Art Gallery ---
st.markdown("""
<style>
    :root {
        --primary: #8B4513;       /* Earthy Brown */
        --secondary: #A0522D;     /* Rust */
        --accent: #5C4033;        /* Dark Brown */
        --light: #F8F4E8;         /* Cream */
        --dark: #343434;          /* Dark Gray */
    }


    .stApp {
        background: linear-gradient(160deg, #f5f1e8 0%, #e8e0d0 100%);
        font-family: 'Segoe UI', system-ui, sans-serif;
    }
    
    .material-card {
        background: rgba(255, 255, 255, 0.85);
        border-radius: 12px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        border-left: 4px solid var(--primary);
        transition: transform 0.3s ease;
    }S
    
    .material-card:hover {
        transform: translateY(-5px);
    }
    
    .material-name {
        color: var(--accent);
        font-size: 1.4rem;
        margin-bottom: 0.5rem;
    }
    
    .material-price {
        color: var(--primary);
        font-weight: bold;
        font-size: 1.2rem;
    }
    
    .material-desc {
        color: var(--dark);
        margin: 0.8rem 0;
        line-height: 1.6;
    }
    
    .material-artist {
        color: var(--secondary);
        font-style: italic;
        font-size: 0.9rem;
    }
    
    .stButton>button {
        background-color: var(--primary);
        color: white;
        border-radius: 6px;
        border: none;
        transition: all 0.2s ease;
    }
    
    .stButton>button:hover {
        background-color: var(--accent);
        transform: translateY(-1px);
    }
    
    .header-divider {
        border-bottom: 2px solid var(--primary);
        margin: 1rem 0;
        opacity: 0.3;
    }
    
    .artist-upload-section {
        background: rgba(139, 69, 19, 0.05);
        border-radius: 12px;
        margin-top: 2rem;
        border: 1px dashed var(--primary);
    }
    
    .tab-container {
        margin-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)


# --- Authentication Check ---
if "user" not in st.session_state or not st.session_state.logged_in:
    st.warning("Please login to access art materials.")
    st.stop()


user = st.session_state.user
materials = load_json(MATERIALS_FILE)


# --- Page Header ---
st.markdown("<h1 style='color: var(--accent);'>🎨 Art Materials Marketplace</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: var(--dark); font-size: 1.1rem;'>Discover and share quality art supplies from fellow artists</p>", unsafe_allow_html=True)
st.markdown("<div class='header-divider'></div>", unsafe_allow_html=True)


# --- Tab Layout ---
tab1, tab2 = st.tabs(["Browse Materials", "Your Materials"])


with tab1:
    # --- All Materials Display ---
    if materials:
        cols = st.columns(3)
        for i, material in enumerate(materials):
            with cols[i % 3]:
                with st.container():
                    st.markdown("<div class='material-card'>", unsafe_allow_html=True)
                    
                    # Material Image
                    if material.get('image') and os.path.exists(material['image']):
                        st.image(material['image'], use_container_width=True)  # updated here
                    else:
                        st.image("https://via.placeholder.com/300x200?text=Material+Image", use_container_width=True)  # and here
                    
                    # Material Details
                    st.markdown(f"<div class='material-name'>{material['name']}</div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='material-artist'>by {material.get('artist', 'Unknown Artist')}</div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='material-price'>₹{material['price']}</div>", unsafe_allow_html=True)
                    
                    if 'description' in material:
                        st.markdown(f"<div class='material-desc'>{material['description']}</div>", unsafe_allow_html=True)
                    
                    if 'category' in material:
                        st.markdown(f"**Category:** {material['category']}")
                    
                    if st.button(f"🛒 Add to Cart", key=f"mat_cart_{material['id']}"):
                        add_to_cart(user['username'], material)
                        st.success(f"Added {material['name']} to cart!")
                    
                    st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.info("No materials available yet. Be the first to add some!")


with tab2:
    if user.get("user_type") == "artist":
        # --- Artist's Own Materials ---
        artist_materials = [m for m in materials if m.get('artist') == user['username']]
        
        if artist_materials:
            st.markdown(f"<h3>Your Listed Materials ({len(artist_materials)})</h3>", unsafe_allow_html=True)
            for material in artist_materials:
                with st.container():
                    st.markdown("<div class='material-card'>", unsafe_allow_html=True)
                    
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        if material.get('image') and os.path.exists(material['image']):
                            st.image(material['image'], width=200)  # you can change to use_container_width=True if you want
                        st.markdown(f"<div class='material-name'>{material['name']}</div>", unsafe_allow_html=True)
                        st.markdown(f"<div class='material-price'>₹{material['price']}</div>", unsafe_allow_html=True)
                    
                    with col2:
                        if st.button(f"❌ Remove", key=f"del_{material['id']}"):
                            materials.remove(material)
                            save_json(MATERIALS_FILE, materials)
                            st.success("Material removed!")
                            st.experimental_rerun()
                    
                    st.markdown("</div>", unsafe_allow_html=True)
        
        # --- Artist Upload Form ---
        with st.expander("➕ List New Material", expanded=False):
            with st.form("material_form", clear_on_submit=True):
                st.markdown("<h3>List Your Art Material</h3>", unsafe_allow_html=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    name = st.text_input("Material Name*")
                    price = st.number_input("Price (₹)*", min_value=0)
                with col2:
                    category = st.selectbox("Category*", ["Paints", "Brushes", "Canvas", "Paper", "Tools", "Other"])
                    image_file = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png"])
                
                description = st.text_area("Description*", help="Describe the material, condition, and any important details")
                
                submitted = st.form_submit_button("List Material")
                
                if submitted:
                    if name and price and description:
                        # Handle image upload
                        image_path = ""
                        if image_file:
                            if not os.path.exists(UPLOAD_DIR):
                                os.makedirs(UPLOAD_DIR)
                            image_path = save_uploaded_file(image_file, "materials")
                        
                        # Generate new material ID
                        new_id = max(m.get('id', 0) for m in materials) + 1 if materials else 1
                        
                        new_material = {
                            "id": new_id,
                            "name": name,
                            "price": price,
                            "category": category,
                            "description": description,
                            "image": image_path,
                            "artist": user['username'],
                            "listed_date": datetime.now().strftime("%Y-%m-%d")
                        }
                        
                        materials.append(new_material)
                        save_json(MATERIALS_FILE, materials)
                        st.success("Material listed successfully!")
                        st.balloons()
                        st.experimental_rerun()
                    else:
                        st.error("Please fill all required fields (*)")
    else:
        st.info("Artist account required to list materials. Switch to an artist account to sell your art supplies.")


# --- Empty Space for Layout ---
st.markdown("<div style='margin-bottom: 50px;'></div>", unsafe_allow_html=True)
