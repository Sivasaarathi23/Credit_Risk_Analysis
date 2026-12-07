
# ============================================================
# CREDIT RISK ANALYSIS DASHBOARD
# Python | Pandas | MySQL | SQLAlchemy | Streamlit | Plotly
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from sqlalchemy import create_engine, URL, text
from sqlalchemy.exc import SQLAlchemyError


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Credit Risk Analysis Dashboard",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)



# ============================================================
# 2. CUSTOM DESIGN
# ============================================================

st.markdown("""
<style>

/* Main Application Background */
.stApp {
    background-color: #F5F7FB;
    color: #172554;
}

/* Main Container Spacing */
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

/* Headings */
h1, h2, h3, h4 {
    color: #172554 !important;
    font-weight: 700 !important;
}

/* Paragraphs, Labels and Lists */
p, label, li {
    color: #334155 !important;
}

/* Metric Cards */
[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCE3EF;
    padding: 20px;
    border-radius: 12px;
}

/* Metric Labels */
[data-testid="stMetricLabel"] {
    color: #475569 !important;
}

/* Metric Values */
[data-testid="stMetricValue"] {
    color: #1D4ED8 !important;
    font-weight: 700 !important;
}

/* Sidebar Background */
[data-testid="stSidebar"] {
    background-color: #EAF0F8 !important;
}

/* Text Input */
.stTextInput input {
    color: #172554 !important;
    background-color: #FFFFFF !important;
}

/* Buttons */
.stButton button {
    background-color: #2563EB !important;
    color: #FFFFFF !important;
    border-radius: 8px;
    border: none;
    font-weight: 600;
}

/* =========================================
   SUCCESS ALERT - MYSQL / DATABASE CONNECTED
   ========================================= */

/* Success Message Background */
[data-testid="stAlert"] {
    background-color: #E8F5E9 !important;
    border: 2px solid #2E7D32 !important;
    border-radius: 12px !important;
    padding: 15px !important;
}

/* Success Message Text */
[data-testid="stAlert"] p,
[data-testid="stAlert"] div,
[data-testid="stAlert"] span {
    color: #14532D !important;
    font-weight: 600 !important;
}

/* Success Message Icon */
[data-testid="stAlert"] svg {
    color: #15803D !important;
    fill: none !important;
}

/* Prevent dark backgrounds inside success alert */
[data-testid="stAlert"] > div {
    background-color: transparent !important;
}

</style>
""", unsafe_allow_html=True)



# ============================================================
# 3. MYSQL DATABASE CONNECTION
# ============================================================

st.sidebar.title("🔐 Database Connection")

mysql_password = st.sidebar.text_input(
    "Enter MySQL Root Password",
    type="password",
    placeholder="Enter your MySQL password"
)

if not mysql_password:
    st.info("Please enter your MySQL password in the sidebar.")
    st.stop()


@st.cache_resource
def get_engine(password):

    url = URL.create(
        drivername="mysql+pymysql",
        username="root",
        password=password,
        host="localhost",
        port=3306,
        database="credit_risk"
    )

    return create_engine(
        url,
        pool_pre_ping=True,
        pool_recycle=3600
    )


try:

    engine = get_engine(mysql_password)

    with engine.connect() as connection:

        db_name = connection.execute(
            text("SELECT DATABASE()")
        ).scalar()

        connection.execute(text("SELECT 1"))

    st.sidebar.success("MySQL Connected Successfully!")

    st.sidebar.write("Database:", db_name)
    st.sidebar.write("Table: loan_data")

except SQLAlchemyError as error:

    st.error("MySQL Database Connection Failed.")

    st.error(
        "Check your MySQL username, password, "
        "database and MySQL server."
    )

    st.exception(error)
    st.stop()


# ============================================================
# 4. FETCH CLEANED DATA FROM MYSQL
# ============================================================

