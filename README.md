# INTERIOR DECOR
Streamlit + Gemini + Google Sheets + Gmail SMTP.
## Windows setup
```
cd interior-decor
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .streamlit\secrets.toml.example .streamlit\secrets.toml   (then fill in real values)
streamlit run app.py
```
Share INTERIOR_DECOR_DATABASE (Editor) with the service account's client_email. Worksheets/headers are auto-created on first run.
## Deploy
Push to GitHub (secrets.toml is git-ignored) → share.streamlit.io → New app → app.py → paste secrets in Advanced settings.
## Add designs
Append rows to data/sample_designs.csv (unique `code`); the same schema scales to 1,000+.
## Images (licensed, automatic)
Create a free app at https://unsplash.com/developers, copy the Access Key into `UNSPLASH_ACCESS_KEY`. Photos load per category and show photographer credit (required by Unsplash). Demo apps are limited to 50 requests/hour; apply for Production for more. Your own project photos: put URLs in the `image_url` column of data/sample_designs.csv.
