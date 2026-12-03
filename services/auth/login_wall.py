import streamlit as st
from services.persistence.exercise_repository import get_or_create_user


def _inject_login_styles():
    st.markdown(
        """
        <style>
        /* ---------- Background ---------- */
        .stApp {
            background:
                radial-gradient(circle at 15% 20%, rgba(255, 94, 98, 0.22), transparent 40%),
                radial-gradient(circle at 85% 80%, rgba(99, 102, 241, 0.25), transparent 45%),
                linear-gradient(135deg, #0f172a 0%, #111827 50%, #1e1b4b 100%);
        }
        header[data-testid="stHeader"] { background: transparent; }
        #MainMenu, footer { visibility: hidden; }

        /* ---------- Centered card layout ---------- */
        .block-container {
            max-width: 560px;
            padding-top: 7vh;
        }

        /* ---------- Title ---------- */
        h1 {
            text-align: center;
            font-weight: 800 !important;
            letter-spacing: -0.5px;
            background: linear-gradient(90deg, #ff5e62, #ff9966, #fbbf24);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            padding-bottom: 0.2rem;
        }

        /* ---------- Subtitle ---------- */
        h3 {
            text-align: center;
            color: #cbd5e1 !important;
            font-weight: 400 !important;
            font-size: 1.05rem !important;
            margin-bottom: 1.5rem;
        }

        /* ---------- Glass form card ---------- */
        div[data-testid="stForm"] {
            background: rgba(255, 255, 255, 0.06);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid rgba(255, 255, 255, 0.14);
            border-radius: 22px;
            padding: 2rem 1.8rem;
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45);
        }

        /* ---------- Input ---------- */
        div[data-testid="stForm"] label p {
            color: #e2e8f0 !important;
            font-weight: 600;
            font-size: 0.95rem;
        }
        div[data-testid="stTextInput"] input {
            background: rgba(15, 23, 42, 0.7) !important;
            color: #f8fafc !important;
            border: 1.5px solid rgba(255, 255, 255, 0.15) !important;
            border-radius: 12px !important;
            padding: 0.75rem 1rem !important;
            transition: all 0.25s ease;
        }
        div[data-testid="stTextInput"] input:focus {
            border-color: #ff7a59 !important;
            box-shadow: 0 0 0 3px rgba(255, 122, 89, 0.25) !important;
        }
        div[data-testid="stTextInput"] input::placeholder {
            color: #64748b !important;
        }

        /* ---------- Button ---------- */
        div[data-testid="stFormSubmitButton"] button {
            background: linear-gradient(90deg, #ff5e62, #ff9966);
            color: white;
            border: none;
            border-radius: 12px;
            padding: 0.75rem 1rem;
            font-weight: 700;
            font-size: 1rem;
            letter-spacing: 0.3px;
            transition: transform 0.2s ease, box-shadow 0.2s ease;
            box-shadow: 0 8px 20px rgba(255, 94, 98, 0.35);
        }
        div[data-testid="stFormSubmitButton"] button:hover {
            transform: translateY(-2px);
            box-shadow: 0 12px 28px rgba(255, 94, 98, 0.5);
            color: white;
        }
        div[data-testid="stFormSubmitButton"] button:active {
            transform: translateY(0);
        }

        /* ---------- Error message ---------- */
        div[data-testid="stAlert"] {
            border-radius: 12px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_login_wall():
    if st.session_state.get("user_id") is not None:
        return True

    _inject_login_styles()

    st.title("🏋️‍♂️ AI Real-time GYM Trainer")
    st.markdown("### Welcome! Please enter a username to start.")

    with st.form("login_form", clear_on_submit=False):
        username = st.text_input("Name (unique)", placeholder="unique name e.g. princekhunt")
        submit_button = st.form_submit_button("Start Session", width="stretch")

    if submit_button:
        if not username:
            st.error("Name cannot be empty.")       
            return False
        
        user = get_or_create_user(username)
    
        st.session_state["user_id"] = user["id"]
        st.session_state["username"] = user["username"]

        st.rerun()

    return False