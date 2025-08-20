import streamlit as st
import os
import json
import datetime

# File paths
PORTFOLIO_FILE = "portfolios.json"
ARTWORKS_FILE = "artworks.json"
BLOGS_FILE = "blogs.json"
UPLOADS_DIR = "uploads"

# --- Utility functions ---
def load_json(filepath):
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            st.error(f"Error loading JSON file {filepath}: {e}")
    return []

def save_json(filepath, data):
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except Exception as e:
        st.error(f"Error saving JSON file {filepath}: {e}")

def get_portfolio(username, portfolios):
    for entry in portfolios:
        if entry.get("username") == username:
            entry.setdefault("bio", "")
            entry.setdefault("website", "")
            return entry
    return None

def update_portfolio(portfolio):
    portfolio["last_updated"] = datetime.datetime.now().strftime("%Y-%m-%d")
    portfolios = load_json(PORTFOLIO_FILE)
    found = False
    for i, p in enumerate(portfolios):
        if p.get("username") == portfolio.get("username"):
            portfolios[i] = portfolio
            found = True
            break
    if not found:
        portfolios.append(portfolio)
    save_json(PORTFOLIO_FILE, portfolios)
    st.experimental_rerun()

def get_new_id(items):
    return max([item.get("id", 0) for item in items], default=0) + 1

def get_image_path(rel_path):
    if not rel_path:
        return None
    base_dir = os.path.dirname(os.path.abspath(__file__))
    abs_path = rel_path if os.path.isabs(rel_path) else os.path.join(base_dir, rel_path)
    return abs_path if os.path.exists(abs_path) else None