@st.cache_data(ttl=300)
def load_data(password):

    db_engine = get_engine(password)

    with db_engine.connect() as connection:

        df = pd.read_sql(
            text("SELECT * FROM loan_data"),
            connection
        )

    if df.empty:
        raise ValueError(
            "The loan_data table contains no records."
        )

    return df


# ============================================================
# 5. LOAD DATA
# ============================================================

st.title("💳 CREDIT RISK ANALYSIS DASHBOARD")

st.markdown(
    "### Interactive Loan Application and Customer Risk Analysis"
)

try:

    df = load_data(mysql_password)

except Exception as error:

    st.error("Database connection or data loading failed.")
    st.exception(error)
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
    "AMT_GOODS_PRICE",
    "DAYS_DECISION",
    "DAYS_TERMINATION",
    "CNT_PAYMENT",
    "DAYS_BIRTH",
    "DAYS_EMPLOYED",
    "CNT_CHILDREN",
    "CNT_FAM_MEMBERS"
]

for col in numeric_columns:

    if col in df.columns:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )



# ============================================================
# 7. HELPER FUNCTIONS
# ============================================================

def money(value):

    if pd.isna(value):
        return "N/A"

    return f"{value:,.2f}"


def available(columns):

    return all(
        col in df.columns
        for col in columns
    )


def chart(fig):

    st.plotly_chart(
        fig,
        use_container_width=True
    )


def metric(label, value):

    st.metric(label, value)


# ============================================================
# 8. SIDEBAR NAVIGATION
# ============================================================

st.sidebar.divider()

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
        "SQL Data Explorer",
        "SQL Queries & Answers"
    ]
)

st.sidebar.divider()

