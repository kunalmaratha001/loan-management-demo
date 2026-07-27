import os
import re
from datetime import date, datetime, timedelta
from urllib.parse import quote

import pandas as pd
import streamlit as st


# -----------------------------
# App configuration
# -----------------------------
st.set_page_config(
    page_title="Loan Management System",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="collapsed",
)

APP_TITLE = "Loan Management System"
CURRENCY = "₹"


# -----------------------------
# Mobile-first styling
# -----------------------------
st.markdown(
    """
    <style>
        :root {
            --primary: #0f9d58;
            --primary-dark: #087a42;
            --soft: #effaf4;
            --danger: #d93025;
            --warning: #f9ab00;
            --text: #102018;
            --muted: #65756b;
            --border: #dbe7df;
        }

        .stApp {
            background: #f7faf8;
            color: var(--text);
        }

        .block-container {
            max-width: 1100px;
            padding-top: 1.2rem;
            padding-bottom: 5rem;
        }

        h1, h2, h3 {
            letter-spacing: -0.02em;
        }

        [data-testid="stMetric"] {
            background: white;
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 14px 16px;
            box-shadow: 0 4px 18px rgba(24, 84, 50, 0.06);
        }

        div[data-testid="stForm"] {
            background: white;
            border: 1px solid var(--border);
            border-radius: 20px;
            padding: 18px;
        }

        div[data-testid="stExpander"] {
            background: white;
            border: 1px solid var(--border);
            border-radius: 16px;
            overflow: hidden;
        }

        .hero {
            background: linear-gradient(135deg, #0f9d58, #087a42);
            color: white;
            padding: 22px;
            border-radius: 24px;
            margin-bottom: 18px;
            box-shadow: 0 10px 28px rgba(15, 157, 88, 0.18);
        }

        .hero h1 {
            margin: 0;
            font-size: 2rem;
        }

        .hero p {
            margin: 6px 0 0;
            opacity: 0.9;
        }

        .section-card {
            background: white;
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 16px;
            margin: 10px 0;
        }

        .loan-card {
            background: white;
            border: 1px solid var(--border);
            border-left: 5px solid var(--primary);
            border-radius: 16px;
            padding: 16px;
            margin: 10px 0;
        }

        .customer-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
            flex-wrap: wrap;
        }

        .customer-name {
            font-size: 1.05rem;
            font-weight: 700;
        }

        .muted {
            color: var(--muted);
            font-size: 0.9rem;
        }

        .badge {
            display: inline-block;
            border-radius: 999px;
            padding: 5px 10px;
            background: var(--soft);
            color: var(--primary-dark);
            font-size: 0.78rem;
            font-weight: 700;
        }

        .amount-good {
            color: var(--primary-dark);
            font-weight: 700;
        }

        .amount-danger {
            color: var(--danger);
            font-weight: 700;
        }

        .login-wrap {
            max-width: 430px;
            margin: 5vh auto 0;
            background: white;
            border: 1px solid var(--border);
            border-radius: 24px;
            padding: 24px;
            box-shadow: 0 12px 40px rgba(24, 84, 50, 0.10);
        }

        .whatsapp-note {
            background: #eaf8f0;
            border: 1px solid #bfe7cf;
            color: #075e38;
            padding: 12px 14px;
            border-radius: 14px;
            font-size: 0.92rem;
        }

        .demo-warning {
            background: #fff7e6;
            border: 1px solid #f3d28a;
            color: #664d03;
            padding: 11px 14px;
            border-radius: 14px;
            margin-bottom: 14px;
        }

        .stButton > button, .stLinkButton > a {
            min-height: 46px;
            border-radius: 13px;
            font-weight: 700;
        }

        @media (max-width: 640px) {
            .block-container {
                padding: 0.8rem 0.85rem 4.5rem;
            }

            .hero {
                padding: 18px;
                border-radius: 19px;
            }

            .hero h1 {
                font-size: 1.55rem;
            }

            [data-testid="stMetric"] {
                padding: 12px;
                border-radius: 15px;
            }

            div[data-testid="column"] {
                min-width: 0 !important;
            }

            .loan-card, .section-card {
                padding: 13px;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------
# Helpers
# -----------------------------
def money(value: float) -> str:
    return f"{CURRENCY}{value:,.2f}".replace(".00", "")


def clean_mobile(value: str) -> str:
    return re.sub(r"\D", "", value or "")


def india_whatsapp_number(mobile: str) -> str:
    digits = clean_mobile(mobile)
    if len(digits) == 10:
        return f"91{digits}"
    if digits.startswith("91") and len(digits) == 12:
        return digits
    return digits


def whatsapp_url(mobile: str, message: str) -> str:
    return f"https://wa.me/{india_whatsapp_number(mobile)}?text={quote(message)}"


def parse_date(value) -> date:
    if isinstance(value, date):
        return value
    return datetime.strptime(str(value), "%Y-%m-%d").date()


def next_id(items: list[dict], prefix: str) -> str:
    numbers = []
    for item in items:
        item_id = str(item.get("id", ""))
        if item_id.startswith(prefix):
            suffix = item_id[len(prefix):]
            if suffix.isdigit():
                numbers.append(int(suffix))
    return f"{prefix}{max(numbers, default=0) + 1:04d}"


def customer_by_id(customer_id: str) -> dict | None:
    return next((c for c in st.session_state.customers if c["id"] == customer_id), None)


def loan_by_id(loan_id: str) -> dict | None:
    return next((l for l in st.session_state.loans if l["id"] == loan_id), None)


def loan_payments(loan_id: str) -> list[dict]:
    return sorted(
        [p for p in st.session_state.payments if p["loan_id"] == loan_id],
        key=lambda p: (parse_date(p["payment_date"]), p["id"]),
    )


def calculate_loan(loan: dict, as_of: date | None = None) -> dict:
    """
    Demo calculation:
    - Monthly rate is converted proportionally by days / 30.
    - At each partial payment date, interest is added up to that date.
    - Payment reduces the running balance.
    - Future interest applies on the remaining balance.
    """
    as_of = as_of or date.today()
    start = parse_date(loan["loan_date"])
    as_of = max(as_of, start)
    rate = float(loan["monthly_rate"])
    opening_amount = float(loan["amount"])

    balance = opening_amount
    cursor = start
    total_interest = 0.0
    total_paid = 0.0

    for payment in loan_payments(loan["id"]):
        pay_date = parse_date(payment["payment_date"])
        if pay_date < start or pay_date > as_of:
            continue

        days = max((pay_date - cursor).days, 0)
        interest = balance * (rate / 100) * (days / 30)
        balance += interest
        total_interest += interest

        paid = min(float(payment["amount"]), balance)
        balance -= paid
        total_paid += paid
        cursor = pay_date

    remaining_days = max((as_of - cursor).days, 0)
    remaining_interest = balance * (rate / 100) * (remaining_days / 30)
    balance += remaining_interest
    total_interest += remaining_interest

    status = "Closed" if balance <= 0.01 else "Active"
    return {
        "days_passed": max((as_of - start).days, 0),
        "principal": opening_amount,
        "total_interest": round(total_interest, 2),
        "total_paid": round(total_paid, 2),
        "remaining": round(max(balance, 0.0), 2),
        "total_payable_before_payments": round(opening_amount + total_interest, 2),
        "status": status,
    }


def active_loans(customer_id: str | None = None) -> list[dict]:
    result = []
    for loan in st.session_state.loans:
        if customer_id and loan["customer_id"] != customer_id:
            continue
        if calculate_loan(loan)["status"] == "Active":
            result.append(loan)
    return result


def customer_pending(customer_id: str) -> float:
    return sum(calculate_loan(loan)["remaining"] for loan in active_loans(customer_id))


def customer_search(query: str) -> list[dict]:
    q = (query or "").strip().lower()
    if not q:
        return st.session_state.customers
    digits = clean_mobile(q)
    return [
        c
        for c in st.session_state.customers
        if q in c["name"].lower()
        or (digits and digits in clean_mobile(c["mobile"]))
    ]


def loan_message(customer: dict, loan: dict) -> str:
    calc = calculate_loan(loan)
    return (
        f"Namaste {customer['name']} Ji,\n"
        f"Aapko {money(loan['amount'])} ka loan "
        f"{loan['monthly_rate']}% prati mahina byaaj par "
        f"{parse_date(loan['loan_date']).strftime('%d-%m-%Y')} ko diya gaya hai.\n"
        f"Loan ID: {loan['id']}\n"
        f"Aaj tak baki rashi: {money(calc['remaining'])}\n"
        "Dhanyavaad."
    )


def payment_message(customer: dict, loan: dict, payment: dict) -> str:
    calc = calculate_loan(loan)
    return (
        f"Namaste {customer['name']} Ji,\n"
        f"Aapka {money(payment['amount'])} payment jama ho gaya hai.\n"
        f"Loan ID: {loan['id']}\n"
        f"Payment Date: {parse_date(payment['payment_date']).strftime('%d-%m-%Y')}\n"
        f"Ab baki rashi: {money(calc['remaining'])}\n"
        "Dhanyavaad."
    )


def reminder_message(customer: dict, loan: dict) -> str:
    calc = calculate_loan(loan)
    return (
        f"Namaste {customer['name']} Ji,\n"
        f"Aapke Loan ID {loan['id']} ki baki rashi {money(calc['remaining'])} hai.\n"
        f"Monthly Interest: {loan['monthly_rate']}%\n"
        f"Kripya payment sambandhi jankari ke liye sampark karein.\n"
        "Dhanyavaad."
    )


def initialise_demo_data() -> None:
    if "customers" not in st.session_state:
        st.session_state.customers = [
            {
                "id": "CUS0001",
                "name": "Ramesh Kumar",
                "mobile": "9876543210",
                "city": "Ratlam",
                "created_at": str(date.today() - timedelta(days=65)),
            },
            {
                "id": "CUS0002",
                "name": "Sunita Sharma",
                "mobile": "9123456780",
                "city": "Jaora",
                "created_at": str(date.today() - timedelta(days=38)),
            },
            {
                "id": "CUS0003",
                "name": "Amit Verma",
                "mobile": "9988776655",
                "city": "Ratlam",
                "created_at": str(date.today() - timedelta(days=22)),
            },
        ]

    if "loans" not in st.session_state:
        st.session_state.loans = [
            {
                "id": "LN0001",
                "customer_id": "CUS0001",
                "amount": 10000.0,
                "monthly_rate": 5.0,
                "loan_date": str(date.today() - timedelta(days=45)),
                "note": "First demo loan",
            },
            {
                "id": "LN0002",
                "customer_id": "CUS0001",
                "amount": 5000.0,
                "monthly_rate": 4.0,
                "loan_date": str(date.today() - timedelta(days=30)),
                "note": "Second demo loan",
            },
            {
                "id": "LN0003",
                "customer_id": "CUS0002",
                "amount": 7500.0,
                "monthly_rate": 3.0,
                "loan_date": str(date.today() - timedelta(days=25)),
                "note": "",
            },
            {
                "id": "LN0004",
                "customer_id": "CUS0003",
                "amount": 3000.0,
                "monthly_rate": 5.0,
                "loan_date": str(date.today() - timedelta(days=12)),
                "note": "",
            },
        ]

    if "payments" not in st.session_state:
        st.session_state.payments = [
            {
                "id": "PAY0001",
                "loan_id": "LN0001",
                "amount": 4000.0,
                "payment_date": str(date.today() - timedelta(days=10)),
                "note": "Demo partial payment",
            },
            {
                "id": "PAY0002",
                "loan_id": "LN0002",
                "amount": 1000.0,
                "payment_date": str(date.today() - timedelta(days=5)),
                "note": "",
            },
        ]

    st.session_state.setdefault("authenticated", False)
    st.session_state.setdefault("last_whatsapp", None)
    st.session_state.setdefault("page", "Dashboard")


def reset_demo_data() -> None:
    for key in ["customers", "loans", "payments", "last_whatsapp"]:
        st.session_state.pop(key, None)
    initialise_demo_data()


# -----------------------------
# Login
# -----------------------------
def get_admin_credentials() -> tuple[str, str]:
    try:
        username = st.secrets.get("ADMIN_USERNAME", "admin")
        password = st.secrets.get("ADMIN_PASSWORD", "admin123")
    except Exception:
        username = os.getenv("ADMIN_USERNAME", "admin")
        password = os.getenv("ADMIN_PASSWORD", "admin123")
    return str(username), str(password)


def login_screen() -> None:
    st.markdown(
        """
        <div class="login-wrap">
            <h2 style="margin-top:0;">💰 Loan Management</h2>
            <p class="muted">Single Admin Demo Login</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, center, _ = st.columns([0.1, 0.8, 0.1])
    with center:
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="admin")
            password = st.text_input("Password", type="password", placeholder="admin123")
            submitted = st.form_submit_button("Login", use_container_width=True)

        st.info("Demo login: **admin** / **admin123**")

        if submitted:
            admin_user, admin_password = get_admin_credentials()
            if username == admin_user and password == admin_password:
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("Username ya password galat hai.")