# --- CSS Styling ---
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
    color: black !important;
}
.portfolio-section {
    background: rgba(255, 255, 255, 0.9);
    border-radius: 12px;
    margin-bottom: 2rem;
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    border-left: 5px solid var(--primary);
}
.portfolio-title {
    color: var(--accent);
    font-size: 2rem;
    margin-bottom: 1rem;
    border-bottom: 2px solid var(--primary);
}
.artwork-card, .blog-card {
    border: 1px solid var(--accent);
    border-radius: 10px;
    margin-bottom: 1rem;
    background-color: var(--light);
    box-shadow: 0 2px 8px rgba(92, 64, 51, 0.15);
    display: flex;
    flex-direction: column;
    position: relative;
}
.artwork-image, .blog-image {
    border-radius: 8px;
    margin-bottom: 8px;
    object-fit: cover;
    width: 100%;
    height: auto;
}
.stButton > button {
    background-color: var(--primary);
    color: white !important;
    border-radius: 6px;
    padding: 0.45rem 1.2rem;
    border: none;
    transition: all 0.3s ease;
    font-weight: 600;
    margin-top: 5px;
}
.stButton > button:hover {
    background-color: var(--accent);
    color: white !important;
}
.edit-delete-row {
    display: flex;
    gap: 10px;
    margin-top: 0.5rem;
}
div[data-testid="stExpander"] > div[role="button"] {
    background-color: var(--primary);
    color: white;
    font-weight: 600;
    border-radius: 6px;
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


# --- Simulated Authentication ---
if "user" not in st.session_state:
    # Toggle below to test artist/customer
    # st.session_state.user = {"username": "artist01", "user_type": "artist"}
    st.session_state.user = {"username": "customer01", "user_type": "customer"}
    st.session_state.logged_in = True

user = st.session_state.get("user")
logged_in = st.session_state.get("logged_in", False)

if not user or not logged_in:
    st.warning("Please log in to view portfolios.")
    st.stop()

user_type = user.get("user_type", "customer")
username = user.get("username", "")

# Load data
portfolios = load_json(PORTFOLIO_FILE)
all_artworks = load_json(ARTWORKS_FILE)
all_blogs = load_json(BLOGS_FILE)

artist_usernames = sorted({entry["username"] for entry in portfolios if "username" in entry})

# Select portfolio
if user_type == "artist":
    selected_artist = username
    st.markdown(f"<h1 class='portfolio-title'>🎨 Your Portfolio</h1>", unsafe_allow_html=True)
else:
    if artist_usernames:
        selected_artist = st.selectbox("Select an Artist to View Portfolio", artist_usernames)
        st.markdown(f"<h1 class='portfolio-title'>🎨 {selected_artist}'s Portfolio</h1>", unsafe_allow_html=True)
    else:
        st.warning("No artist portfolios found.")
        st.stop()

# Check ownership
is_owner = (user_type == "artist" and username == selected_artist)

portfolio = get_portfolio(selected_artist, portfolios)
if not portfolio:
    portfolio = {
        "username": selected_artist,
        "bio": "",
        "website": "",
        "last_updated": "",
        "artworks": [],
        "blogs": []
    }

# --- Portfolio edit and upload forms for owner ---
if is_owner:
    with st.expander("📝 Edit Your Portfolio Info", expanded=True):
        with st.form("portfolio_info_form", clear_on_submit=False):
            new_bio = st.text_area("Artist Bio", value=portfolio.get("bio", ""))
            new_website = st.text_input("Website / Social Link", value=portfolio.get("website", ""))
            submitted_info = st.form_submit_button("💾 Save Portfolio Info")
            if submitted_info:
                portfolio["bio"] = new_bio.strip()
                portfolio["website"] = new_website.strip()
                update_portfolio(portfolio)
                st.success("Portfolio info updated successfully!")

    with st.expander("➕ Upload New Artwork", expanded=False):
        with st.form("upload_artwork_form", clear_on_submit=True):
            title = st.text_input("Artwork Title*", max_chars=100)
            materials = st.text_input("Materials Used")
            state = st.text_input("State / Condition")
            style = st.text_input("Art Style/Genre")
            price = st.number_input("Price (INR)*", min_value=0, step=1)
            image_file = st.file_uploader("Artwork Image*", type=["png", "jpg", "jpeg"])
            description = st.text_area("Description")

            submitted_artwork = st.form_submit_button("Upload Artwork")

            if submitted_artwork:
                if not title:
                    st.warning("Please provide the artwork title.")
                elif not image_file:
                    st.warning("Please upload an artwork image.")
                elif price <= 0:
                    st.warning("Price must be greater than zero.")
                else:
                    if not os.path.exists(UPLOADS_DIR):
                        os.makedirs(UPLOADS_DIR)

                    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
                    filename = f"{username}_{timestamp}_{image_file.name}"
                    filepath = os.path.join(UPLOADS_DIR, filename)
                    with open(filepath, "wb") as f:
                        f.write(image_file.getbuffer())

                    artworks = load_json(ARTWORKS_FILE)
                    new_id = get_new_id(artworks)

                    new_artwork = {
                        "id": new_id,
                        "artist": username,
                        "title": title,
                        "materials": materials,
                        "state": state,
                        "style": style,
                        "price": price,
                        "image": filepath,
                        "description": description,
                        "upload_date": str(datetime.date.today())
                    }
                    artworks.append(new_artwork)
                    save_json(ARTWORKS_FILE, artworks)
                    st.success("Artwork uploaded successfully!")

    with st.expander("➕ Upload New Blog", expanded=False):
        with st.form("upload_blog_form", clear_on_submit=True):
            blog_title = st.text_input("Blog Title*", max_chars=150)
            blog_content = st.text_area("Content*", height=200)
            blog_image_file = st.file_uploader("Blog Image (optional)", type=["png", "jpg", "jpeg"])

            submitted_blog = st.form_submit_button("Upload Blog")

            if submitted_blog:
                if not blog_title:
                    st.warning("Please provide a blog title.")
                elif not blog_content.strip():
                    st.warning("Please write some blog content.")
                else:
                    blog_image_path = ""
                    if blog_image_file is not None:
                        if not os.path.exists(UPLOADS_DIR):
                            os.makedirs(UPLOADS_DIR)
                        timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
                        blog_image_name = f"{username}_{timestamp}_{blog_image_file.name}"
                        blog_image_path = os.path.join(UPLOADS_DIR, blog_image_name)
                        with open(blog_image_path, "wb") as f:
                            f.write(blog_image_file.getbuffer())

                    blogs = load_json(BLOGS_FILE)
                    new_id = get_new_id(blogs)

                    new_blog = {
                        "id":  new_id,
                        "author": username,
                        "title": blog_title,
                        "content": blog_content,
                        "image": blog_image_path,
                        "upload_date": str(datetime.date.today())
                    }
                    blogs.append(new_blog)
                    save_json(BLOGS_FILE, blogs)
                    st.success("Blog uploaded successfully!")

# --- Display bio and website (readonly) ---
st.markdown("<div class='portfolio-section'>", unsafe_allow_html=True)
st.markdown("### Artist Bio")
st.markdown(portfolio.get("bio") or "_Not provided_")
st.markdown("### Website / Social Link")
website_link = portfolio.get("website")
if website_link:
    st.markdown(f"[{website_link}]({website_link})")
else:
    st.markdown("_Not provided_")
st.markdown("</div>", unsafe_allow_html=True)

# Filter artworks and blogs for selected artist
artist_artworks = [a for a in all_artworks if a.get("artist") == selected_artist]
artist_blogs = [b for b in all_blogs if b.get("author") == selected_artist]

# ---- Artworks display with conditional Edit/Delete for owner ----
st.markdown("<div class='portfolio-section'>", unsafe_allow_html=True)
st.markdown("<h2>Artworks</h2>", unsafe_allow_html=True)
if not artist_artworks:
    st.info("No artworks to display.")
else:
    cols = st.columns(3)
    for art in artist_artworks:
        col_idx = artist_artworks.index(art) % 3
        col = cols[col_idx]
        edit_key = f"edit_artwork_{art['id']}"

        with col:
            st.markdown("<div class='artwork-card'>", unsafe_allow_html=True)

            if is_owner and st.session_state.get(edit_key, False):
                # Editing form (only owner)
                with st.form(f"edit_form_{art['id']}", clear_on_submit=False):
                    new_title = st.text_input("Artwork Title", value=art.get("title", ""))
                    new_materials = st.text_input("Materials Used", value=art.get("materials", ""))
                    new_state = st.text_input("State / Condition", value=art.get("state", ""))
                    new_style = st.text_input("Art Style/Genre", value=art.get("style", ""))
                    new_price = st.number_input("Price (INR)", min_value=0, step=1, value=int(art.get("price", 0)))
                    new_description = st.text_area("Description", value=art.get("description", ""))

                    submitted_edit = st.form_submit_button("Save")
                    cancel_edit = st.form_submit_button("Cancel")

                    if submitted_edit:
                        artworks = load_json(ARTWORKS_FILE)
                        for i, a in enumerate(artworks):
                            if a.get("id") == art["id"]:
                                artworks[i]["title"] = new_title.strip()
                                artworks[i]["materials"] = new_materials.strip()
                                artworks[i]["state"] = new_state.strip()
                                artworks[i]["style"] = new_style.strip()
                                artworks[i]["price"] = new_price
                                artworks[i]["description"] = new_description.strip()
                                break
                        save_json(ARTWORKS_FILE, artworks)
                        st.session_state[edit_key] = False
                        st.rerun()

                    if cancel_edit:
                        st.session_state[edit_key] = False
                        st.rerun()

            else:
                st.markdown(f"### {art.get('title', 'Untitled')}")
                image_path = art.get("image")
                if image_path and os.path.exists(image_path):
                    st.image(image_path, use_container_width=True, caption=art.get("title"))
                else:
                    st.markdown("_No image_")

                with st.expander("View Details"):
                    st.markdown(f"**Description:** {art.get('description', '_No description provided_')}")
                    st.markdown(f"**Materials:** {art.get('materials', '_Not specified_')}")
                    st.markdown(f"**State:** {art.get('state', '_Unknown_')}")
                    st.markdown(f"**Style:** {art.get('style', '_Unknown_')}")
                    st.markdown(f"**Price:** ₹{art.get('price', 0)}")
                    st.markdown(f"**Upload Date:** {art.get('upload_date', '-')}")

                    if is_owner:
                        st.markdown('<div class="edit-delete-row">', unsafe_allow_html=True)
                        if st.button("Edit", key=f"edit_btn_{art['id']}"):
                            st.session_state[edit_key] = True
                            st.rerun()
                        if st.button("Delete", key=f"delete_btn_{art['id']}"):
                            artworks = load_json(ARTWORKS_FILE)
                            artworks = [a for a in artworks if a.get("id") != art["id"]]
                            save_json(ARTWORKS_FILE, artworks)
                            st.rerun()
                        st.markdown('</div>', unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

# ---- Blogs display with conditional Edit/Delete for owner ----
st.markdown("<div class='portfolio-section'>", unsafe_allow_html=True)
st.markdown("<h2>Blogs</h2>", unsafe_allow_html=True)
if not artist_blogs:
    st.info("No blogs to display.")
else:
    for blog in artist_blogs:
        edit_key = f"edit_blog_{blog['id']}"
        with st.container():
            if is_owner and st.session_state.get(edit_key, False):
                # Edit form (only owner)
                with st.form(f"edit_blog_form_{blog['id']}", clear_on_submit=False):
                    new_title = st.text_input("Blog Title", value=blog.get("title", ""))
                    new_content = st.text_area("Content", value=blog.get("content", ""))
                    st.markdown("Note: Editing image currently not supported.")
                    submitted_edit = st.form_submit_button("Save")
                    cancel_edit = st.form_submit_button("Cancel")

                    if submitted_edit:
                        blogs = load_json(BLOGS_FILE)
                        for i, b in enumerate(blogs):
                            if b.get("id") == blog["id"]:
                                blogs[i]["title"] = new_title.strip()
                                blogs[i]["content"] = new_content.strip()
                                break
                        save_json(BLOGS_FILE, blogs)
                        st.session_state[edit_key] = False
                        st.rerun()

                    if cancel_edit:
                        st.session_state[edit_key] = False
                        st.rerun()

            else:
                st.markdown("<div class='blog-card'>", unsafe_allow_html=True)
                st.markdown(f"### {blog.get('title', 'Untitled')}")
                blog_image_path = get_image_path(blog.get("image"))
                if blog_image_path:
                    st.image(blog_image_path, use_container_width=True)
                with st.expander("View Details"):
                    st.markdown(blog.get("content", ""))
                    if is_owner:
                        st.markdown('<div class="edit-delete-row">', unsafe_allow_html=True)
                        if st.button("Edit", key=f"edit_blog_btn_{blog['id']}"):
                            st.session_state[edit_key] = True
                            st.experimental_rerun()
                        if st.button("Delete", key=f"delete_blog_btn_{blog['id']}"):
                            blogs = load_json(BLOGS_FILE)
                            blogs = [b for b in blogs if b.get("id") != blog["id"]]
                            save_json(BLOGS_FILE, blogs)
                            st.experimental_rerun()
                        st.markdown('</div>', unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)
