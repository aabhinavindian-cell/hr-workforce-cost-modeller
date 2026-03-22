import streamlit as st
import pandas as pd
import plotly.express as px

# ── Page config ───────────────────────────────────────────────
st.set_page_config(
    page_title="Workforce Cost Modeller",
    page_icon="💼",
    layout="wide"
)

# ── Title ─────────────────────────────────────────────────────
st.title("💼 Workforce Cost Modeller")
st.markdown("Model your total workforce cost across departments and scenarios.")
st.divider()

# ── Sidebar: Cost Assumptions ─────────────────────────────────
st.sidebar.header("⚙️ Cost Assumptions")

benefits_pct = st.sidebar.slider(
    "Benefits & Allowances (% of base salary)",
    min_value=0, max_value=50, value=20, step=1
)

bonus_pct = st.sidebar.slider(
    "Bonus & Incentives (% of base salary)",
    min_value=0, max_value=50, value=10, step=1
)

st.sidebar.divider()
st.sidebar.markdown(f"**Total on-cost loading: {benefits_pct + bonus_pct}%**")

# ── Main: Data Input ───────────────────────────────────────────
st.subheader("📂 Step 1: Load Headcount Data")

input_method = st.radio(
    "How would you like to input data?",
    ["Upload a CSV file", "Enter data manually"],
    horizontal=True
)

df = None

# Option A: CSV Upload
if input_method == "Upload a CSV file":
    uploaded_file = st.file_uploader(
        "Upload your headcount CSV",
        type=["csv"],
        help="File must contain: employee_id, department, grade, base_salary"
    )
    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        st.success(f"✅ Loaded {len(df)} employee records.")
        st.dataframe(df.head(10), use_container_width=True)

# Option B: Manual Entry
else:
    st.markdown("Enter headcount data below. Add one row per employee group.")
    manual_data = st.data_editor(
        pd.DataFrame({
            "department": ["Finance", "HR"],
            "grade":      ["Manager", "Analyst"],
            "headcount":  [5, 8],
            "avg_salary": [95000, 50000]
        }),
        column_config={
            "department": st.column_config.SelectboxColumn(
                "Department",
                options=[
                    "Finance", "HR", "Operations",
                    "Technology", "Sales", "Legal", "Risk"
                ],
                required=True
            ),
            "grade": st.column_config.SelectboxColumn(
                "Grade",
                options=[
                    "Analyst", "Senior Analyst", "Manager",
                    "Senior Manager", "Director"
                ],
                required=True
            ),
            "headcount": st.column_config.NumberColumn(
                "Headcount", min_value=1, step=1, required=True
            ),
            "avg_salary": st.column_config.NumberColumn(
                "Avg Salary (AED)", min_value=0, step=1000, required=True
            ),
        },
        num_rows="dynamic",
        use_container_width=True
    )
    if manual_data is not None and len(manual_data) > 0:
        rows = []
        for _, row in manual_data.iterrows():
            for i in range(int(row["headcount"])):
                rows.append({
                    "employee_id": f"MANUAL_{len(rows)+1:04d}",
                    "department":  row["department"],
                    "grade":       row["grade"],
                    "base_salary": row["avg_salary"]
                })
        df = pd.DataFrame(rows)
        st.success(f"✅ {len(df)} employee records ready from manual entry.")