# -----------------------------
# Shared UI
# -----------------------------
def page_header(title: str, subtitle: str = "") -> None:
    st.markdown(
        f"""
        <div class="hero">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def demo_notice() -> None:
    st.markdown(
        """
        <div class="demo-warning">
            <b>Demo mode:</b> Data sirf current Streamlit session me save hai.
            App restart/sleep hone par reset ho sakta hai. Database next version me add hoga.
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_loan_summary(loan: dict, compact: bool = False) -> None:
    customer = customer_by_id(loan["customer_id"])
    calc = calculate_loan(loan)

    st.markdown(
        f"""
        <div class="loan-card">
            <div class="customer-head">
                <div>
                    <div class="customer-name">{loan['id']} · {customer['name'] if customer else ''}</div>
                    <div class="muted">
                        Loan {money(loan['amount'])} · {loan['monthly_rate']}% monthly ·
                        {parse_date(loan['loan_date']).strftime('%d-%m-%Y')}
                    </div>
                </div>
                <span class="badge">{calc['status']}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(4 if not compact else 2)
    values = [
        ("Days", calc["days_passed"]),
        ("Interest", money(calc["total_interest"])),
        ("Paid", money(calc["total_paid"])),
        ("Remaining", money(calc["remaining"])),
    ]
    for col, (label, value) in zip(cols, values):
        col.metric(label, value)


# -----------------------------
# Pages
# -----------------------------
def dashboard_page() -> None:
    page_header(APP_TITLE, "Single Admin • Multiple Loans • Free WhatsApp Click")
    demo_notice()

    all_active = active_loans()
    pending = sum(calculate_loan(loan)["remaining"] for loan in all_active)
    today_total = sum(
        float(p["amount"])
        for p in st.session_state.payments
        if parse_date(p["payment_date"]) == date.today()
    )
    overdue = sum(1 for loan in all_active if calculate_loan(loan)["days_passed"] >= 30)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Active Loans", len(all_active))
    c2.metric("Pending Amount", money(pending))
    c3.metric("Today Collection", money(today_total))
    c4.metric("30+ Days Loans", overdue)

    st.subheader("Quick Actions")
    q1, q2, q3 = st.columns(3)
    if q1.button("➕ Add New Loan", use_container_width=True):
        st.session_state.page = "Add Loan"
        st.rerun()
    if q2.button("👥 Customer Status", use_container_width=True):
        st.session_state.page = "Customer Status"
        st.rerun()
    if q3.button("💳 Payment Entry", use_container_width=True):
        st.session_state.page = "Payment Entry"
        st.rerun()

    st.subheader("Recent Active Loans")
    recent = sorted(
        all_active,
        key=lambda x: parse_date(x["loan_date"]),
        reverse=True,
    )[:5]
    for loan in recent:
        render_loan_summary(loan, compact=True)


def add_loan_page() -> None:
    page_header("Add New Loan", "Existing customer ko second/third loan bhi de sakte hain")
    demo_notice()

    mode = st.radio(
        "Customer",
        ["New customer", "Existing customer"],
        horizontal=True,
    )

    with st.form("add_loan_form", clear_on_submit=False):
        selected_customer_id = None

        if mode == "Existing customer":
            options = {
                f"{c['name']} • {c['mobile']}": c["id"]
                for c in st.session_state.customers
            }
            selected_label = st.selectbox("Select customer", list(options.keys()))
            selected_customer_id = options[selected_label]
            selected = customer_by_id(selected_customer_id)
            st.caption(
                f"Is customer ke abhi {len(active_loans(selected_customer_id))} active loan hain."
            )
            name = selected["name"]
            mobile = selected["mobile"]
            city = selected.get("city", "")
        else:
            name = st.text_input("Customer Name *", placeholder="Customer ka naam")
            mobile = st.text_input("Mobile Number *", placeholder="10 digit mobile")
            city = st.text_input("City", placeholder="Ratlam")

        amount = st.number_input(
            "Loan Amount (₹) *",
            min_value=1.0,
            value=10000.0,
            step=500.0,
        )
        monthly_rate = st.number_input(
            "Monthly Interest (%) *",
            min_value=0.0,
            max_value=100.0,
            value=5.0,
            step=0.25,
        )
        loan_date = st.date_input("Loan Date *", value=date.today())
        note = st.text_area("Note", placeholder="Optional note")
        submit = st.form_submit_button("Save Loan", use_container_width=True)

    if submit:
        digits = clean_mobile(mobile)

        if not name.strip():
            st.error("Customer name jaruri hai.")
            return
        if len(digits) != 10:
            st.error("10 digit mobile number dalo.")
            return

        if mode == "New customer":
            existing = next(
                (c for c in st.session_state.customers if clean_mobile(c["mobile"]) == digits),
                None,
            )
            if existing:
                selected_customer_id = existing["id"]
                st.info(
                    "Mobile number pehle se mila, isliye loan existing customer me add kiya gaya."
                )
            else:
                selected_customer_id = next_id(st.session_state.customers, "CUS")
                st.session_state.customers.append(
                    {
                        "id": selected_customer_id,
                        "name": name.strip(),
                        "mobile": digits,
                        "city": city.strip(),
                        "created_at": str(date.today()),
                    }
                )

        loan_id = next_id(st.session_state.loans, "LN")
        new_loan = {
            "id": loan_id,
            "customer_id": selected_customer_id,
            "amount": float(amount),
            "monthly_rate": float(monthly_rate),
            "loan_date": str(loan_date),
            "note": note.strip(),
        }
        st.session_state.loans.append(new_loan)

        customer = customer_by_id(selected_customer_id)
        message = loan_message(customer, new_loan)
        st.session_state.last_whatsapp = {
            "type": "loan",
            "mobile": customer["mobile"],
            "message": message,
            "title": f"{loan_id} WhatsApp message",
        }

        st.success(
            f"{loan_id} save ho gaya. {customer['name']} ke total "
            f"{len(active_loans(selected_customer_id))} active loans hain."
        )

    if st.session_state.last_whatsapp and st.session_state.last_whatsapp["type"] == "loan":
        item = st.session_state.last_whatsapp
        st.markdown('<div class="whatsapp-note"><b>WhatsApp message ready</b><br>Button dabane par WhatsApp khulega. Message edit karke send kar sakte ho.</div>', unsafe_allow_html=True)
        st.code(item["message"], language=None)
        st.link_button(
            "🟢 Open WhatsApp Message",
            whatsapp_url(item["mobile"], item["message"]),
            use_container_width=True,
        )


def customer_status_page() -> None:
    page_header("Customer Status", "Sabhi customers • Name/mobile search • Multiple loans")
    demo_notice()

    search = st.text_input(
        "Search customer",
        placeholder="Name ya mobile number dalo",
        key="customer_status_search",
    )
    filtered = customer_search(search)

    f1, f2 = st.columns(2)
    f1.metric("Customers Found", len(filtered))
    f2.metric(
        "Total Pending",
        money(sum(customer_pending(c["id"]) for c in filtered)),
    )

    if not filtered:
        st.warning("Koi customer nahi mila.")
        return

    for customer in filtered:
        loans = [
            loan for loan in st.session_state.loans
            if loan["customer_id"] == customer["id"]
        ]
        active_count = len(
            [loan for loan in loans if calculate_loan(loan)["status"] == "Active"]
        )

        title = (
            f"👤 {customer['name']} • {customer['mobile']} "
            f"• {active_count} Active Loan • Pending {money(customer_pending(customer['id']))}"
        )
        with st.expander(title, expanded=(len(filtered) == 1)):
            st.caption(
                f"Customer ID: {customer['id']} • City: {customer.get('city') or '-'}"
            )

            if not loans:
                st.info("Is customer ka koi loan nahi hai.")
                continue

            for loan in sorted(loans, key=lambda x: parse_date(x["loan_date"]), reverse=True):
                render_loan_summary(loan)
                calc = calculate_loan(loan)

                message = reminder_message(customer, loan)
                st.link_button(
                    f"🟢 WhatsApp Reminder — {loan['id']}",
                    whatsapp_url(customer["mobile"], message),
                    use_container_width=True,
                )
                st.divider()


def payment_entry_page() -> None:
    page_header("Payment Entry", "Customer search karke har loan ki alag payment jama karein")
    demo_notice()

    search = st.text_input(
        "Search customer",
        placeholder="Name ya mobile number dalo",
        key="payment_search",
    )
    filtered = customer_search(search)

    if not filtered:
        st.warning("Koi customer nahi mila.")
        return

    labels = {
        f"{c['name']} • {c['mobile']} • {len(active_loans(c['id']))} Active": c["id"]
        for c in filtered
    }
    selected_label = st.selectbox("Select customer", list(labels.keys()))
    customer = customer_by_id(labels[selected_label])
    loans = active_loans(customer["id"])

    st.markdown(
        f"""
        <div class="section-card">
            <div class="customer-head">
                <div>
                    <div class="customer-name">{customer['name']}</div>
                    <div class="muted">{customer['mobile']} • {customer.get('city') or '-'}</div>
                </div>
                <span class="badge">{len(loans)} Active Loans</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not loans:
        st.success("Is customer ka koi active loan nahi hai.")
        return

    for loan in loans:
        calc = calculate_loan(loan)
        st.markdown(
            f"""
            <div class="loan-card">
                <div class="customer-head">
                    <div>
                        <div class="customer-name">{loan['id']}</div>
                        <div class="muted">
                            {money(loan['amount'])} @ {loan['monthly_rate']}% monthly
                            • {calc['days_passed']} days
                        </div>
                    </div>
                    <span class="badge">Remaining {money(calc['remaining'])}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Interest", money(calc["total_interest"]))
        c2.metric("Total Paid", money(calc["total_paid"]))
        c3.metric("Remaining", money(calc["remaining"]))
        c4.metric("Status", calc["status"])

        with st.form(f"payment_form_{loan['id']}"):
            amount = st.number_input(
                "Payment Amount (₹)",
                min_value=1.0,
                max_value=max(float(calc["remaining"]), 1.0),
                value=min(1000.0, max(float(calc["remaining"]), 1.0)),
                step=100.0,
                key=f"amount_{loan['id']}",
            )
            payment_date = st.date_input(
                "Payment Date",
                value=date.today(),
                min_value=parse_date(loan["loan_date"]),
                max_value=date.today(),
                key=f"date_{loan['id']}",
            )
            note = st.text_input(
                "Payment Note",
                placeholder="Optional",
                key=f"note_{loan['id']}",
            )
            submit = st.form_submit_button(
                f"Record Payment for {loan['id']}",
                use_container_width=True,
            )

        if submit:
            current = calculate_loan(loan, payment_date)
            if amount > current["remaining"] + 0.01:
                st.error(
                    f"Payment {money(amount)} baki rashi {money(current['remaining'])} se zyada hai."
                )
            else:
                payment = {
                    "id": next_id(st.session_state.payments, "PAY"),
                    "loan_id": loan["id"],
                    "amount": float(amount),
                    "payment_date": str(payment_date),
                    "note": note.strip(),
                }
                st.session_state.payments.append(payment)

                message = payment_message(customer, loan, payment)
                st.session_state.last_whatsapp = {
                    "type": "payment",
                    "mobile": customer["mobile"],
                    "message": message,
                    "title": f"{payment['id']} WhatsApp message",
                }
                st.success(
                    f"{payment['id']} save ho gaya. Payment: {money(amount)}"
                )
                st.rerun()

        b1, b2 = st.columns(2)
        b1.link_button(
            f"🟢 WhatsApp Reminder",
            whatsapp_url(customer["mobile"], reminder_message(customer, loan)),
            use_container_width=True,
        )
        b2.link_button(
            f"🟢 Loan Details",
            whatsapp_url(customer["mobile"], loan_message(customer, loan)),
            use_container_width=True,
        )
        st.divider()

    if st.session_state.last_whatsapp and st.session_state.last_whatsapp["type"] == "payment":
        item = st.session_state.last_whatsapp
        st.markdown('<div class="whatsapp-note"><b>Payment confirmation ready</b><br>WhatsApp kholkar send karein.</div>', unsafe_allow_html=True)
        st.code(item["message"], language=None)
        st.link_button(
            "🟢 Open Payment WhatsApp",
            whatsapp_url(item["mobile"], item["message"]),
            use_container_width=True,
        )


def payment_history_page() -> None:
    page_header("Payment History", "Customer aur loan ke hisab se payment record")
    demo_notice()

    search = st.text_input(
        "Search",
        placeholder="Customer name, mobile, loan ID ya payment ID",
        key="history_search",
    ).lower().strip()

    rows = []
    for payment in sorted(
        st.session_state.payments,
        key=lambda p: parse_date(p["payment_date"]),
        reverse=True,
    ):
        loan = loan_by_id(payment["loan_id"])
        customer = customer_by_id(loan["customer_id"]) if loan else None
        row = {
            "Payment ID": payment["id"],
            "Date": parse_date(payment["payment_date"]).strftime("%d-%m-%Y"),
            "Customer": customer["name"] if customer else "-",
            "Mobile": customer["mobile"] if customer else "-",
            "Loan ID": payment["loan_id"],
            "Amount": float(payment["amount"]),
            "Note": payment.get("note", ""),
        }
        haystack = " ".join(str(v).lower() for v in row.values())
        if not search or search in haystack:
            rows.append(row)

    if not rows:
        st.info("Payment record nahi mila.")
        return

    display = pd.DataFrame(rows)
    display["Amount"] = display["Amount"].apply(money)
    st.dataframe(display, use_container_width=True, hide_index=True)

    csv_rows = pd.DataFrame(rows)
    st.download_button(
        "Download Payment CSV",
        csv_rows.to_csv(index=False).encode("utf-8"),
        file_name=f"payment_history_{date.today()}.csv",
        mime="text/csv",
        use_container_width=True,
    )


def reports_page() -> None:
    page_header("Reports", "Loan aur payment summary download karein")
    demo_notice()

    r1, r2 = st.columns(2)
    start = r1.date_input(
        "From Date",
        value=date.today() - timedelta(days=90),
        key="report_start",
    )
    end = r2.date_input(
        "To Date",
        value=date.today(),
        min_value=start,
        key="report_end",
    )

    loan_rows = []
    for loan in st.session_state.loans:
        loan_date = parse_date(loan["loan_date"])
        if not (start <= loan_date <= end):
            continue
        customer = customer_by_id(loan["customer_id"])
        calc = calculate_loan(loan, end)
        loan_rows.append(
            {
                "Loan ID": loan["id"],
                "Customer": customer["name"] if customer else "-",
                "Mobile": customer["mobile"] if customer else "-",
                "Loan Date": loan_date.strftime("%d-%m-%Y"),
                "Loan Amount": float(loan["amount"]),
                "Monthly Rate %": float(loan["monthly_rate"]),
                "Interest": calc["total_interest"],
                "Paid": calc["total_paid"],
                "Remaining": calc["remaining"],
                "Status": calc["status"],
            }
        )

    if not loan_rows:
        st.info("Selected dates me koi loan nahi mila.")
        return

    total_given = sum(r["Loan Amount"] for r in loan_rows)
    total_paid = sum(r["Paid"] for r in loan_rows)
    total_remaining = sum(r["Remaining"] for r in loan_rows)

    a, b, c = st.columns(3)
    a.metric("Loan Given", money(total_given))
    b.metric("Collected", money(total_paid))
    c.metric("Remaining", money(total_remaining))

    df = pd.DataFrame(loan_rows)
    display_df = df.copy()
    for col in ["Loan Amount", "Interest", "Paid", "Remaining"]:
        display_df[col] = display_df[col].apply(money)
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    st.download_button(
        "Download Loan Report CSV",
        df.to_csv(index=False).encode("utf-8"),
        file_name=f"loan_report_{start}_to_{end}.csv",
        mime="text/csv",
        use_container_width=True,
    )


def ai_analysis_page() -> None:
    page_header("Smart Analysis", "Bina paid API ke local rule-based risk analysis")
    demo_notice()

    analyses = []
    for loan in active_loans():
        customer = customer_by_id(loan["customer_id"])
        calc = calculate_loan(loan)

        score = 0
        reasons = []

        if calc["days_passed"] >= 60:
            score += 3
            reasons.append("60+ days old")
        elif calc["days_passed"] >= 30:
            score += 2
            reasons.append("30+ days old")
        elif calc["days_passed"] >= 15:
            score += 1
            reasons.append("15+ days old")

        if calc["remaining"] >= 25000:
            score += 3
            reasons.append("high pending amount")
        elif calc["remaining"] >= 10000:
            score += 2
            reasons.append("medium pending amount")
        elif calc["remaining"] >= 5000:
            score += 1
            reasons.append("pending above ₹5,000")

        if calc["total_paid"] == 0 and calc["days_passed"] >= 20:
            score += 2
            reasons.append("no payment yet")

        if score >= 5:
            risk = "High"
        elif score >= 3:
            risk = "Medium"
        else:
            risk = "Low"

        analyses.append(
            {
                "Risk": risk,
                "Customer": customer["name"],
                "Mobile": customer["mobile"],
                "Loan ID": loan["id"],
                "Days": calc["days_passed"],
                "Remaining": calc["remaining"],
                "Reason": ", ".join(reasons) or "normal",
                "_score": score,
            }
        )

    analyses.sort(key=lambda x: (x["_score"], x["Remaining"]), reverse=True)

    high = len([a for a in analyses if a["Risk"] == "High"])
    medium = len([a for a in analyses if a["Risk"] == "Medium"])
    low = len([a for a in analyses if a["Risk"] == "Low"])

    c1, c2, c3 = st.columns(3)
    c1.metric("High Risk", high)
    c2.metric("Medium Risk", medium)
    c3.metric("Low Risk", low)

    st.subheader("Priority Recovery List")
    for item in analyses:
        icon = "🔴" if item["Risk"] == "High" else "🟠" if item["Risk"] == "Medium" else "🟢"
        with st.expander(
            f"{icon} {item['Customer']} • {item['Loan ID']} • {money(item['Remaining'])}"
        ):
            st.write(
                f"**Risk:** {item['Risk']}  \n"
                f"**Days:** {item['Days']}  \n"
                f"**Reason:** {item['Reason']}"
            )
            customer = next(
                c for c in st.session_state.customers
                if c["mobile"] == item["Mobile"]
            )
            loan = loan_by_id(item["Loan ID"])
            st.link_button(
                "🟢 Send WhatsApp Reminder",
                whatsapp_url(customer["mobile"], reminder_message(customer, loan)),
                use_container_width=True,
            )

    st.caption(
        "Ye demo AI/API nahi hai. Ye local rules se risk nikalta hai. "
        "Database data badhne ke baad free/local ML model add kiya ja sakta hai."
    )


# -----------------------------
# Main
# -----------------------------
initialise_demo_data()

if not st.session_state.authenticated:
    login_screen()
    st.stop()

with st.sidebar:
    st.markdown("## 💰 Loan Manager")
    st.caption("Single Admin Demo")

    pages = [
        "Dashboard",
        "Add Loan",
        "Customer Status",
        "Payment Entry",
        "Payment History",
        "Reports",
        "AI Analysis",
    ]

    current_index = pages.index(st.session_state.page) if st.session_state.page in pages else 0
    selected_page = st.radio(
        "Menu",
        pages,
        index=current_index,
        label_visibility="collapsed",
    )
    st.session_state.page = selected_page

    st.divider()
    if st.button("Reset Demo Data", use_container_width=True):
        reset_demo_data()
        st.rerun()

    if st.button("Logout", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()

# Mobile-visible navigation
mobile_page = st.selectbox(
    "📱 Page",
    pages,
    index=pages.index(st.session_state.page),
    key="mobile_navigation",
)
if mobile_page != st.session_state.page:
    st.session_state.page = mobile_page
    st.rerun()

page_map = {
    "Dashboard": dashboard_page,
    "Add Loan": add_loan_page,
    "Customer Status": customer_status_page,
    "Payment Entry": payment_entry_page,
    "Payment History": payment_history_page,
    "Reports": reports_page,
    "AI Analysis": ai_analysis_page,
}

page_map[st.session_state.page]()
