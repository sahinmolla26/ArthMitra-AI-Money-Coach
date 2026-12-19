"""ArthMitra - AI Money Coach (SDG 8: Decent Work and Economic Growth)

Three tools in one Streamlit app:
1. Money Coach chatbot (LLM if an API key is set, built-in guidance otherwise)
2. Budget Tracker with a 50/30/20 health check
3. Scam / Loan-App Checker that flags risky messages
"""
import os
import re

import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="ArthMitra - AI Money Coach", page_icon="💰", layout="wide")

GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

SYSTEM_PROMPT = (
    "You are ArthMitra, a friendly money coach for low and middle income people in India "
    "(gig workers, small shop owners, students, first-time earners). Use simple English, "
    "short answers, and Indian examples (UPI, Jan Dhan, SIP, recurring deposit, PPF). "
    "Never ask for OTP, PIN or passwords. Never promise returns. Give education, not "
    "personal investment advice."
)

# ---------- Built-in knowledge base (used when no API key is set) ----------
KB = {
    ("emergency", "rainy day"): (
        "Build an emergency fund first: aim for 3 to 6 months of expenses. If you earn Rs 20,000 "
        "a month and spend Rs 15,000, target Rs 45,000 to Rs 90,000. Start with Rs 500 a month in "
        "a savings account or recurring deposit that you do not touch for shopping."
    ),
    ("upi", "gpay", "phonepe", "paytm", "otp", "pin"): (
        "UPI safety rules: (1) You never enter your UPI PIN to RECEIVE money. (2) Never share OTP, "
        "PIN or CVV with anyone, even a 'bank officer'. (3) Do not approve unknown collect requests. "
        "(4) If you are cheated, call 1930 or report at cybercrime.gov.in quickly, as fast reporting "
        "improves the chance of freezing the money."
    ),
    ("loan", "emi", "interest", "borrow"): (
        "Before taking a loan: check the lender is RBI-registered, read the total interest (APR), "
        "processing fee and penalty, and keep the EMI under 30 to 40 percent of monthly income. "
        "Avoid instant-loan apps that ask for contact or gallery access. Those are the ones that "
        "harass borrowers."
    ),
    ("sip", "mutual fund", "invest", "stock", "share"): (
        "A SIP lets you invest a small fixed amount (even Rs 500) every month in a mutual fund. "
        "Returns are not guaranteed and can fall in the short term, so invest only after your "
        "emergency fund is ready and keep a horizon of 5+ years. Complete KYC and use a SEBI "
        "registered platform."
    ),
    ("insurance", "health", "accident", "term"): (
        "Insurance protects savings from shocks. Start with health insurance and a pure term plan "
        "if people depend on you. Government schemes like PMJJBY and PMSBY give low-cost cover "
        "through your bank account. Avoid policies sold as 'guaranteed returns' investments."
    ),
    ("credit score", "cibil"): (
        "Your credit score (CIBIL) rises when you pay EMIs and card bills on time, use less than "
        "30 percent of your card limit, and avoid applying to many lenders at once. You can check "
        "your own report free once a year."
    ),
    ("save", "saving", "budget", "salary"): (
        "Try the 50/30/20 rule: 50 percent of income for needs (rent, food, bills), 30 percent for "
        "wants, 20 percent for savings and debt repayment. Pay yourself first: move savings the day "
        "salary arrives, then spend what is left. Use the Budget Tracker tab to see where you stand."
    ),
    ("jan dhan", "bank account", "zero balance"): (
        "PM Jan Dhan Yojana accounts can be opened with zero balance and come with a RuPay debit "
        "card. They are a good starting point for savings, government benefit transfers and "
        "insurance schemes."
    ),
}


def kb_answer(question: str) -> str:
    q = question.lower()
    for keys, answer in KB.items():
        if any(re.search(r"\b" + re.escape(k), q) for k in keys):
            return answer
    return (
        "I can help with saving, budgeting, UPI safety, loans, SIPs, insurance and credit score. "
        "Try asking: 'How do I build an emergency fund?' or 'Is this loan app safe?'"
    )


def ask_llm(question: str, history: list) -> str:
    if not GEMINI_KEY:
        return kb_answer(question)
    convo = "\n".join(f"{m['role']}: {m['content']}" for m in history[-6:])
    prompt = f"{SYSTEM_PROMPT}\n\nConversation so far:\n{convo}\n\nUser: {question}\nArthMitra:"
    try:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{GEMINI_MODEL}:generateContent?key={GEMINI_KEY}"
        )
        r = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=30)
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        return kb_answer(question)  # graceful fallback if the API fails


