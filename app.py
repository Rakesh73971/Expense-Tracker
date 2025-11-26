import io
from datetime import date
from pathlib import Path
from typing import Dict, List

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st


DATA_PATH = Path("data") / "sample_expenses.csv"
DEFAULT_BUDGETS = {
    "Groceries": 450.0,
    "Housing": 1200.0,
    "Food & Dining": 250.0,
    "Transport": 150.0,
    "Entertainment": 120.0,
    "Health & Fitness": 120.0,
    "Utilities": 200.0,
    "Work": 150.0,
}


@st.cache_data
def load_sample_data() -> pd.DataFrame:
    if DATA_PATH.exists():
        return pd.read_csv(DATA_PATH)
    return pd.DataFrame(columns=["date", "description", "category", "amount", "payment_method"])


def load_uploaded_data(uploaded_file) -> pd.DataFrame:
    try:
        df = pd.read_csv(uploaded_file)
        return df
    except Exception:
        uploaded_file.seek(0)
        return pd.read_excel(uploaded_file)


def clean_data(raw_df: pd.DataFrame) -> pd.DataFrame:
    if raw_df.empty:
        return raw_df

    df = raw_df.copy()
    df.columns = [col.strip().lower() for col in df.columns]

    rename_map = {
        "transaction": "description",
        "details": "description",
        "category name": "category",
        "amount ($)": "amount",
    }
    df = df.rename(columns=rename_map)

    if "date" not in df.columns:
        raise ValueError("Dataset must include a 'date' column.")
    if "amount" not in df.columns:
        raise ValueError("Dataset must include an 'amount' column.")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["category"] = df.get("category", pd.Series(["Uncategorized"] * len(df))).fillna("Uncategorized")
    df["description"] = df.get("description", pd.Series([""] * len(df))).fillna("")

    df = df.dropna(subset=["date", "amount"])
    df = df[df["amount"] != 0]

    return df.sort_values("date")


