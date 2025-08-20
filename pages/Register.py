import streamlit as st
import base64
from utils import register_user, is_valid_password

# Set page title and layout
st.set_page_config(page_title="Register", layout="centered")

# Convert image to base64
def local_bg_img(file_path):
    with open(file_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode()
    return f"data:image/jpeg;base64,{encoded_string}"

# Set background with glassmorphism style
def set_background():
    image_path = r"D:\Brush and soul\uploads\53b691e2-6023-4fc8-9c87-cc378544d4d8.jpg"
    encoded_image = local_bg_img(image_path)
    st.markdown(f"""
        <style>
        .stApp {{
            background-image: url("{encoded_image}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        .block-container {{
            background: rgba(255, 255, 255, 0.15);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border-radius: 20px;
            border: 1px solid rgba(255, 255, 255, 0.3);
            padding: 2rem;
            max-width: 400px;
            margin: 5vh auto;
            box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
        }}
        h2 {{
            color: white;
            text-align: center;
        }}
        .stTextInput > div > div > input, .stSelectbox > div > div > div > div {{
            background-color: rgba(255, 255, 255, 0.7) !important;
            border-radius: 10px;
        }}
        .stButton > button {{
            background-color: #4CAF50;
            color: white;
            border-radius: 8px;
            padding: 0.5rem 1rem;
            margin-top: 10px;
        }}
        </style>
    """, unsafe_allow_html=True)

# Apply background style
set_background()

# Glass container
with st.container():
    st.markdown("<div class='block-container'>", unsafe_allow_html=True)

    st.markdown("<h2>User Registration</h2>", unsafe_allow_html=True)

    # Registration form
    with st.form("register_form"):
        username = st.text_input("Username", max_chars=20)
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        user_type = st.selectbox("User Type", ["artist", "customer"])
        submitted = st.form_submit_button("Register")

        if submitted:
            if not all([username, email, password, confirm_password]):
                st.warning("Please fill all fields.")
            elif "@" not in email or "." not in email:
                st.warning("Please enter a valid email.")
            elif password != confirm_password:
                st.warning("Passwords do not match.")
            else:
                valid, msg = is_valid_password(password)
                if not valid:
                    st.warning(msg)
                else:
                    success = register_user(username.strip(), password.strip(), user_type, email.strip())
                    if success:
                        st.success("✅ Registration successful! Redirecting to login...")
                        st.switch_page("pages/Login.py")
                    else:
                        st.error("Username or email already exists.")

    # Back to Login Button
    if st.button("Back to Login"):
        st.switch_page("pages/Login.py")

    st.markdown("</div>", unsafe_allow_html=True)
