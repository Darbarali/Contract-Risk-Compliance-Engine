# Deploying to Streamlit Cloud

When deploying your app to Streamlit Cloud, you **SHOULD NOT** upload your `.streamlit/secrets.toml` file to GitHub. This file contains private keys and should remain local.

Instead, Streamlit Cloud has a dedicated "Secrets" management feature.

## Steps to Deploy and Configure Secrets

1.  **Push to GitHub**:
    *   Initialize a git repo (if not already done).
    *   Commit your code (`app.py`, `src/`, `requirements.txt`, etc.).
    *   **Ensure `.gitignore` is present** so `.streamlit/secrets.toml` is NOT ignored/uploaded.

2.  **Deploy on Streamlit Cloud**:
    *   Go to [share.streamlit.io](https://share.streamlit.io/).
    *   Connect your GitHub account.
    *   Select your repository and branch.
    *   Click **Deploy**.

3.  **Add API Keys (Secrets)**:
    *   Once the app is deployed (or while deploying), go to your App Dashboard.
    *   Click the **Settings** menu (three dots) next to your app.
    *   Select **Settings** -> **Secrets**.
    *   In the text area, paste your TOML configuration exactly as you have it locally:

    ```toml
    GEMINI_API_KEY = "AIzaSyD..."
    ```

4.  **Save**:
    *   Click **Save**. The app will automatically restart and pick up the new keys.

## How it works
Streamlit Cloud injects these secrets into your app at runtime. Your code accesses them via `st.secrets["GEMINI_API_KEY"]` just like it does locally, so no code changes are needed!