st.sidebar.success("Database Connected")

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

        status = (
            df["NAME_CONTRACT_STATUS"]
            .astype(str)
            .str.strip()
            .str.upper()
        )

        approved = status.eq("APPROVED").sum()
        refused = status.eq("REFUSED").sum()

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
            title="Application Status Distribution"
        )

        chart(fig)

    if "NAME_CONTRACT_TYPE" in df.columns:

        st.subheader("Contract Type Distribution")

        contract_df = (
            df["NAME_CONTRACT_TYPE"]
            .fillna("Unknown")
            .value_counts()
            .reset_index()
        )

        contract_df.columns = [
            "Contract Type",
            "Count"
        ]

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

    if "NAME_CONTRACT_STATUS" in df.columns:

        st.subheader("Approved vs Refused Applications")

        status_df = (
            df["NAME_CONTRACT_STATUS"]
            .fillna("Unknown")
            .value_counts()
            .reset_index()
        )

        status_df.columns = [
            "Status",
            "Applications"
        ]

        fig = px.bar(
            status_df,
            x="Status",
            y="Applications",
            color="Status",
            text="Applications",
            title="Loan Application Status"
        )

        chart(fig)

    if available([
        "NAME_CONTRACT_STATUS",
        "AMT_CREDIT"
    ]):

        st.subheader("Credit Amount by Application Status")

        credit_df = (
            df.groupby(
                "NAME_CONTRACT_STATUS",
                dropna=False
            )["AMT_CREDIT"]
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

    st.markdown(
        "Explore customer characteristics and available "
        "loan application information."
    )

    # Identify available database columns
    column_lookup = {
        str(col).strip().upper(): col
        for col in df.columns
    }

    def get_col(name):
        return column_lookup.get(name.upper())

    # ========================================================
    # 1. GENDER DISTRIBUTION
    # ========================================================

    gender_col = get_col("CODE_GENDER")

    if gender_col:

        st.subheader("Gender Distribution")

        gender_df = (
            df[gender_col]
            .fillna("Unknown")
            .value_counts()
            .reset_index()
        )

        gender_df.columns = ["Gender", "Count"]

        fig = px.pie(
            gender_df,
            names="Gender",
            values="Count",
            hole=0.4,
            title="Customer Gender Distribution"
        )

        chart(fig)

    # ========================================================
    # 2. EDUCATION DISTRIBUTION
    # ========================================================

    education_col = get_col("NAME_EDUCATION_TYPE")

    if education_col:

        st.subheader("Education Distribution")

        edu_df = (
            df[education_col]
            .fillna("Unknown")
            .value_counts()
            .reset_index()
        )

        edu_df.columns = ["Education", "Count"]

        fig = px.bar(
            edu_df,
            x="Education",
            y="Count",
            color="Education",
            title="Customer Education Distribution"
        )

        chart(fig)

    # ========================================================
    # 3. INCOME TYPE DISTRIBUTION
    # ========================================================

    income_col = get_col("NAME_INCOME_TYPE")

    if income_col:

        st.subheader("Income Type Distribution")

        income_df = (
            df[income_col]
            .fillna("Unknown")
            .value_counts()
            .reset_index()
        )

        income_df.columns = ["Income Type", "Count"]

        fig = px.bar(
            income_df,
            x="Income Type",
            y="Count",
            color="Income Type",
            title="Customer Income Type Distribution"
        )

        chart(fig)

    # ========================================================
    # 4. OCCUPATION DISTRIBUTION
    # ========================================================

    occupation_col = get_col("OCCUPATION_TYPE")

    if occupation_col:

        st.subheader("Occupation Distribution")

        occupation_df = (
            df[occupation_col]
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

    # ========================================================
    # 5. FAMILY STATUS DISTRIBUTION
    # ========================================================

    family_col = get_col("NAME_FAMILY_STATUS")

    if family_col:

        st.subheader("Family Status Distribution")

        family_df = (
            df[family_col]
            .fillna("Unknown")
            .value_counts()
            .reset_index()
        )

        family_df.columns = ["Family Status", "Count"]

        fig = px.pie(
            family_df,
            names="Family Status",
            values="Count",
            title="Customer Family Status Distribution"
        )

        chart(fig)

    # ========================================================
    # 6. CUSTOMER AGE DISTRIBUTION
    # ========================================================

    birth_col = get_col("DAYS_BIRTH")

    if birth_col:

        st.subheader("Customer Age Distribution")

        age = (
            pd.to_numeric(
                df[birth_col],
                errors="coerce"
            ).abs() / 365.25
        ).dropna()

        if not age.empty:

            fig = px.histogram(
                x=age,
                nbins=30,
                labels={"x": "Age (Years)"},
                title="Customer Age Distribution"
            )

            chart(fig)

    # ========================================================
    # 7. FALLBACK ANALYSIS
    # ========================================================

    demographic_columns = [
        "CODE_GENDER",
        "NAME_EDUCATION_TYPE",
        "NAME_INCOME_TYPE",
        "OCCUPATION_TYPE",
        "NAME_FAMILY_STATUS",
        "DAYS_BIRTH"
    ]

    available_demographics = [
        col for col in demographic_columns
        if get_col(col) is not None
    ]

    if not available_demographics:

        # Categorical variable distributions

        categorical_columns = [
            "NAME_CONTRACT_TYPE",
            "NAME_CONTRACT_STATUS",
            "NAME_CLIENT_TYPE",
            "NAME_PAYMENT_TYPE",
            "NAME_PORTFOLIO",
            "NAME_PRODUCT_TYPE",
            "NAME_SELLER_INDUSTRY",
            "CHANNEL_TYPE"
        ]

        for column in categorical_columns:

            actual_col = get_col(column)

            if actual_col is not None:

                st.subheader(
                    f"{column} Distribution"
                )

                temp_df = (
                    df[actual_col]
                    .fillna("Unknown")
                    .value_counts()
                    .head(15)
                    .reset_index()
                )

                temp_df.columns = [
                    "Category",
                    "Count"
                ]

                fig = px.bar(
                    temp_df,
                    x="Category",
                    y="Count",
                    color="Category",
                    title=f"{column} Distribution"
                )

                chart(fig)

        # Numerical variable distributions

        numerical_columns = [
            "AMT_APPLICATION",
            "AMT_CREDIT",
            "AMT_ANNUITY",
            "AMT_DOWN_PAYMENT",
            "AMT_GOODS_PRICE",
            "CNT_PAYMENT"
        ]

        for column in numerical_columns:

            actual_col = get_col(column)

            if actual_col is not None:

                values = pd.to_numeric(
                    df[actual_col],
                    errors="coerce"
                ).dropna()

                if not values.empty:

                    st.subheader(
                        f"{column} Distribution"
                    )

                    fig = px.histogram(
                        x=values,
                        nbins=30,
                        title=f"{column} Distribution",
                        labels={
                            "x": column,
                            "y": "Number of Applications"
                        }
                    )

                    chart(fig)

    # ========================================================
    # 8. DATABASE COLUMN INFORMATION
    # ========================================================

    with st.expander("View Database Columns"):

        st.write("Available MySQL Columns:")

        st.write(df.columns.tolist())

        st.write("Demographic Columns Found:")

        st.write(available_demographics)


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

    if available([
        "NAME_CONTRACT_TYPE",
        "AMT_ANNUITY"
    ]):

        st.subheader("Average Annuity by Contract Type")

        annuity_df = (
            df.groupby(
                "NAME_CONTRACT_TYPE",
                dropna=False
            )["AMT_ANNUITY"]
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

    if "NAME_SELLER_INDUSTRY" in df.columns:

        st.subheader("Top 5 Seller Industries")

        if "AMT_CREDIT" in df.columns:

            seller_df = (
                df.groupby(
                    "NAME_SELLER_INDUSTRY",
                    dropna=False
                )["AMT_CREDIT"]
                .sum()
                .sort_values(ascending=False)
                .head(5)
                .reset_index()
            )

            fig = px.bar(
                seller_df,
                x="NAME_SELLER_INDUSTRY",
                y="AMT_CREDIT",
                color="NAME_SELLER_INDUSTRY",
                title="Top 5 Seller Industries by Total Credit"
            )

            chart(fig)

    if "AMT_DOWN_PAYMENT" in df.columns:

        st.subheader("Down Payment Distribution")

        fig = px.histogram(
            df,
            x="AMT_DOWN_PAYMENT",
            nbins=30
        )

        chart(fig)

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

    st.write(
        "Explore and filter your MySQL loan_data table."
    )

    filtered_df = df.copy()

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

    if "SK_ID_CURR" in filtered_df.columns:

        search_id = st.text_input(
            "Search Customer ID (optional)"
        )

        if search_id.strip():

            if search_id.strip().isdigit():

                filtered_df = filtered_df[
                    filtered_df["SK_ID_CURR"]
                    == int(search_id.strip())
                ]

            else:

                st.warning(
                    "Enter a valid numeric Customer ID."
                )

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

    csv = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download Filtered CSV",
        data=csv,
        file_name="credit_risk_filtered_data.csv",
        mime="text/csv"
    )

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
# 16. SQL QUERIES & ANSWERS
# ============================================================

elif page == "SQL Queries & Answers":

    st.header("🧮 SQL Queries & Answers")

    st.write(
        "Execute your 20 SQL questions directly against "
        "the MySQL credit_risk.loan_data table."
    )

    questions = [

        ("Basic Queries", [

            (
                1,
                "Retrieve all records from the loan_data table.",
                "SELECT * FROM loan_data;"
            ),

            (
                2,
                "Display loan applications with contract type and status.",
                """SELECT SK_ID_CURR, NAME_CONTRACT_TYPE,
NAME_CONTRACT_STATUS
FROM loan_data;"""
            ),

            (
                3,
                "Retrieve applications where contract status is Approved.",
                """SELECT *
FROM loan_data
WHERE UPPER(TRIM(NAME_CONTRACT_STATUS)) = 'APPROVED';"""
            ),

            (
                4,
                "Retrieve applications where contract status is Refused.",
                """SELECT *
FROM loan_data
WHERE UPPER(TRIM(NAME_CONTRACT_STATUS)) = 'REFUSED';"""
            ),

            (
                5,
                "Retrieve applications belonging to Repeater client type.",
                """SELECT *
FROM loan_data
WHERE UPPER(TRIM(NAME_CLIENT_TYPE)) = 'REPEATER';"""
            )

        ]),

        ("Aggregation Queries", [

            (
                6,
                "Calculate the total number of loan applications.",
                """SELECT COUNT(*) AS total_loan_applications
FROM loan_data;"""
            ),

            (
                7,
                "Calculate total credit amount.",
                """SELECT SUM(AMT_CREDIT) AS total_credit_amount
FROM loan_data;"""
            ),

            (
                8,
                "Calculate average loan application amount.",
                """SELECT AVG(AMT_APPLICATION) AS average_application_amount
FROM loan_data;"""
            ),

            (
                9,
                "Count applications for each contract status.",
                """SELECT NAME_CONTRACT_STATUS,
COUNT(*) AS application_count
FROM loan_data
GROUP BY NAME_CONTRACT_STATUS
ORDER BY application_count DESC;"""
            ),

            (
                10,
                "Calculate average annuity for each contract type.",
                """SELECT NAME_CONTRACT_TYPE,
ROUND(AVG(AMT_ANNUITY), 2) AS average_annuity
FROM loan_data
GROUP BY NAME_CONTRACT_TYPE
ORDER BY average_annuity DESC;"""
            ),

            (
                11,
                "Retrieve applications with credit above 500,000.",
                """SELECT *
FROM loan_data
WHERE AMT_CREDIT > 500000;"""
            ),

            (
                12,
                "Find applications with down payment above 50,000.",
                """SELECT *
FROM loan_data
WHERE AMT_DOWN_PAYMENT > 50000;"""
            ),

            (
                13,
                "Count applications for each client type.",
                """SELECT NAME_CLIENT_TYPE,
COUNT(*) AS application_count
FROM loan_data
GROUP BY NAME_CLIENT_TYPE
ORDER BY application_count DESC;"""
            ),

            (
                14,
                "Calculate average credit by contract status.",
                """SELECT NAME_CONTRACT_STATUS,
ROUND(AVG(AMT_CREDIT), 2) AS average_credit_amount
FROM loan_data
GROUP BY NAME_CONTRACT_STATUS
ORDER BY average_credit_amount DESC;"""
            ),

            (
                15,
                "Find the top 5 product combinations by application count.",
                None
            )

        ]),

        ("Financial Tracking Queries", [

            (
                16,
                "Calculate total credit for Approved and Refused applications.",
                """SELECT
    SUM(CASE
        WHEN UPPER(TRIM(NAME_CONTRACT_STATUS)) = 'APPROVED'
        THEN AMT_CREDIT ELSE 0
    END) AS approved_total_credit,

    SUM(CASE
        WHEN UPPER(TRIM(NAME_CONTRACT_STATUS)) = 'REFUSED'
        THEN AMT_CREDIT ELSE 0
    END) AS refused_total_credit

FROM loan_data;"""
            ),

            (
                17,
                "Find top 3 contract types by average credit.",
                """SELECT NAME_CONTRACT_TYPE,
ROUND(AVG(AMT_CREDIT), 2) AS average_credit_amount
FROM loan_data
GROUP BY NAME_CONTRACT_TYPE
ORDER BY average_credit_amount DESC
LIMIT 3;"""
            ),

            (
                18,
                "Calculate total applications by payment type.",
                """SELECT NAME_PAYMENT_TYPE,
COUNT(*) AS total_applications
FROM loan_data
GROUP BY NAME_PAYMENT_TYPE
ORDER BY total_applications DESC;"""
            ),

            (
                19,
                "Find top 5 seller industries by total credit.",
                """SELECT NAME_SELLER_INDUSTRY,
SUM(AMT_CREDIT) AS total_credit_amount
FROM loan_data
GROUP BY NAME_SELLER_INDUSTRY
ORDER BY total_credit_amount DESC
LIMIT 5;"""
            ),

            (
                20,
                "Calculate approval percentage by contract type.",
                """SELECT
    NAME_CONTRACT_TYPE,
    COUNT(*) AS total_applications,

    SUM(CASE
        WHEN UPPER(TRIM(NAME_CONTRACT_STATUS)) = 'APPROVED'
        THEN 1 ELSE 0
    END) AS approved_applications,

    ROUND(
        100.0 * SUM(CASE
            WHEN UPPER(TRIM(NAME_CONTRACT_STATUS)) = 'APPROVED'
            THEN 1 ELSE 0
        END) / NULLIF(COUNT(*), 0),
        2
    ) AS approval_percentage

FROM loan_data
GROUP BY NAME_CONTRACT_TYPE
ORDER BY approval_percentage DESC;"""
            )

        ])

    ]

    # SQL SUMMARY

    q1, q2, q3 = st.columns(3)

    q1.metric("SQL Questions", "20")
    q2.metric("Categories", str(len(questions)))
    q3.metric("Source", "MySQL - loan_data")

    st.info(
        "Choose a question and click its Run Query button."
    )

    # DYNAMIC QUESTION 15 COLUMN DETECTION

    product_column_pairs = [

        ("PRODUCT_COMBINATION",),

        ("NAME_GOODS_CATEGORY", "NAME_PRODUCT_TYPE"),

        ("NAME_GOODS_CATEGORY", "NAME_PORTFOLIO"),

        ("NAME_PRODUCT_TYPE", "NAME_PORTFOLIO")

    ]

    selected_product_columns = next(
        (
            pair
            for pair in product_column_pairs
            if all(col in df.columns for col in pair)
        ),
        None
    )

    # DISPLAY QUESTIONS

    for category, category_questions in questions:

        st.subheader(category)

        for number, question, sql_query in category_questions:

            with st.expander(
                f"Question {number}: {question}",
                expanded=False
            ):

                actual_sql = sql_query

                if number == 15:

                    if selected_product_columns:

                        columns_sql = ", ".join(
                            f"`{col}`"
                            for col in selected_product_columns
                        )

                        actual_sql = f"""
SELECT {columns_sql},
COUNT(*) AS application_count
FROM loan_data
GROUP BY {columns_sql}
ORDER BY application_count DESC
LIMIT 5;
"""

                        st.caption(
                            "Using columns: "
                            + ", ".join(selected_product_columns)
                        )

                    else:

                        st.warning(
                            "No supported product combination column "
                            "was found in the dataset."
                        )

                if actual_sql is None:
                    continue

                st.markdown("**SQL Query**")

                st.code(
                    actual_sql,
                    language="sql"
                )

                run_query = st.button(
                    f"▶ Run Query {number}",
                    key=f"run_sql_query_{number}"
                )

                if run_query:

                    try:

                        with st.spinner(
                            f"Executing SQL Query {number}..."
                        ):

                            with engine.connect() as connection:

                                result_df = pd.read_sql(
                                    text(actual_sql),
                                    connection
                                )

                        st.success(
                            f"Query {number} executed successfully. "
                            f"{len(result_df):,} row(s) returned."
                        )

                        st.markdown("**Query Result**")

                        st.dataframe(
                            result_df,
                            use_container_width=True,
                            hide_index=True,
                            height=420
                        )

                        result_csv = (
                            result_df.to_csv(index=False)
                            .encode("utf-8")
                        )

                        st.download_button(
                            label=f"⬇️ Download Query {number} Results",
                            data=result_csv,
                            file_name=(
                                f"credit_risk_query_{number}_results.csv"
                            ),
                            mime="text/csv",
                            key=f"download_sql_query_{number}"
                        )

                    except Exception as error:

                        st.error(
                            f"Query {number} could not be executed."
                        )

                        st.exception(error)

                st.divider()


# ============================================================
# 17. FOOTER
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
