import streamlit as st
import json
import os
import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TUTORIALS_FILE = os.path.join(BASE_DIR, "tutorials.json")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads/tutorials")

# --- Theme Setup ---
def set_theme():
    st.markdown("""
    <style>
    .stApp { background: linear-gradient(160deg, #f5f1e8 0%, #e8e0d0 100%);
             font-family: 'Segoe UI', system-ui, sans-serif; }
    .glass {
        background: rgba(255, 255, 255, 0.85);
        border-radius: 16px;
        box-shadow: 0 8px 32px rgba(31, 38, 135, 0.1);
        margin-bottom: 2rem;
    }
    .blog-title {
        color: #5C4033;
        font-size: 1.8rem;
        margin-bottom: 0.5rem;
        border-bottom: 2px solid #8B4513;
    }
    .blog-meta {
        color: #A0522D;
        font-size: 0.9rem;
        margin-bottom: 1rem;
        display: flex;
        gap: 1rem;
    }
    .blog-content {
        color: #343434;
        line-height: 1.6;
        margin: 1rem 0;
    }
    .empty-state {
        text-align: center;
        font-style: italic;
        color: #A0522D;
        padding: 2rem;
    }
    </style>
    """, unsafe_allow_html=True)

set_theme()

# --- Authentication ---
if "user" not in st.session_state or not st.session_state.logged_in:
    st.warning("Please login to view or upload tutorials.")
    st.stop()

user = st.session_state.user
username = user.get("username")

# --- JSON Helpers ---
def load_tutorials():
    if os.path.exists(TUTORIALS_FILE):
        with open(TUTORIALS_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []

def save_tutorials(tuts):
    with open(TUTORIALS_FILE, "w", encoding="utf-8") as f:
        json.dump(tuts, f, indent=4, ensure_ascii=False)

def save_uploaded_video(file):
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    filename = f"{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}_{file.name}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(file.getbuffer())
    return filepath

# --- Page Header ---
st.markdown("<h1 class='blog-title'>🎓 Art Tutorials</h1>", unsafe_allow_html=True)

# --- Upload Form ---
with st.expander("➕ Share a New Tutorial", expanded=False):
    with st.form("upload_form", clear_on_submit=True):
        title = st.text_input("Tutorial Title*", placeholder="Acrylic Layering Basics")
        description = st.text_area("Tutorial Description*", height=200)
        video_file = st.file_uploader("Upload a Video (MP4, MOV, WebM)", type=["mp4", "mov", "webm"])
        video_url = st.text_input("OR Paste YouTube/Video URL")

        submitted = st.form_submit_button("📤 Publish")

        if submitted:
            if not title.strip() or not description.strip():
                st.error("Please fill in required fields.")
            elif not video_file and not video_url.strip():
                st.error("Please upload a video or paste a video URL.")
            else:
                video_path = None
                if video_file:
                    video_path = save_uploaded_video(video_file)
                elif video_url.strip():
                    video_path = video_url.strip()

                tutorials = load_tutorials()
                tutorials.append({
                    "title": title.strip(),
                    "description": description.strip(),
                    "author": username,
                    "date": datetime.datetime.now().strftime("%Y-%m-%d"),
                    "video": video_path
                })
                save_tutorials(tutorials)
                st.success("✅ Tutorial published!")
                st.balloons()
                st.rerun()

# --- Display Tutorials ---
tutorials = load_tutorials()

if not tutorials:
    st.markdown("<div class='empty-state'>No tutorials yet. Be the first to post your creativity!</div>", unsafe_allow_html=True)
else:
    for idx, tut in enumerate(reversed(tutorials)):
        with st.container():
            st.markdown("<div class='glass'>", unsafe_allow_html=True)
            st.markdown(f"<div class='blog-title'>{tut['title']}</div>", unsafe_allow_html=True)
            st.markdown(f"<div class='blog-meta'>✍️ {tut.get('author')} &nbsp;&nbsp; 📅 {tut.get('date')}</div>", unsafe_allow_html=True)
            st.markdown(f"<div class='blog-content'>{tut.get('description')}</div>", unsafe_allow_html=True)

            # ✅ Play local or URL video
            if tut.get("video"):
                st.video(tut["video"])

            # --- Edit & Delete ---
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✏️ Edit", key=f"edit_{idx}"):
                    with st.form(f"edit_form_{idx}"):
                        new_title = st.text_input("Title", value=tut["title"], key=f"t_{idx}")
                        new_desc = st.text_area("Description", value=tut["description"], key=f"d_{idx}")
                        save_btn = st.form_submit_button("💾 Save")
                        if save_btn:
                            tutorials[-(idx+1)]["title"] = new_title
                            tutorials[-(idx+1)]["description"] = new_desc
                            save_tutorials(tutorials)
                            st.success("Tutorial updated.")
                            st.rerun()
            with col2:
                if st.button("🗑️ Delete", key=f"delete_{idx}"):
                    tutorials.pop(-(idx+1))
                    save_tutorials(tutorials)
                    st.success("Deleted successfully.")
                    st.rerun()

            st.markdown("</div>", unsafe_allow_html=True)
