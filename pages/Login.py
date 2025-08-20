import streamlit as st
from utils import authenticate, load_json, update_password, is_valid_password
import base64

USERS_FILE = "users.json"
users = load_json(USERS_FILE)

st.set_page_config(page_title="Login - Brush and Soul", layout="centered")

# ✅ Background Setup (local file using base64 workaround)
def set_background(local_image_path):
    with open(local_image_path, "rb") as image_file:
        encoded = base64.b64encode(image_file.read()).decode()
    st.markdown(f"""
        <style>
        .stApp {{
            background-image: url("data:image/jpg;base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        .block-container {{
            background: rgba(255, 255, 255, 0.07);
            backdrop-filter: blur(15px);
            -webkit-backdrop-filter: blur(15px);
            border-radius: 20px;
            margin: auto;
            width: 100%;
            max-width: 400px;
            padding: 2rem;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.25);
        }}
        section.main > div {{
            padding: 0rem !important;
        }}
        .stTextInput > div > div > input {{
            background-color: rgba(255,255,255,0.2) !important;
            color: #000 !important; /* input text black */
            border-radius: 10px;
        }}
        h1, h2, h3, h4, h5, h6 {{
            color: #000 !important; /* Title in black */
        }}
        p, label {{
            color: #000 !important; /* Username and Password labels in black */
        }}
        button {{
            background-color: #4CAF50 !important;
            color: white !important;
            border-radius: 10px;
        }}
        a {{
            color: #00f !important;
            text-decoration: underline;
        }}
        </style>
    """, unsafe_allow_html=True)

# 🔽 Set background image
set_background(r"D:\Brush and soul\uploads\53b691e2-6023-4fc8-9c87-cc378544d4d8.jpg")

# ✅ Session state init
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user" not in st.session_state:
    st.session_state.user = None
if "show_welcome" not in st.session_state:
    st.session_state.show_welcome = True

# ✅ Read query param
params = st.query_params
view = params.get("view", "login")

# ✅ Outer container
st.markdown('<div class="block-container">', unsafe_allow_html=True)

# ✅ Password Reset View
if view == "reset":
    st.markdown("## 🔒 Reset Password")
    with st.form("reset_form"):
        email = st.text_input("Registered Email")
        new_pw = st.text_input("New Password", type="password")
        confirm_pw = st.text_input("Confirm New Password", type="password")
        submitted = st.form_submit_button("Reset Password")

    if submitted:
        if not email or not new_pw or not confirm_pw:
            st.warning("All fields are required.")
        elif new_pw != confirm_pw:
            st.warning("Passwords do not match.")
        else:
            valid, msg = is_valid_password(new_pw)
            if not valid:
                st.warning(msg)
            elif update_password(email.strip(), new_pw.strip()):
                st.success("Password reset successful! Please log in.")
                st.markdown('[Back to Login](?view=login)', unsafe_allow_html=True)
            else:
                st.error("Email not found.")

    st.markdown('[← Back to Login](?view=login)', unsafe_allow_html=True)

# ✅ Login View
elif view == "login":
    st.markdown("## 🔐 Login to Brush and Soul")

    if view == "registered_success":
        st.success("✅ Registration successful! Please login.")

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")

    if submitted:
        user = authenticate(username.strip(), password.strip())
        if user:
            st.session_state.logged_in = True
            st.session_state.user = user
            st.success(f"Welcome {user['username']}!")
            st.switch_page("pages/04_Dashboard.py")
        else:
            st.error("Invalid username or password.")

    st.markdown('[Forgot Password?](?view=reset)', unsafe_allow_html=True)
    st.markdown('[Don\'t have an account? <span style="color:#00f;text-decoration:underline;">Register here</span>](Register)', unsafe_allow_html=True)

# ✅ Close container
st.markdown('</div>', unsafe_allow_html=True)
