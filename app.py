
import sqlite3
from datetime import date
import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="FinTrack | Personal Finance",
    page_icon="💰",
    layout="wide"
)

DB_NAME = "finance.db"


# ---------------- DATABASE ----------------

def connect_db():
    connection = sqlite3.connect(DB_NAME)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            transaction_type TEXT NOT NULL,
            transaction_date TEXT NOT NULL
        )
    """)
    return connection


def add_transaction(description, category, amount, kind, transaction_date):
    connection = connect_db()
    connection.execute("""
        INSERT INTO transactions
        (description, category, amount, transaction_type, transaction_date)
        VALUES (?, ?, ?, ?, ?)
    """, (description, category, amount, kind, str(transaction_date)))
    connection.commit()
    connection.close()


def get_transactions():
    connection = connect_db()
    data = pd.read_sql_query(
        "SELECT * FROM transactions ORDER BY transaction_date DESC",
        connection
    )
    connection.close()
    return data


def delete_transaction(transaction_id):
    connection = connect_db()
    connection.execute(
        "DELETE FROM transactions WHERE id = ?",
        (transaction_id,)
    )
    connection.commit()
    connection.close()


# ---------------- LIGHT THEME DESIGN ----------------

st.markdown("""
<style>
    .stApp {
        background-color: #F6F8FC;
        color: #202B45;
    }

    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E8ECF4;
    }

    .main-title {
        font-size: 34px;
        font-weight: 800;
        color: #26345B;
        margin-bottom: 0;
    }

    .subtitle {
        color: #8791A8;
        font-size: 15px;
        margin-bottom: 25px;
    }

    .metric-card {
        background: #FFFFFF;
        border: 1px solid #E9EDF5;
        border-radius: 18px;
        padding: 22px;
        box-shadow: 0 4px 15px rgba(30, 50, 90, 0.04);
    }

    .metric-label {
        color: #8993A8;
        font-size: 14px;
        font-weight: 600;
    }

    .metric-value {
        color: #26345B;
        font-size: 27px;
        font-weight: 800;
        margin-top: 8px;
    }

    .section-title {
        color: #26345B;
        font-size: 21px;
        font-weight: 750;
    }

    div.stButton > button {
        border-radius: 10px;
        border: none;
        background-color: #6558D3;
        color: white;
        font-weight: 600;
        padding: 10px 20px;
    }

    div.stButton > button:hover {
        background-color: #5144BC;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.markdown(
    '<div class="main-title">💰 FinTrack</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your money, organised. '
    'Your financial picture, simplified.</div>',
    unsafe_allow_html=True
)


# ---------------- SIDEBAR ----------------

st.sidebar.markdown("## 💜 FinTrack")
st.sidebar.caption("PERSONAL FINANCE MANAGER")

page = st.sidebar.radio(
    "NAVIGATION",
    ["Dashboard", "Transactions", "Add Transaction", "About"]
)

st.sidebar.divider()
st.sidebar.caption("Stay organised. Track your progress.")


# ---------------- LOAD DATA ----------------

df = get_transactions()

