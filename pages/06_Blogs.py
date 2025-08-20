import streamlit as st
import os
import json
from datetime import datetime

# --- Paths ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BLOGS_FILE = os.path.join(BASE_DIR, "..", "blogs.json")  # adjust as needed
UPLOAD_DIR = os.path.join(BASE_DIR, "..", "uploads")

# --- Page Config ---
st.set_page_config(
    page_title="Artful Blogs",
    page_icon="📝",
    layout="centered"
)

# --- JSON Helpers ---
def load_blogs():
    if os.path.exists(BLOGS_FILE):
        try:
            with open(BLOGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            st.error(f"Blog JSON read error: {e}")
    return []

def save_blogs(blogs):
    try:
        with open(BLOGS_FILE, "w", encoding="utf-8") as f:
            json.dump(blogs, f, indent=4, ensure_ascii=False)
    except Exception as e:
        st.error(f"Blog save failed: {e}")

def delete_file_if_exists(filepath):
    if filepath and os.path.exists(filepath):
        try:
            os.remove(filepath)
        except Exception as e:
            st.error(f"Error deleting file: {e}")

# --- CSS ---
st.markdown("""
<style>
:root {
        --primary: #8B4513;         /* Earthy Brown */
        --secondary: #A0522D;       /* Rust */
        --accent: #5C4033;          /* Dark Brown */
        --light: #F8F4E8;           /* Cream */
        --dark: #343434;            /* Dark Gray */
    }
    .stApp {
        background: linear-gradient(160deg, #f5f1e8 0%, #e8e0d0 100%);
        font-family: 'Segoe UI', system-ui, sans-serif;
    }
.glass {
    background: rgba(255,255,255,0.9);
    border-radius: 16px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.05);
    margin-bottom: 1.5rem;
}
.blog-title {
    font-size: 1.7rem;
    color: var(--accent);
    font-weight: bold;
    margin-bottom: 0.25rem;
    border-bottom: 2px solid var(--primary);
}
.blog-meta {
    color: var(--secondary);
    font-size: 0.9rem;
    margin-bottom: 0.5rem;
}
.blog-content {
    color: #333;
    line-height: 1.6;
    margin-bottom: 1rem;
}
.stButton > button {
    background-color: var(--primary);
    color: white;
    border-radius: 5px;
    transition: all 0.2s ease;
    margin-top: 0.5rem;
}
.stButton > button:hover {
    background-color: var(--accent);
    transform: translateY(-2px);
}
</style>
""", unsafe_allow_html=True)


# --- Authentication ---
if "user" not in st.session_state or not st.session_state.logged_in:
    st.warning("Please log in to view or write blogs.")
    st.stop()

user = st.session_state.user
username = user.get("username", "")
user_type = user.get("user_type", "customer")

# --- States for edit/delete ---
if "edit_blog_id" not in st.session_state:
    st.session_state.edit_blog_id = None
if "delete_blog_id" not in st.session_state:
    st.session_state.delete_blog_id = None

# --- Blog Creation Form (Artists only) ---
if user_type == "artist":
    st.subheader("📝 Share Your Artistic Journey")
    with st.form("blog_upload_form", clear_on_submit=True):
        title = st.text_input("Blog Title*", placeholder="My journey with watercolor...")
        content = st.text_area("Content*", height=200)
        image_file = st.file_uploader("Featured Image (Optional)", type=["jpg", "jpeg", "png"])
        submitted = st.form_submit_button("Publish")

    if submitted:
        if not title or not content:
            st.error("Title and content are required.")
        else:
            image_path = None
            if image_file:
                os.makedirs(UPLOAD_DIR, exist_ok=True)
                timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
                image_path = os.path.join(UPLOAD_DIR, f"blog_{timestamp}_{image_file.name}")
                with open(image_path, "wb") as f:
                    f.write(image_file.getbuffer())

            blogs = load_blogs()
            blog_entry = {
                "id": datetime.now().strftime("%Y%m%d%H%M%S"),
                "title": title,
                "content": content,
                "author": username,
                "image": image_path,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
            }
            blogs.append(blog_entry)
            save_blogs(blogs)
            st.success("✅ Blog saved successfully!")
            st.balloons()

# --- Blog Display ---
st.markdown("## 🎨 Art Community Blogs")
blogs = load_blogs()

if not blogs:
    st.info("No blogs have been published yet. Be the first to share!")

for idx, blog in enumerate(reversed(blogs)):
    blog_index = len(blogs) - 1 - idx  # index in original list for deletion/edit

    with st.container():
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown(f'<div class="blog-title">{blog.get("title", "Untitled")}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="blog-meta">✍️ {blog.get("author", "Unknown")} &nbsp;&nbsp; 📅 {blog.get("timestamp", "")[:10]}</div>', unsafe_allow_html=True)

        # Show image only if exists
        if blog.get("image") and os.path.exists(blog["image"]):
            st.image(blog["image"], use_container_width=True)

        # Edit mode: show edit form only if edit_blog_id matches
        if st.session_state.edit_blog_id == blog["id"]:
            with st.form(f"edit_form_{blog['id']}"):
                new_title = st.text_input("Edit Title", value=blog["title"])
                new_content = st.text_area("Edit Content", value=blog["content"], height=200)
                new_image_file = st.file_uploader("Replace Image (Optional)", type=["jpg", "jpeg", "png"], key=f"img_{blog['id']}")
                submit_edit = st.form_submit_button("Save Changes")
                cancel_edit = st.form_submit_button("Cancel")

                if submit_edit:
                    blogs[blog_index]["title"] = new_title
                    blogs[blog_index]["content"] = new_content

                    if new_image_file:
                        # Delete old image if exists
                        delete_file_if_exists(blogs[blog_index].get("image"))
                        # Save new image
                        os.makedirs(UPLOAD_DIR, exist_ok=True)
                        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
                        new_path = os.path.join(UPLOAD_DIR, f"blog_{timestamp}_{new_image_file.name}")
                        with open(new_path, "wb") as f:
                            f.write(new_image_file.getbuffer())
                        blogs[blog_index]["image"] = new_path

                    save_blogs(blogs)
                    st.success("Blog updated!")
                    st.session_state.edit_blog_id = None
                    st.rerun()

                if cancel_edit:
                    st.session_state.edit_blog_id = None
                    st.rerun()

        else:
            st.markdown(f'<div class="blog-content">{blog.get("content", "")}</div>', unsafe_allow_html=True)

            # Show buttons only to author
            if user_type == "artist" and blog.get("author") == username:
                col1, col2 = st.columns([1,1])
                with col1:
                    if st.button("✏️ Edit", key=f"edit_{blog['id']}"):
                        st.session_state.edit_blog_id = blog["id"]
                        st.rerun()
                with col2:
                    if st.button("🗑️ Delete", key=f"delete_{blog['id']}"):
                        st.session_state.delete_blog_id = blog["id"]
                        st.rerun()

        # Delete confirmation popup
        if st.session_state.delete_blog_id == blog["id"]:
            st.warning("Are you sure you want to delete this blog? This action cannot be undone.")
            if st.button("Yes, Delete", key=f"confirm_delete_{blog['id']}"):
                # Delete image file if present
                delete_file_if_exists(blog.get("image"))
                blogs.pop(blog_index)
                save_blogs(blogs)
                st.success("Blog deleted.")
                st.session_state.delete_blog_id = None
                st.rerun()
            if st.button("Cancel", key=f"cancel_delete_{blog['id']}"):
                st.session_state.delete_blog_id = None
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)