# ── Everything below only runs when data is loaded ─────────────
if df is not None:

    # ── Data Summary ───────────────────────────────────────────
    st.divider()
    st.subheader("📊 Step 2: Data Summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Employees", len(df))
    col2.metric("Departments", df["department"].nunique())
    col3.metric("Grades", df["grade"].nunique())

    # ── Cost Calculation ───────────────────────────────────────
    st.divider()
    st.subheader("💰 Step 3: Workforce Cost Breakdown")

    df["benefits_cost"] = df["base_salary"] * (benefits_pct / 100)
    df["bonus_cost"]    = df["base_salary"] * (bonus_pct / 100)
    df["total_cost"]    = df["base_salary"] + df["benefits_cost"] + df["bonus_cost"]

    dept_summary = df.groupby("department").agg(
        headcount      =("employee_id", "count"),
        total_base     =("base_salary", "sum"),
        total_benefits =("benefits_cost", "sum"),
        total_bonus    =("bonus_cost", "sum"),
        total_cost     =("total_cost", "sum")
    ).reset_index()

    dept_summary["avg_cost_per_head"] = (
        dept_summary["total_cost"] / dept_summary["headcount"]
    ).round(0)

    display_df = dept_summary.rename(columns={
        "department":       "Department",
        "headcount":        "Headcount",
        "total_base":       "Base Salary (AED)",
        "total_benefits":   "Benefits (AED)",
        "total_bonus":      "Bonus (AED)",
        "total_cost":       "Total Cost (AED)",
        "avg_cost_per_head":"Avg Cost/Head (AED)"
    })

    for col in ["Base Salary (AED)", "Benefits (AED)", "Bonus (AED)",
                "Total Cost (AED)", "Avg Cost/Head (AED)"]:
        display_df[col] = display_df[col].apply(lambda x: f"{x:,.0f}")

    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # ── Org-Wide Totals ────────────────────────────────────────
    st.divider()
    st.subheader("🏢 Organisation-Wide Totals")
    t1, t2, t3, t4 = st.columns(4)
    t1.metric("Total Headcount",      f"{len(df):,}")
    t2.metric("Total Base Payroll",   f"AED {df['base_salary'].sum():,.0f}")
    t3.metric("Total Benefits",       f"AED {df['benefits_cost'].sum():,.0f}")
    t4.metric("Total Workforce Cost", f"AED {df['total_cost'].sum():,.0f}")

    # ── Scenario Comparison ────────────────────────────────────
    st.divider()
    st.subheader("🔀 Step 4: Scenario Comparison")
    st.markdown("Adjust the scenario assumptions below to model cost impact.")

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.markdown("**📌 Scenario 1: Hiring Freeze**")
        freeze_attrition = st.slider("Expected attrition (%)", 0, 30, 10, key="freeze")
    with col_b:
        st.markdown("**📈 Scenario 2: Growth**")
        growth_pct = st.slider("Headcount growth (%)", 0, 50, 10, key="growth")
    with col_c:
        st.markdown("**✂️ Scenario 3: Restructuring**")
        reduction_pct = st.slider("Headcount reduction (%)", 0, 50, 15, key="reduct")

    base_cost        = df["total_cost"].sum()
    freeze_cost      = base_cost * (1 - freeze_attrition / 100)
    growth_cost      = base_cost * (1 + growth_pct / 100)
    restructure_cost = base_cost * (1 - reduction_pct / 100)

    scenario_df = pd.DataFrame({
        "Scenario":         ["Current State", "Hiring Freeze", "Growth", "Restructuring"],
        "Headcount":        [
            len(df),
            round(len(df) * (1 - freeze_attrition / 100)),
            round(len(df) * (1 + growth_pct / 100)),
            round(len(df) * (1 - reduction_pct / 100))
        ],
        "Total Cost (AED)": [base_cost, freeze_cost, growth_cost, restructure_cost],
        "vs Current (AED)": [0,
            freeze_cost - base_cost,
            growth_cost - base_cost,
            restructure_cost - base_cost
        ]
    })

    scenario_df["Total Cost (AED)"] = scenario_df["Total Cost (AED)"].apply(
        lambda x: f"AED {x:,.0f}"
    )
    scenario_df["vs Current (AED)"] = scenario_df["vs Current (AED)"].apply(
        lambda x: f"+AED {x:,.0f}" if x > 0 else f"AED {x:,.0f}"
    )

    st.dataframe(scenario_df, use_container_width=True, hide_index=True)

    # ── Visualisations ─────────────────────────────────────────
    st.divider()
    st.subheader("📈 Visualisations")

    tab1, tab2, tab3 = st.tabs(["Cost by Department", "Cost Mix", "Scenario Comparison"])

    with tab1:
        fig1 = px.bar(
            dept_summary,
            x="department",
            y="total_cost",
            color="department",
            title="Total Workforce Cost by Department",
            labels={"total_cost": "Total Cost (AED)", "department": "Department"},
            text_auto=".2s"
        )
        fig1.update_layout(showlegend=False)
        st.plotly_chart(fig1, use_container_width=True)

    with tab2:
        cost_mix = pd.DataFrame({
            "Component": ["Base Salary", "Benefits", "Bonus"],
            "Amount":    [
                df["base_salary"].sum(),
                df["benefits_cost"].sum(),
                df["bonus_cost"].sum()
            ]
        })
        fig2 = px.pie(
            cost_mix,
            names="Component",
            values="Amount",
            title="Organisation Cost Mix",
            hole=0.4
        )
        st.plotly_chart(fig2, use_container_width=True)

    with tab3:
        scenario_chart = pd.DataFrame({
            "Scenario":   ["Current State", "Hiring Freeze", "Growth", "Restructuring"],
            "Total Cost": [base_cost, freeze_cost, growth_cost, restructure_cost]
        })
        fig3 = px.bar(
            scenario_chart,
            x="Scenario",
            y="Total Cost",
            color="Scenario",
            title="Cost Comparison Across Scenarios",
            labels={"Total Cost": "Total Cost (AED)"},
            text_auto=".2s"
        )
        fig3.update_layout(showlegend=False)
        st.plotly_chart(fig3, use_container_width=True)