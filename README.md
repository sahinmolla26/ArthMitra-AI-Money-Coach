# ArthMitra: AI Money Coach

An AI-powered financial literacy assistant for gig workers, small earners and first-time investors in India.
Built for the Lenovo x Bharat Cares AI Capstone Project, aligned with **UN SDG 8: Decent Work and Economic Growth**.

## Problem
Many low and middle income Indians lack simple, trustworthy money guidance. This leads to poor savings habits,
UPI and loan-app frauds, and debt traps.

## Features
- **Money Coach chatbot:** answers questions on saving, UPI safety, loans, SIPs, insurance and credit score
- **Budget Tracker:** compares your spending with the 50/30/20 rule and gives tips
- **Scam Checker:** flags risky SMS, WhatsApp messages and loan-app offers with a risk score

## Tech Stack
Python, Streamlit, Pandas, Google Gemini API (optional), GitHub

## How to Run
```bash
git clone <your-repo-link>
cd <repo-folder>
pip install -r requirements.txt
streamlit run app.py
```

Optional: for AI-generated answers, set a Gemini API key before running.
Without a key, the app uses its built-in guidance.
```bash
# Windows (PowerShell)
$env:GEMINI_API_KEY="your_key"
# Mac / Linux
export GEMINI_API_KEY="your_key"
```

## Future Scope
Hindi and regional language support, mobile app, real UPI/bank-statement analysis, voice assistant,
and an expanded fraud database.

## Disclaimer
Educational guidance only. Not personal financial advice.