# ---------- Scam checker ----------
RED_FLAGS = [
    (r"\b(otp|pin|cvv|password)\b", "Asks for OTP, PIN, CVV or password", 30),
    (r"\b(kyc)\b.*\b(update|expire|block|suspend)", "Fake KYC update or account-block threat", 25),
    (r"(bit\.ly|tinyurl|t\.co|goo\.gl|cutt\.ly|\.apk)", "Shortened link or APK download", 25),
    (r"\b(lottery|lucky draw|prize|won|winner|cashback)\b", "Prize or lottery claim", 20),
    (r"\b(processing fee|registration fee|advance fee|pay first|security deposit)\b",
     "Asks for money before giving a loan", 30),
    (r"\b(instant loan|no documents|no cibil|without documents|approved)\b",
     "Too-easy loan approval", 15),
    (r"\b(urgent|immediately|within 24 hours|last chance|expires today|act now)\b",
     "Creates urgency or pressure", 15),
    (r"\b(24|36|48|60)\s*%|\b(daily interest|per day interest)\b", "Very high interest rate", 15),
    (r"\b(contacts|gallery|camera|sms access)\b", "Wants access to contacts or gallery", 20),
]


def check_scam(text: str):
    score, reasons = 0, []
    for pattern, reason, pts in RED_FLAGS:
        if re.search(pattern, text.lower()):
            score += pts
            reasons.append(reason)
    return min(score, 100), reasons


# ---------- UI ----------
st.title("💰 ArthMitra: AI Money Coach")
st.caption("Simple, safe money guidance for gig workers, small earners and first-time investors. "
           "Supports UN SDG 8: Decent Work and Economic Growth.")

tab1, tab2, tab3 = st.tabs(["🤖 Money Coach", "📊 Budget Tracker", "🛡️ Scam Checker"])

with tab1:
    st.subheader("Ask me anything about money")
    if "chat" not in st.session_state:
        st.session_state.chat = [{"role": "assistant",
                                  "content": "Namaste! I am ArthMitra. Ask me about saving, UPI safety, loans or SIPs."}]
    for m in st.session_state.chat:
        with st.chat_message(m["role"]):
            st.write(m["content"])
    q = st.chat_input("e.g. How do I build an emergency fund?")
    if q:
        st.session_state.chat.append({"role": "user", "content": q})
        with st.chat_message("user"):
            st.write(q)
        with st.spinner("Thinking..."):
            a = ask_llm(q, st.session_state.chat)
        st.session_state.chat.append({"role": "assistant", "content": a})
        with st.chat_message("assistant"):
            st.write(a)
    st.caption("Educational guidance only, not personal financial advice.")

with tab2:
    st.subheader("Monthly budget check (50/30/20 rule)")
    income = st.number_input("Monthly income (Rs)", min_value=0, value=25000, step=500)
    c1, c2, c3 = st.columns(3)
    rent = c1.number_input("Rent / housing", 0, value=7000, step=500)
    food = c1.number_input("Food & groceries", 0, value=5000, step=500)
    bills = c1.number_input("Bills, transport, EMI", 0, value=3000, step=500)
    shop = c2.number_input("Shopping & outings", 0, value=4000, step=500)
    sub = c2.number_input("Subscriptions & recharge", 0, value=1000, step=100)
    other = c2.number_input("Other wants", 0, value=1500, step=500)
    saved = c3.number_input("Savings / SIP", 0, value=2500, step=500)

    needs = rent + food + bills
    wants = shop + sub + other
    spent = needs + wants + saved
    if income > 0:
        df = pd.DataFrame({
            "Category": ["Needs", "Wants", "Savings"],
            "Your %": [needs / income * 100, wants / income * 100, saved / income * 100],
            "Ideal %": [50, 30, 20],
        }).set_index("Category").round(1)
        st.bar_chart(df)
        st.dataframe(df)
        m1, m2 = st.columns(2)
        m1.metric("Savings rate", f"{saved / income * 100:.1f}%")
        m2.metric("Left unallocated", f"Rs {income - spent:,}")
        if spent > income:
            st.error("You are spending more than you earn. Cut wants first.")
        elif saved / income < 0.2:
            st.warning("Savings are below 20%. Try moving Rs 500 more to savings each month.")
        else:
            st.success("Great job! You are meeting the 20% savings goal.")
        if needs / income > 0.5:
            st.info("Needs are above 50%. Look at rent or bills for savings.")
    else:
        st.info("Enter your income to see the analysis.")

with tab3:
    st.subheader("Is this message or loan offer safe?")
    msg = st.text_area("Paste the SMS, WhatsApp message or loan-app offer here", height=160,
                       placeholder="e.g. Your KYC will expire today. Click bit.ly/xyz and share OTP to avoid account block.")
    if st.button("Check now", type="primary") and msg.strip():
        score, reasons = check_scam(msg)
        st.progress(score / 100)
        if score >= 50:
            st.error(f"HIGH RISK ({score}/100): Very likely a scam. Do not click, pay or share anything.")
        elif score >= 25:
            st.warning(f"MEDIUM RISK ({score}/100): Be careful. Verify with the official bank or app.")
        else:
            st.success(f"LOW RISK ({score}/100): No obvious red flags, but stay alert.")
        for r in reasons:
            st.write(f"🚩 {r}")
        st.caption("If cheated, call 1930 or report at cybercrime.gov.in.")
