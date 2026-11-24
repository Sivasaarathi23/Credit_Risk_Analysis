
# ============================================================
# CREDIT RISK ANALYSIS DASHBOARD
# Python | Pandas | MySQL | SQLAlchemy | Streamlit | Plotly
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from sqlalchemy import create_engine, URL, text


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Credit Risk Analysis Dashboard",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.success("CORRECT CREDIT RISK APP IS RUNNING")
st.write("Running file:", __file__)


# ============================================================
# 2. CUSTOM DESIGN
# ============================================================

st.markdown("""
<style>

/* Main application background */
.stApp {
    background-color: #F5F7FB;
    color: #172554;
}

/* Main content area */
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

/* All headings */
h1, h2, h3, h4 {
    color: #172554 !important;
    font-weight: 700 !important;
}

/* General text */
p, label, li {
    color: #334155 !important;
}

/* Markdown text */
[data-testid="stMarkdownContainer"] {
    color: #334155 !important;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCE3EF;
    padding: 20px;
    border-radius: 12px;
}

/* Metric labels */
[data-testid="stMetricLabel"] {
    color: #475569 !important;
}

/* Metric values */
[data-testid="stMetricValue"] {
    color: #1D4ED8 !important;
    font-weight: 700 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #EAF0F8 !important;
}


/* MySQL Connected message */
[data-testid="stSidebar"] [data-testid="stAlert"] {
    background-color: #DCFCE7 !important;
    border: 1px solid #86EFAC !important;
    border-radius: 10px !important;
}

[data-testid="stSidebar"] [data-testid="stAlert"] p,
[data-testid="stSidebar"] [data-testid="stAlert"] div,
[data-testid="stSidebar"] [data-testid="stAlert"] span {
    color: #166534 !important;
    font-weight: 700 !important;
}

/* Sidebar text */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #172554 !important;
}

/* Input fields */
.stTextInput input,
.stNumberInput input {
    color: #172554 !important;
    background-color: #FFFFFF !important;
}

/* Buttons */
.stButton button {
    background-color: #2563EB;
    color: #FFFFFF !important;
    border-radius: 8px;
    border: none;
    font-weight: 600;
}

/* Success messages */
[data-testid="stAlert"] {
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)

# ============================================================
# 3. MYSQL DATABASE CONNECTION
# ============================================================

@st.cache_resource
def get_engine():

    url = URL.create(
        drivername="mysql+pymysql",
        username="root",
        password="Sivarathi@83",
        host="localhost",
        port=3306,
        database="credit_risk"
    )

    engine = create_engine(
        url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 10}
    )

    return engine


# ============================================================
# 4. FETCH DATA FROM MYSQL
# ============================================================

@st.cache_data(ttl=300)
def load_data():

    engine = get_engine()

    with engine.connect() as connection:

        df = pd.read_sql(
            text("SELECT * FROM loan_data"),
            connection
        )

    if df.empty:
        raise ValueError("No records found in loan_data table.")

    return df


# ============================================================
# 5. LOAD DATA
# ============================================================

st.title("💳 CREDIT RISK ANALYSIS DASHBOARD")

st.markdown(
    "### Interactive Loan Application and Customer Risk Analysis"
)

try:

    df = load_data()

except Exception as e:

    st.error("Database connection or data loading failed.")
    st.exception(e)
    st.stop()


# ============================================================
# 6. DATA PREPROCESSING
# ============================================================

numeric_columns = [
    "SK_ID_CURR",
    "AMT_ANNUITY",
    "AMT_APPLICATION",
    "AMT_CREDIT",
    "AMT_DOWN_PAYMENT",
    "DAYS_DECISION",
    "DAYS_TERMINATION"
]

for col in numeric_columns:

    if col in df.columns:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )


if "SK_ID_CURR" in df.columns:

    df = df.drop_duplicates()


# ============================================================
# 7. HELPER FUNCTIONS
# ============================================================

def money(value):

    if pd.isna(value):
        return "N/A"

    return f"{value:,.2f}"


def available(columns):

    return all(col in df.columns for col in columns)


def chart(fig):

    st.plotly_chart(
        fig,
        use_container_width=True
    )


def metric(label, value):

    st.metric(label, value)


# ============================================================
# 8. SIDEBAR
# ============================================================

st.sidebar.title("📊 CREDIT RISK")

st.sidebar.markdown("### Dashboard Navigation")

page = st.sidebar.radio(
    "Choose Analysis",
    [
        "Overview",
        "Credit Risk Analysis",
        "Customer Demographics",
        "Financial Insights",
        "Statistical Analysis",
        "Customer Lookup",
        "SQL Data Explorer"
    ]
)

st.sidebar.divider()

st.sidebar.success("MySQL Connected")

st.sidebar.write("Database: credit_risk")
st.sidebar.write("Table: loan_data")

st.sidebar.write(
    f"Total Records: {len(df):,}"
)

st.sidebar.write(
    f"Total Columns: {len(df.columns):,}"
)

if st.sidebar.button("🔄 Refresh Data"):

    load_data.clear()
    st.rerun()


# ============================================================
# 9. OVERVIEW DASHBOARD
# ============================================================

if page == "Overview":

    st.header("📌 Overall Dashboard Overview")

    total_applications = len(df)

    total_credit = (
        df["AMT_CREDIT"].sum()
        if "AMT_CREDIT" in df.columns else 0
    )

    avg_application = (
        df["AMT_APPLICATION"].mean()
        if "AMT_APPLICATION" in df.columns else 0
    )

    approved = 0
    refused = 0

    if "NAME_CONTRACT_STATUS" in df.columns:

        status = df["NAME_CONTRACT_STATUS"].astype(str).str.strip()

        approved = status.str.upper().eq("APPROVED").sum()

        refused = status.str.upper().eq("REFUSED").sum()

    approval_rate = (
        approved / total_applications * 100
        if total_applications else 0
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        metric("Total Applications", f"{total_applications:,}")

    with c2:
        metric("Total Credit Amount", money(total_credit))

    with c3:
        metric("Average Application Amount", money(avg_application))

    c4, c5, c6 = st.columns(3)

    with c4:
        metric("Approved Applications", f"{approved:,}")

    with c5:
        metric("Refused Applications", f"{refused:,}")

    with c6:
        metric("Approval Rate", f"{approval_rate:.2f}%")

    st.divider()

    # APPLICATION STATUS

    if "NAME_CONTRACT_STATUS" in df.columns:

        st.subheader("Application Status Distribution")

        status_df = (
            df["NAME_CONTRACT_STATUS"]
            .fillna("Unknown")
            .value_counts()
            .reset_index()
        )

        status_df.columns = ["Status", "Count"]

        fig = px.pie(
            status_df,
            names="Status",
            values="Count",
            hole=0.45,
            title="Approved, Refused and Other Applications"
        )

        chart(fig)

    # CONTRACT TYPE

    if "NAME_CONTRACT_TYPE" in df.columns:

        st.subheader("Contract Type Distribution")

        contract_df = (
            df["NAME_CONTRACT_TYPE"]
            .fillna("Unknown")
            .value_counts()
            .reset_index()
        )

        contract_df.columns = ["Contract Type", "Count"]

        fig = px.bar(
            contract_df,
            x="Contract Type",
            y="Count",
            color="Contract Type",
            title="Applications by Contract Type"
        )

        chart(fig)

    st.subheader("Recent Dataset Records")

    st.dataframe(
        df.head(10),
        use_container_width=True
    )


# ============================================================
# 10. CREDIT RISK ANALYSIS
# ============================================================

elif page == "Credit Risk Analysis":

    st.header("📊 Credit Risk Analysis")

    # STATUS DISTRIBUTION

    if "NAME_CONTRACT_STATUS" in df.columns:

        st.subheader("Approved vs Refused Applications")

        status_df = (
            df["NAME_CONTRACT_STATUS"]
            .fillna("Unknown")
            .value_counts()
            .reset_index()
        )

        status_df.columns = ["Status", "Applications"]

        fig = px.bar(
            status_df,
            x="Status",
            y="Applications",
            color="Status",
            text="Applications",
            title="Loan Application Status"
        )

        chart(fig)

    # CREDIT AMOUNT BY STATUS

    if available([
        "NAME_CONTRACT_STATUS",
        "AMT_CREDIT"
    ]):

        st.subheader("Credit Amount by Application Status")

        credit_df = (
            df.groupby("NAME_CONTRACT_STATUS", dropna=False)
            ["AMT_CREDIT"]
            .sum()
            .reset_index()
        )

        fig = px.bar(
            credit_df,
            x="NAME_CONTRACT_STATUS",
            y="AMT_CREDIT",
            color="NAME_CONTRACT_STATUS",
            title="Total Credit Amount by Status"
        )

        chart(fig)

    # CONTRACT TYPE

    if "NAME_CONTRACT_TYPE" in df.columns:

        st.subheader("Top 3 Contract Types")

        top_contract = (
            df["NAME_CONTRACT_TYPE"]
            .value_counts()
            .head(3)
            .reset_index()
        )

        top_contract.columns = [
            "Contract Type",
            "Applications"
        ]

        fig = px.bar(
            top_contract,
            x="Contract Type",
            y="Applications",
            color="Contract Type",
            text="Applications"
        )

        chart(fig)

    # CONTRACT TYPE VS STATUS

    if available([
        "NAME_CONTRACT_TYPE",
        "NAME_CONTRACT_STATUS"
    ]):

        st.subheader("Contract Type vs Application Status")

        fig = px.histogram(
            df,
            x="NAME_CONTRACT_TYPE",
            color="NAME_CONTRACT_STATUS",
            barmode="group",
            title="Contract Status Across Contract Types"
        )

        chart(fig)

    # SUMMARY TABLE

    if "NAME_CONTRACT_STATUS" in df.columns:

        st.subheader("Status Summary")

        summary = (
            df["NAME_CONTRACT_STATUS"]
            .value_counts(dropna=False)
            .rename_axis("Status")
            .reset_index(name="Count")
        )

        st.dataframe(
            summary,
            use_container_width=True
        )


# ============================================================
# 11. CUSTOMER DEMOGRAPHICS
# ============================================================

elif page == "Customer Demographics":

    st.header("👥 Customer Demographics")

    demographic_columns = [
        "CODE_GENDER",
        "NAME_EDUCATION_TYPE",
        "NAME_FAMILY_STATUS",
        "NAME_INCOME_TYPE",
        "OCCUPATION_TYPE",
        "CNT_CHILDREN",
        "CNT_FAM_MEMBERS",
        "DAYS_BIRTH",
        "DAYS_EMPLOYED"
    ]

    available_demo = [
        col for col in demographic_columns
        if col in df.columns
    ]

    if not available_demo:

        st.warning(
            "No demographic columns are available in your dataset."
        )

    else:

        # GENDER

        if "CODE_GENDER" in df.columns:

            st.subheader("Gender Distribution")

            gender_df = (
                df["CODE_GENDER"]
                .fillna("Unknown")
                .value_counts()
                .reset_index()
            )

            gender_df.columns = ["Gender", "Count"]

            fig = px.pie(
                gender_df,
                names="Gender",
                values="Count",
                hole=0.4
            )

            chart(fig)

        # EDUCATION

        if "NAME_EDUCATION_TYPE" in df.columns:

            st.subheader("Education Distribution")

            edu_df = (
                df["NAME_EDUCATION_TYPE"]
                .fillna("Unknown")
                .value_counts()
                .reset_index()
            )

            edu_df.columns = ["Education", "Count"]

            fig = px.bar(
                edu_df,
                x="Education",
                y="Count",
                color="Education"
            )

            chart(fig)

        # INCOME TYPE

        if "NAME_INCOME_TYPE" in df.columns:

            st.subheader("Income Type Distribution")

            income_df = (
                df["NAME_INCOME_TYPE"]
                .fillna("Unknown")
                .value_counts()
                .reset_index()
            )

            income_df.columns = ["Income Type", "Count"]

            fig = px.bar(
                income_df,
                x="Income Type",
                y="Count",
                color="Income Type"
            )

            chart(fig)

        # OCCUPATION

        if "OCCUPATION_TYPE" in df.columns:

            st.subheader("Occupation Distribution")

            occupation_df = (
                df["OCCUPATION_TYPE"]
                .fillna("Unknown")
                .value_counts()
                .head(10)
                .reset_index()
            )

            occupation_df.columns = ["Occupation", "Count"]

            fig = px.bar(
                occupation_df,
                x="Occupation",
                y="Count",
                color="Occupation",
                title="Top 10 Occupations"
            )

            chart(fig)

        # FAMILY STATUS

        if "NAME_FAMILY_STATUS" in df.columns:

            st.subheader("Family Status Distribution")

            family_df = (
                df["NAME_FAMILY_STATUS"]
                .fillna("Unknown")
                .value_counts()
                .reset_index()
            )

            family_df.columns = ["Family Status", "Count"]

            fig = px.pie(
                family_df,
                names="Family Status",
                values="Count"
            )

            chart(fig)

        # AGE DISTRIBUTION

        if "DAYS_BIRTH" in df.columns:

            st.subheader("Customer Age Distribution")

            age = df["DAYS_BIRTH"].abs() / 365.25

            fig = px.histogram(
                x=age,
                nbins=30,
                labels={"x": "Age (Years)"},
                title="Customer Age Distribution"
            )

            chart(fig)


# ============================================================
# 12. FINANCIAL INSIGHTS
# ============================================================

elif page == "Financial Insights":

    st.header("💰 Financial Insights")

    total_application = (
        df["AMT_APPLICATION"].sum()
        if "AMT_APPLICATION" in df.columns else 0
    )

    total_credit = (
        df["AMT_CREDIT"].sum()
        if "AMT_CREDIT" in df.columns else 0
    )

    avg_annuity = (
        df["AMT_ANNUITY"].mean()
        if "AMT_ANNUITY" in df.columns else 0
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        metric("Total Application Amount", money(total_application))

    with c2:
        metric("Total Credit Amount", money(total_credit))

    with c3:
        metric("Average Annuity", money(avg_annuity))

    st.divider()

    # APPLICATION VS CREDIT

    if available([
        "AMT_APPLICATION",
        "AMT_CREDIT"
    ]):

        st.subheader("Application Amount vs Credit Amount")

        fig = px.scatter(
            df,
            x="AMT_APPLICATION",
            y="AMT_CREDIT",
            opacity=0.5,
            title="Application Amount vs Credit Amount"
        )

        chart(fig)

    # ANNUITY BY CONTRACT TYPE

    if available([
        "NAME_CONTRACT_TYPE",
        "AMT_ANNUITY"
    ]):

        st.subheader("Average Annuity by Contract Type")

        annuity_df = (
            df.groupby("NAME_CONTRACT_TYPE", dropna=False)
            ["AMT_ANNUITY"]
            .mean()
            .reset_index()
        )

        fig = px.bar(
            annuity_df,
            x="NAME_CONTRACT_TYPE",
            y="AMT_ANNUITY",
            color="NAME_CONTRACT_TYPE"
        )

        chart(fig)

    # PAYMENT TYPE

    if "NAME_PAYMENT_TYPE" in df.columns:

        st.subheader("Payment Type Distribution")

        payment_df = (
            df["NAME_PAYMENT_TYPE"]
            .fillna("Unknown")
            .value_counts()
            .reset_index()
        )

        payment_df.columns = ["Payment Type", "Count"]

        fig = px.pie(
            payment_df,
            names="Payment Type",
            values="Count",
            hole=0.4
        )

        chart(fig)

    # CLIENT TYPE

    if "NAME_CLIENT_TYPE" in df.columns:

        st.subheader("Client Type Distribution")

        client_df = (
            df["NAME_CLIENT_TYPE"]
            .fillna("Unknown")
            .value_counts()
            .reset_index()
        )

        client_df.columns = ["Client Type", "Count"]

        fig = px.bar(
            client_df,
            x="Client Type",
            y="Count",
            color="Client Type"
        )

        chart(fig)

    # SELLER INDUSTRY

    if "NAME_SELLER_INDUSTRY" in df.columns:

        st.subheader("Top 5 Seller Industries")

        seller_df = (
            df["NAME_SELLER_INDUSTRY"]
            .fillna("Unknown")
            .value_counts()
            .head(5)
            .reset_index()
        )

        seller_df.columns = ["Seller Industry", "Count"]

        fig = px.bar(
            seller_df,
            x="Seller Industry",
            y="Count",
            color="Seller Industry"
        )

        chart(fig)

    # DOWN PAYMENT

    if "AMT_DOWN_PAYMENT" in df.columns:

        st.subheader("Down Payment Distribution")

        fig = px.histogram(
            df,
            x="AMT_DOWN_PAYMENT",
            nbins=30
        )

        chart(fig)

    # CREDIT AMOUNT DISTRIBUTION

    if "AMT_CREDIT" in df.columns:

        st.subheader("Credit Amount Distribution")

        fig = px.histogram(
            df,
            x="AMT_CREDIT",
            nbins=30
        )

        chart(fig)


# ============================================================
# 13. STATISTICAL ANALYSIS
# ============================================================

elif page == "Statistical Analysis":

    st.header("📈 Statistical Analysis & Correlation")

    numerical_df = df.select_dtypes(
        include=np.number
    )

    if numerical_df.empty:

        st.warning("No numerical columns available.")

    else:

        st.subheader("Descriptive Statistics")

        st.dataframe(
            numerical_df.describe().T,
            use_container_width=True
        )

        st.divider()

        # CORRELATION

        st.subheader("Correlation Analysis")

        correlation = numerical_df.corr()

        fig = px.imshow(
            correlation,
            text_auto=".2f",
            aspect="auto",
            color_continuous_scale="RdBu_r",
            title="Numerical Variable Correlation Heatmap"
        )

        chart(fig)

        # HIGHLY CORRELATED VARIABLES

        st.subheader("Strong Correlations")

        corr_pairs = (
            correlation.where(
                np.triu(
                    np.ones(correlation.shape),
                    k=1
                ).astype(bool)
            )
            .stack()
            .reset_index()
        )

        corr_pairs.columns = [
            "Variable 1",
            "Variable 2",
            "Correlation"
        ]

        corr_pairs["Absolute Correlation"] = (
            corr_pairs["Correlation"].abs()
        )

        corr_pairs = corr_pairs.sort_values(
            "Absolute Correlation",
            ascending=False
        )

        st.dataframe(
            corr_pairs.drop(
                columns="Absolute Correlation"
            ),
            use_container_width=True
        )


# ============================================================
# 14. CUSTOMER LOOKUP
# ============================================================

elif page == "Customer Lookup":

    st.header("🔍 Customer Search")

    if "SK_ID_CURR" not in df.columns:

        st.error("SK_ID_CURR column is unavailable.")

    else:

        customer_id = st.number_input(
            "Enter Customer ID",
            min_value=0,
            step=1
        )

        if st.button("Search Customer"):

            customer = df[
                df["SK_ID_CURR"] == customer_id
            ]

            if not customer.empty:

                st.success("Customer Found!")

                st.subheader("Customer Information")

                st.dataframe(
                    customer.T.rename(
                        columns={
                            customer.index[0]: "Customer Details"
                        }
                    ),
                    use_container_width=True
                )

                if "AMT_CREDIT" in customer.columns:

                    metric(
                        "Credit Amount",
                        money(customer["AMT_CREDIT"].iloc[0])
                    )

                if "AMT_APPLICATION" in customer.columns:

                    metric(
                        "Application Amount",
                        money(
                            customer["AMT_APPLICATION"].iloc[0]
                        )
                    )

                if "NAME_CONTRACT_STATUS" in customer.columns:

                    st.info(
                        "Contract Status: "
                        + str(
                            customer["NAME_CONTRACT_STATUS"].iloc[0]
                        )
                    )

            else:

                st.warning("Customer ID not found.")


# ============================================================
# 15. SQL DATA EXPLORER
# ============================================================

elif page == "SQL Data Explorer":

    st.header("🗄️ SQL Data Explorer")

    st.write("Explore and filter your MySQL loan_data table.")

    filtered_df = df.copy()

    # CONTRACT TYPE

    if "NAME_CONTRACT_TYPE" in filtered_df.columns:

        options = sorted(
            filtered_df["NAME_CONTRACT_TYPE"]
            .dropna()
            .unique()
            .tolist()
        )

        selected = st.multiselect(
            "Contract Type",
            options,
            default=options
        )

        filtered_df = filtered_df[
            filtered_df["NAME_CONTRACT_TYPE"].isin(selected)
        ]

    # CONTRACT STATUS

    if "NAME_CONTRACT_STATUS" in filtered_df.columns:

        options = sorted(
            filtered_df["NAME_CONTRACT_STATUS"]
            .dropna()
            .unique()
            .tolist()
        )

        selected = st.multiselect(
            "Contract Status",
            options,
            default=options
        )

        filtered_df = filtered_df[
            filtered_df["NAME_CONTRACT_STATUS"].isin(selected)
        ]

    # CREDIT RANGE

    if "AMT_CREDIT" in filtered_df.columns:

        valid_credit = filtered_df["AMT_CREDIT"].dropna()

        if not valid_credit.empty:

            min_credit = float(valid_credit.min())
            max_credit = float(valid_credit.max())

            if min_credit < max_credit:

                credit_range = st.slider(
                    "Credit Amount Range",
                    min_value=min_credit,
                    max_value=max_credit,
                    value=(min_credit, max_credit)
                )

                filtered_df = filtered_df[
                    filtered_df["AMT_CREDIT"].between(
                        credit_range[0],
                        credit_range[1]
                    )
                ]

    # CUSTOMER ID SEARCH

    if "SK_ID_CURR" in filtered_df.columns:

        search_id = st.text_input(
            "Search Customer ID (optional)"
        )

        if search_id.strip():

            if search_id.strip().isdigit():

                filtered_df = filtered_df[
                    filtered_df["SK_ID_CURR"] ==
                    int(search_id.strip())
                ]

            else:

                st.warning("Enter a valid numeric Customer ID.")

    st.divider()

    st.subheader("Filtered Dataset")

    metric(
        "Filtered Records",
        f"{len(filtered_df):,}"
    )

    st.dataframe(
        filtered_df,
        use_container_width=True,
        height=450
    )

    # DOWNLOAD

    csv = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download Filtered CSV",
        data=csv,
        file_name="credit_risk_filtered_data.csv",
        mime="text/csv"
    )

    # DATABASE INFORMATION

    st.divider()

    st.subheader("Database Information")

    c1, c2, c3 = st.columns(3)

    with c1:
        metric("Total Records", f"{len(df):,}")

    with c2:
        metric("Total Columns", f"{len(df.columns):,}")

    with c3:
        metric("Filtered Records", f"{len(filtered_df):,}")

    with st.expander("View Dataset Columns"):

        st.write(df.columns.tolist())


# ============================================================
# 16. FOOTER
# ============================================================

st.divider()

st.markdown(
    """
    <center>
    <p style='color:gray;'>
    Credit Risk Analysis Dashboard
    <br>
    Developed using Python, Pandas, MySQL,
    SQLAlchemy, Streamlit and Plotly
    </p>
    </center>
    """,
    unsafe_allow_html=True
)