if not df.empty:
    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"]
    )
    df["amount"] = pd.to_numeric(df["amount"])


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.markdown("## Overview")
    st.write("Here is a summary of your financial activity.")

    income = 0
    expenses = 0

    if not df.empty:
        income = df.loc[
            df["transaction_type"] == "Income", "amount"
        ].sum()

        expenses = df.loc[
            df["transaction_type"] == "Expense", "amount"
        ].sum()

    balance = income - expenses

    # Dashboard cards
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Income</div>
            <div class="metric-value">R {income:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Expenses</div>
            <div class="metric-value">R {expenses:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Available Balance</div>
            <div class="metric-value">R {balance:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.markdown("## Financial Insights")

    if not df.empty:

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Income vs Expenses")

            summary = pd.DataFrame({
                "Type": ["Income", "Expenses"],
                "Amount": [income, expenses]
            })

            fig = px.bar(
                summary,
                x="Type",
                y="Amount",
                color="Type",
                color_discrete_map={
                    "Income": "#5CC9A7",
                    "Expenses": "#F28B82"
                },
                template="plotly_white"
            )

            fig.update_layout(
                showlegend=False,
                yaxis_title="Amount (R)",
                xaxis_title="",
                margin=dict(t=20, b=20)
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("### Spending by Category")

            spending = df[
                df["transaction_type"] == "Expense"
            ]

            if not spending.empty:
                category_data = (
                    spending.groupby("category")["amount"]
                    .sum()
                    .reset_index()
                )

                fig = px.pie(
                    category_data,
                    names="category",
                    values="amount",
                    hole=0.55,
                    template="plotly_white"
                )

                fig.update_layout(margin=dict(t=20, b=20))
                st.plotly_chart(
                    fig,
                    use_container_width=True
                )
            else:
                st.info("Add expenses to see your spending chart.")

        st.markdown("### Recent Transactions")

        recent = df.head(5)[
            ["description", "category", "amount",
             "transaction_type", "transaction_date"]
        ].copy()

        recent["transaction_date"] = (
            recent["transaction_date"].dt.strftime("%d %b %Y")
        )

        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "Welcome to FinTrack! Add your first transaction "
            "to see your dashboard and financial charts."
        )


# ---------------- TRANSACTIONS ----------------

elif page == "Transactions":

    st.markdown("## Transaction History")
    st.write("View and search your recorded transactions.")

    if df.empty:
        st.info("No transactions have been added yet.")

    else:
        search = st.text_input(
            "🔍 Search transactions",
            placeholder="Search description or category..."
        )

        filtered = df.copy()

        if search:
            filtered = filtered[
                filtered["description"].str.contains(
                    search, case=False, na=False
                )
                | filtered["category"].str.contains(
                    search, case=False, na=False
                )
            ]

        st.dataframe(
            filtered[
                ["id", "description", "category", "amount",
                 "transaction_type", "transaction_date"]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### Delete a transaction")

        transaction_ids = filtered["id"].tolist()

        if transaction_ids:
            selected_id = st.selectbox(
                "Select transaction ID",
                transaction_ids
            )

            if st.button("Delete selected transaction"):
                delete_transaction(selected_id)
                st.success("Transaction deleted successfully!")
                st.rerun()


# ---------------- ADD TRANSACTION ----------------

elif page == "Add Transaction":

    st.markdown("## Add a Transaction")
    st.write("Record your income or expenses below.")

    with st.form("transaction_form"):

        description = st.text_input(
            "Description",
            placeholder="e.g. Monthly salary"
        )

        col1, col2 = st.columns(2)

        with col1:
            kind = st.selectbox(
                "Transaction Type",
                ["Income", "Expense"]
            )

            amount = st.number_input(
                "Amount (R)",
                min_value=0.01,
                value=100.00,
                step=10.00
            )

        with col2:
            category_options = [
                "Salary", "Food", "Transport", "Shopping",
                "Education", "Entertainment", "Bills",
                "Healthcare", "Other"
            ]

            category = st.selectbox(
                "Category",
                category_options
            )

            transaction_date = st.date_input(
                "Transaction Date",
                value=date.today()
            )

        submitted = st.form_submit_button(
            "➕ Save Transaction"
        )

        if submitted:
            if description.strip():
                add_transaction(
                    description.strip(),
                    category,
                    amount,
                    kind,
                    transaction_date
                )

                st.success("Transaction saved successfully!")
                st.rerun()

            else:
                st.error("Please enter a transaction description.")


# ---------------- ABOUT ----------------

elif page == "About":

    st.markdown("## About FinTrack")

    st.write("""
    FinTrack is a personal finance tracking application
    developed with Python.

    Its purpose is to help users organise and understand
    their recorded income and expenses through a simple,
    interactive dashboard.
    """)

    st.markdown("### Features")

    st.markdown("""
    - Income and expense management
    - Transaction history
    - Search functionality
    - Spending categories
    - Interactive financial charts
    - SQLite database storage
    - Responsive dashboard
    """)

    st.markdown("### Technologies")

    st.write("Python • Streamlit • SQLite • Pandas • Plotly")

    st.caption("FinTrack | Python Portfolio Project")