def group_summaries(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    if df.empty:
        return {"by_category": df, "by_month": df}

    by_category = df.groupby("category", as_index=False)["amount"].sum().sort_values("amount", ascending=False)
    by_month = (
        df.assign(month=lambda d: d["date"].dt.to_period("M").dt.to_timestamp())
        .groupby("month", as_index=False)["amount"].sum()
        .sort_values("month")
    )
    return {"by_category": by_category, "by_month": by_month}


def calc_budget_alerts(df: pd.DataFrame, budgets: Dict[str, float]) -> List[str]:
    if df.empty:
        return ["No expenses recorded yet."]

    category_totals = df.groupby("category")["amount"].sum()
    alerts = []
    for category, budget in budgets.items():
        spent = category_totals.get(category, 0.0)
        if spent >= budget > 0:
            overrun = spent - budget
            alerts.append(
                f"{category}: over budget by ${overrun:,.2f} (spent ${spent:,.2f} / budget ${budget:,.2f})"
            )
        elif spent >= 0.9 * budget and budget > 0:
            alerts.append(
                f"{category}: {spent / budget:.0%} of budget used (spent ${spent:,.2f} / budget ${budget:,.2f})"
            )
    if not alerts:
        alerts.append("All monitored categories are within budget 🎯")
    return alerts


def build_excel_report(df: pd.DataFrame, cat_summary: pd.DataFrame, month_summary: pd.DataFrame) -> io.BytesIO | None:
    if df.empty:
        return None

    engines = ("xlsxwriter", "openpyxl")
    for engine in engines:
        buffer = io.BytesIO()
        try:
            with pd.ExcelWriter(buffer, engine=engine) as writer:
                df.to_excel(writer, index=False, sheet_name="Raw Expenses")
                cat_summary.to_excel(writer, index=False, sheet_name="By Category")
                month_summary.to_excel(writer, index=False, sheet_name="By Month")
            buffer.seek(0)
            return buffer
        except Exception:
            continue
    return None


def init_session():
    if "manual_expenses" not in st.session_state:
        st.session_state.manual_expenses = []


def main():
    st.set_page_config(page_title="Expense Insights Dashboard", layout="wide")
    init_session()

    st.title("Expense Insights Dashboard")
    st.caption("Track expenses, monitor budgets, and export reports.")

    with st.sidebar:
        st.header("Budget Controls")
        budget_overrides = {}
        for name, value in DEFAULT_BUDGETS.items():
            budget_overrides[name] = st.number_input(f"{name} budget ($)", min_value=0.0, value=float(value), step=25.0)

        st.divider()
        st.write("Need sample data?")
        sample_btn = st.button("Load bundled sample")

    st.subheader("1. Add new expense")
    categories = list(DEFAULT_BUDGETS.keys()) + ["Travel", "Education", "Other"]
    with st.form("expense_form"):
        col1, col2 = st.columns(2)
        expense_date = col1.date_input("Date", value=date.today())
        amount = col2.number_input("Amount ($)", min_value=0.0, step=1.0, format="%.2f")
        description = st.text_input("Description")
        category = st.selectbox("Category", options=categories, index=0)
        payment_method = st.selectbox("Payment Method", options=["Credit Card", "Debit Card", "Cash", "Digital Wallet", "Bank Transfer"])
        submitted = st.form_submit_button("Add to session")

        if submitted and amount > 0:
            st.session_state.manual_expenses.append(
                {
                    "date": expense_date,
                    "description": description,
                    "category": category,
                    "amount": amount,
                    "payment_method": payment_method,
                }
            )
            st.success("Expense added to this session.")

    st.subheader("2. Upload CSV/Excel")
    uploaded = st.file_uploader("Upload expenses (.csv or .xlsx)", type=["csv", "xlsx"])

    if sample_btn:
        base_df = load_sample_data()
        st.info("Sample data loaded.")
    elif uploaded is not None:
        with st.spinner("Loading uploaded file..."):
            base_df = load_uploaded_data(uploaded)
    else:
        base_df = load_sample_data()

    manual_df = pd.DataFrame(st.session_state.manual_expenses)
    df = pd.concat([base_df, manual_df], ignore_index=True)

    if df.empty:
        st.warning("No data available yet. Upload a file or use the form above.")
        return

    try:
        df = clean_data(df)
    except ValueError as exc:
        st.error(str(exc))
        return

    st.subheader("3. Cleaned expense table")
    st.dataframe(df, use_container_width=True)

    summaries = group_summaries(df)
    col_l, col_r = st.columns(2)
    with col_l:
        st.metric("Total spend", f"${df['amount'].sum():,.2f}")
    with col_r:
        st.metric("Unique categories", df["category"].nunique())

    st.subheader("4. Insights & charts")
    chart_col1, chart_col2 = st.columns(2)
    by_category = summaries["by_category"]
    by_month = summaries["by_month"]

    if not by_category.empty:
        with chart_col1:
            fig1, ax1 = plt.subplots(figsize=(5, 5))
            ax1.pie(by_category["amount"], labels=by_category["category"], autopct="%1.1f%%", startangle=90)
            ax1.set_title("Spend by category")
            st.pyplot(fig1)

    if not by_month.empty:
        with chart_col2:
            fig2, ax2 = plt.subplots(figsize=(6, 4))
            ax2.bar(by_month["month"].dt.strftime("%b %Y"), by_month["amount"], color="#1f77b4")
            ax2.set_title("Monthly spend trend")
            ax2.set_xlabel("Month")
            ax2.set_ylabel("Amount ($)")
            plt.xticks(rotation=45)
            st.pyplot(fig2)

    st.subheader("5. Budget alerts")
    for alert in calc_budget_alerts(df, budget_overrides):
        if "over budget" in alert:
            st.error(alert)
        elif "of budget" in alert:
            st.warning(alert)
        else:
            st.success(alert)

    st.subheader("6. Export report")
    excel_buffer = build_excel_report(df, by_category, by_month)
    if excel_buffer:
        st.download_button(
            label="Download Excel report",
            data=excel_buffer,
            file_name="expense_dashboard_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    else:
        st.info("Add transactions to enable exporting.")


if __name__ == "__main__":
    main()

