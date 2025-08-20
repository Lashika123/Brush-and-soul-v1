import streamlit as st

# ======= ENHANCED THEME & CSS =======
st.set_page_config(page_title="Brush and Soul", layout="wide", page_icon="🎨")

# Insert custom CSS for styling
st.markdown("""
<style>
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
/* 3D Card */
.card-3d {
    background: white;
    border-radius: 16px;
    margin: 15px 0;
    box-shadow: 0 6px 12px rgba(139, 69, 19, 0.15), 0 10px 24px rgba(139, 69, 19, 0.1);
    transform-style: preserve-3d;
    transition: all 0.4s cubic-bezier(0.2, 0.8, 0.2, 1);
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
.stButton>button {
    background: linear-gradient(145deg, var(--primary), var(--secondary)) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 12px 24px !important;
    transition: all 0.3s ease !important;
}
.stButton>button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 4px 8px rgba(139, 69, 19, 0.2) !important;
}
h1, h2, h3 {
    color: var(--accent);
    font-family: 'Playfair Display', serif;
    font-weight: 600;
}
h1 { font-size: 2.5rem; text-align: center; margin-bottom: 0.5rem; }
.subtitle {
    font-size: 1.2rem;
    text-align: center;
    color: var(--accent);
    margin-bottom: 2rem;
}
</style>
""", unsafe_allow_html=True)

# ======= NAVIGATION BAR =======
nav_cols = st.columns(7)
nav_labels = ["Home", "Artwork", "Blogs", "Tutorials", "Portfolio", "Register", "Login"]
nav_pages = [
    "app.py",
    "pages/05_Artworks.py",
    "pages/06_Blogs.py",
    "pages/08_Tutorials.py",
    "pages/09_Portfolio.py",
    "pages/Register.py",
    "pages/Login.py"
]
for col, label, page in zip(nav_cols, nav_labels, nav_pages):
    if col.button(label):
        st.switch_page(page)

# ======= MAIN CONTENT =======
st.markdown('<div class="card-3d">', unsafe_allow_html=True)
st.markdown('<h1>Welcome To Brush and Soul</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Preserving India\'s Artistic Heritage</p>', unsafe_allow_html=True)
st.markdown("## Featured Artworks", unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)   # Close card wrapper after headers

art_cols = st.columns(3)

artworks = [
    {
        "img": "D:/Brush and soul/uploads/Madhubani.jpg",
        "title": "Madhubani Painting",
        "artist": "Priya Sharma",
        "description": "Classic folk painting from Bihar using natural colors.",
        "materials": "Natural dyes, Handmade paper",
        "state": "Bihar",
        "style": "Madhubani",
        "price": "₹2,500",
        "key": "details1"
    },
    {
        "img": "D:/Brush and soul/uploads/warli1.jpg",
        "title": "Warli Art",
        "artist": "Rajesh Patil",
        "description": "Tribal geometric paintings representing daily life.",
        "materials": "White pigment, MUD background",
        "state": "Maharashtra",
        "style": "Warli",
        "price": "₹1,800",
        "key": "details2"
    },
    {
        "img": "D:/Brush and soul/uploads/kalamkari.jpg",
        "title": "Kalamkari",
        "artist": "Sunita Reddy",
        "description": "Narrative textile painting with hand-drawn motifs.",
        "materials": "Natural dyes, Cotton cloth",
        "state": "Andhra Pradesh",
        "style": "Kalamkari",
        "price": "₹3,200",
        "key": "details3"
    }
]

# Make sure state is set for all artworks
if 'show_artwork_detail' not in st.session_state:
    st.session_state['show_artwork_detail'] = {art['key']: False for art in artworks}

cols = st.columns(3)
for col, art in zip(cols, artworks):
    with col:
        st.image(art["img"], use_container_width=True)
        if st.button("View Details", key=f"view_{art['key']}"):
            # Toggle the detail visibility
            st.session_state['show_artwork_detail'][art['key']] = not st.session_state['show_artwork_detail'][art['key']]
        # Show the detail if toggled on
        if st.session_state['show_artwork_detail'][art['key']]:
            st.markdown(
                f"""
                **Artist:** {art['artist']}  
                **Title:** {art['title']}  
                **Description:** {art['description']}  
                **Materials:** {art['materials']}  
                **State:** {art['state']}  
                **Style:** {art['style']}  
                **Price:** {art['price']}
                """,
                unsafe_allow_html=False
            )



# ======= ABOUT US SECTION =======
st.header("Digital Home for Indian Folk Art")
st.write("""
Our platform serves as a vibrant online marketplace and educational hub dedicated to 
India's traditional folk arts. We connect art lovers with authentic regional artisans 
while preserving cultural heritage.
""")

feat_cols = st.columns(2)
with feat_cols[0]:
    with st.expander("**For Art Lovers**", expanded=True):
        st.write("""
        - Discover genuine folk art with complete provenance
        - Secure purchasing experience
        - Detailed artist profiles
        - Artform background information
        """)
with feat_cols[1]:
    with st.expander("**For Artists**", expanded=True):
        st.write("""
        - Dedicated platform to showcase your work
        - Direct access to collectors worldwide
        - Fair compensation for your craft
        - Artist community support
        """)

st.subheader("Our Platform Offers:")
st.write("""
- Curated collections of traditional artworks
- Interactive learning resources
- Cultural preservation initiatives
- Tools for both collectors and creators
""")

action_cols = st.columns([1, 1, 2])
with action_cols[0]:
    if st.button("Explore Artworks", key="explore"):
        st.switch_page("pages/05_Artworks.py")
with action_cols[1]:
    if st.button("Artist Portal", key="portal"):
        st.switch_page("pages/09_Portfolio.py")

st.divider()
st.write("""
*Brush and Soul combines e-commerce functionality with cultural preservation, 
offering a bridge between traditional Indian art and contemporary audiences.*
""")
