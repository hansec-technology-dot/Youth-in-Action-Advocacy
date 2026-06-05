# 📣 Digital Advocacy Command Center

A production-ready Streamlit web application for grassroots advocacy campaigns. Centralizes community reporting, visual analytics, and stakeholder engagement in a single, beautiful interface.

---

## ✨ Features

| Module | Description |
|---|---|
| **Community Voice Portal** | Secure form for field workers to submit community issue reports |
| **Advocacy Insights Dashboard** | Live charts, word cloud, and sentiment analysis from report data |
| **Stakeholder Engagement Map** | Searchable, filterable CRM of policymakers, funders & partners |

---

## 🚀 Deploy to Streamlit Community Cloud (Free)

1. **Fork / push** this repo to your GitHub account (must be public or you must grant Streamlit access).
2. Visit [share.streamlit.io](https://share.streamlit.io) and click **"New app"**.
3. Select your repo, set the branch (`main`) and file path (`app.py`).
4. Click **Deploy** — that's it. No secrets or environment variables required.

Streamlit will automatically install dependencies from `requirements.txt`.

---

## 🖥️ Run Locally

```bash
# 1. Clone
git clone https://github.com/YOUR_USERNAME/advocacy-command-center.git
cd advocacy-command-center

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch
streamlit run app.py
```

The app opens at `http://localhost:8501`.

---

## 📁 File Structure

```
advocacy-command-center/
├── app.py            # Complete single-file Streamlit application
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

---

## 🎨 Tech Stack

- **[Streamlit](https://streamlit.io)** — UI framework & session state
- **[Pandas](https://pandas.pydata.org)** — Data manipulation
- **[Plotly](https://plotly.com/python)** — Interactive charts
- **[WordCloud](https://github.com/amueller/word_cloud)** — Keyword visualisation
- **[Matplotlib](https://matplotlib.org)** — Word cloud rendering backend

---

## 📌 Notes

- All data is stored in **Streamlit Session State** — it resets on page refresh (by design for a demo). For production persistence, connect a database (SQLite, Supabase, Firebase, etc.) and replace the session state calls.
- The mock data is pre-loaded to ensure the dashboard looks great on first load.
- No API keys or external services required.

---

*Built for grassroots advocates. Made with ❤️ and Streamlit.*
