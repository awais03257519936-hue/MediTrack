# MediTrack — Smart Hospital Equipment Management

A beginner-friendly Streamlit prototype for biomedical engineering equipment records.

## Features
- Equipment dashboard and status counts
- Add equipment records
- Update equipment status
- Submit demo fault reports
- Record maintenance history
- Export equipment and maintenance records as CSV
- Optional Grok AI assistant for administrative summaries

## Run locally
1. Install Python 3.10 or newer.
2. Install dependencies:
   `pip install -r requirements.txt`
3. Start the app:
   `streamlit run app.py`

## Configure Grok API
Create an API key in the xAI Console. Do not put the key in app.py or commit it to GitHub.

For Streamlit Community Cloud, open your app's Settings → Secrets and add:

```toml
XAI_API_KEY = "paste_your_xai_api_key_here"
```

The app uses the xAI API endpoint `https://api.x.ai/v1` and model `grok-4.7`.

## Deploy on Streamlit Community Cloud
1. Push this project to a GitHub repository.
2. Sign in at https://share.streamlit.io/ with GitHub.
3. Select Create app.
4. Choose your repository, branch (`main`) and main file (`app.py`).
5. In Advanced settings / Secrets, add your `XAI_API_KEY` as shown above.
6. Deploy.

## Important prototype limitations
- Records are held in Streamlit session state and are temporary. They may reset when the session restarts or the app reruns in a new session.
- This version uses sample/demo records and is not a production multi-hospital database.
- Do not enter patient information, identifiable data, confidential hospital information, or real clinical records.
- Do not connect to real medical devices or use this prototype to make clinical or equipment-safety decisions.
- A production multi-hospital system needs authentication, role-based access, a persistent database, backups, audit logs, privacy/security review, and hospital approval.
