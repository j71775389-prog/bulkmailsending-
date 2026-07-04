# How to run the Streamlit dashboard

1) Create and activate a Python virtual environment (Windows example):
   python -m venv .venv
   .venv\Scripts\activate
2) Install dependencies:
   pip install -r requirements.txt
3) Prepare credentials (if you want to send real mails):
   - Place Gmail credentials JSONs (created with oauth_token_tool.py) under `credentials/`.
   - Do NOT commit credentials to the repo.
4) Run the dashboard:
   streamlit run dashboard_streamlit.py

Notes:
- The demo supports dry-run sends without OAuth credentials.
- For real sending, ensure google libs are installed and credentials are present.
