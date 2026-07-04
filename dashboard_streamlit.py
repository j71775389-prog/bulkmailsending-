import os
import time
import streamlit as st
from template_manager import list_templates, load_template, render_template, sample_context

# Try to import gmail adapter but fail gracefully if not installed/configured
try:
    from gmail_adapter import send_bulk_via_gmail
    GMAIL_AVAILABLE = True
except Exception:
    GMAIL_AVAILABLE = False

st.set_page_config(page_title="Enterprise Delivery Dashboard", layout="wide")

# Simple logger area
if 'log' not in st.session_state:
    st.session_state.log = ''


def log(msg):
    st.session_state.log += f"[{time.strftime('%H:%M:%S')}] {msg}\n"


# Sidebar quick info
st.sidebar.title("Delivery Core")
st.sidebar.markdown("**Sent:** 0  ")
st.sidebar.markdown("**Failed:** 0  ")

# Tabs
tabs = st.tabs(["Dashboard","Campaign Manager","Accounts & Senders","Reports & Seed Tests","Settings & Ops"])

# Tab 1: Dashboard
with tabs[0]:
    st.header("📊 Dashboard Overview")
    st.markdown("Live log and quick controls")
    st.text_area("Live Log", value=st.session_state.log, height=300)

# Tab 2: Campaign Manager
with tabs[1]:
    st.header("🚀 Campaign Manager")
    templates = list_templates()
    template_names = [t['filename'] for t in templates]
    col1, col2 = st.columns([2,1])
    with col1:
        st.subheader("Template")
        tmpl_sel = st.selectbox("Choose template", ["-- none --"] + template_names)
        if tmpl_sel and tmpl_sel != "-- none --":
            html = load_template(tmpl_sel)
            st.code(html, language='html')
            st.markdown("**Preview (sample values)**")
            preview_html = render_template(html, sample_context())
            st.markdown(preview_html, unsafe_allow_html=True)
    with col2:
        st.subheader("Message settings")
        subject = st.text_input("Subject template", value="Notification Update Ref #{ID}")
        send_mode = st.selectbox("Delivery Option", ["Inline HTML", "Attach as PDF (not enabled in demo)"])
        credentials_dir = st.text_input("Gmail credentials dir (for real sends)", value="credentials")
        per_account_interval = st.number_input("Per-account interval (sec)", value=1.5)
        uploaded = st.file_uploader("Upload recipients.csv (single-column 'email')", type=['csv'])
        recipients = []
        if uploaded is not None:
            import pandas as pd
            df = pd.read_csv(uploaded)
            if 'email' in df.columns:
                recipients = df['email'].dropna().astype(str).tolist()
            else:
                # try first column
                recipients = df.iloc[:,0].dropna().astype(str).tolist()
            st.success(f"Loaded {len(recipients)} recipients from uploaded file")

        st.write("\n")
        cols = st.columns(2)
        if cols[0].button("Dry-run send (simulate)"):
            if not tmpl_sel or tmpl_sel == "-- none --":
                st.error("Pick a template first")
            elif not recipients:
                st.error("Upload recipients.csv first (or place data/recipients.csv in repo)")
            else:
                log(f"[dry-run] Would send {len(recipients)} messages using template {tmpl_sel}")
                st.success("Dry-run complete. Check Dashboard log tab.")
        if cols[1].button("Start real send (Gmail accounts required)"):
            if not GMAIL_AVAILABLE:
                st.error("Gmail adapter not available or google libs not installed on this environment.")
            else:
                if not recipients:
                    st.error("Upload recipients first")
                else:
                    st.info("Kickoff send (real). This will run synchronously in demo — for production run async workers.")
                    # call adapter (simple usage)
                    results = send_bulk_via_gmail(credentials_dir, recipients, subject, load_template(tmpl_sel), per_account_interval=per_account_interval, dry_run=False)
                    st.write(results)
                    log(f"Sent: {results.get('sent')} Failed: {results.get('failed')}")

# Tab 3: Accounts & Senders
with tabs[2]:
    st.header("🔐 Accounts & Senders")
    st.markdown("Gmail credentials directory (place per-account json files from oauth flow)")
    cred_dir = st.text_input("Credentials dir for listing (demo)", value="credentials")
    if st.button("List credential files"):
        if os.path.isdir(cred_dir):
            files = [f for f in os.listdir(cred_dir) if f.lower().endswith('.json')]
            st.write(files)
            log(f"Listed {len(files)} credential files in {cred_dir}")
        else:
            st.error("Credentials dir not found")

# Tab 4: Reports & Seed Tests
with tabs[3]:
    st.header("📈 Reports & Seed Tests")
    st.markdown("Per-domain summaries and seed test runner (demo)")
    st.write("No historical data yet in demo. Use real sends to populate reports.")

# Tab 5: Settings & Ops
with tabs[4]:
    st.header("⚙️ Settings & Operations")
    st.markdown("Installer & runtime settings for RDP")
    st.markdown("Requirements: Python 3.11, pip, run `pip install -r requirements.txt` then `streamlit run dashboard_streamlit.py`.")
    if st.button("Show quick start command"):
        st.code("python -m venv .venv && .venv\\Scripts\\activate && pip install -r requirements.txt && streamlit run dashboard_streamlit.py")

st.sidebar.markdown("---")
st.sidebar.markdown("Need help? See README_GMAIL.md and dashboard_integration.md")
