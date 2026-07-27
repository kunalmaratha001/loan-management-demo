# Loan Management System Demo

Mobile-friendly Streamlit demo with:

- Single admin login
- One customer can have multiple loans
- Monthly percentage interest
- Day-wise proportional calculation: monthly rate × days / 30
- Partial payment
- Customer Status with name/mobile search
- Payment Entry with name/mobile search
- Separate payment for every loan
- Free WhatsApp Click-to-Chat
- Payment history
- CSV reports
- Local rule-based smart risk analysis
- No database in this demo

## Demo Login

- Username: `admin`
- Password: `admin123`

## Files

- `app.py` — complete app
- `requirements.txt` — Python packages
- `.streamlit/config.toml` — theme
- `.gitignore` — files GitHub should ignore
- `QUICK_GUIDE_HINDI.txt` — mobile upload and deployment steps

## Interest Logic

The demo uses a running balance:

1. Monthly interest is calculated proportionally by `days / 30`.
2. Interest is added until each payment date.
3. Partial payment reduces the running balance.
4. Future interest applies to the remaining balance.

## Local Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Important Demo Limitation

Data is stored in Streamlit Session State only. It may reset when:

- Browser session changes
- App restarts
- Streamlit Community Cloud sleeps/reboots

Supabase/PostgreSQL can be connected in the next version without changing the main UI.
