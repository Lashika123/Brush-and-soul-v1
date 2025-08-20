import streamlit as st
from utils import authenticate, update_password, is_valid_password, update_user_field


USERS_FILE = "users.json"

# --- THEME CSS ---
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
        color: var(--dark);
    }
    .glass {
        background: rgba(255, 255, 255, 0.85);
        border-radius: 16px;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.15);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.3);
        margin-bottom: 2.5rem;
    }
    .header {
        text-align: center;
        color: var(--accent);
        margin-bottom: 1.5rem;
        position: relative;
    }
    .header:after {
        content: "";
        display: block;
        width: 80px;
        height: 3px;
        background: var(--primary);
        margin: 0.5rem auto 0;
        border-radius: 2px;
    }
    label, .stMarkdown {
        color: var(--accent);
        font-weight: 600;
    }
    .stTextInput>div>div>input,
    .stTextArea>div>div>textarea {
        background-color: rgba(255, 255, 255, 0.95);
        border: 1.5px solid var(--primary);
        border-radius: 8px;
        color: var(--dark);
    }
    .stButton > button {
        background-color: var(--primary);
        color: white;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        border: none;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 10px rgba(139, 69, 19, 0.3);
    }
    .stButton > button:hover {
        background-color: var(--accent);
        box-shadow: 0 6px 15px rgba(92, 64, 51, 0.5);
        transform: translateY(-2px);
        cursor: pointer;
    }
    .stExpander {
        background-color: rgba(255, 255, 255, 0.85);
        border: 1px solid var(--primary);
        border-radius: 12px;
        padding: 0.5rem 1rem;
        box-shadow: 0 4px 12px rgba(31, 38, 135, 0.1);
        margin-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# --- Require login ---
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.warning("Please log in to access your profile.")
    st.stop()

user = st.session_state.user
username = user.get("username")
email = user.get("email", "")
role = user.get("user_type", "N/A").capitalize()
bio = user.get("bio", "")

st.title("👤 My Profile")
st.markdown("---")

# --- Account info container ---
with st.container():
    st.markdown("<div class='glass'>", unsafe_allow_html=True)
    st.markdown("<div class='header'><h2>📄 Account Information</h2></div>", unsafe_allow_html=True)
    st.write(f"**Username:** {username}")
    st.write(f"**Email:** {email}")
    st.write(f"**Role:** {role}")
    st.markdown("</div>", unsafe_allow_html=True)

# --- Bio update container ---
with st.container():
    st.markdown("<div class='glass'>", unsafe_allow_html=True)
    st.markdown("<div class='header'><h2>📝 About You</h2></div>", unsafe_allow_html=True)
    new_bio = st.text_area("Bio (max 300 characters):", value=bio, max_chars=300)
    if st.button("Save Bio"):
        if update_user_field(username, "bio", new_bio):
            st.session_state.user["bio"] = new_bio
            st.success("✅ Bio updated successfully!")
        else:
            st.error("❌ Could not update your bio.")
    st.markdown("</div>", unsafe_allow_html=True)

# --- Change password container ---
with st.container():
    st.markdown("<div class='glass'>", unsafe_allow_html=True)
    with st.expander("🔐 Change Password"):
        st.markdown("Update your password below:")
        with st.form("change_password_form"):
            current_pw = st.text_input("Current Password", type="password")
            new_pw = st.text_input("New Password", type="password")
            confirm_pw = st.text_input("Confirm New Password", type="password")
            submitted = st.form_submit_button("Update Password")

        if submitted:
            if not current_pw or not new_pw or not confirm_pw:
                st.warning("⚠️ Please fill in all the fields.")
            elif new_pw != confirm_pw:
                st.error("❌ New passwords do not match.")
            elif not authenticate(username, current_pw):
                st.error("❌ Current password is incorrect.")
            else:
                valid, message = is_valid_password(new_pw)
                if not valid:
                    st.warning(f"⚠️ {message}")
                elif update_password(email, new_pw):
                    st.success("✅ Password updated successfully!")
                else:
                    st.error("❌ Could not update password. Please try again later.")
    st.markdown("</div>", unsafe_allow_html=True)

# --- Logout button ---
st.markdown("---")
if st.button("🚪 Logout"):
    st.session_state.logged_in = False
    st.session_state.user = None
    st.switch_page("pages/Login.py")
