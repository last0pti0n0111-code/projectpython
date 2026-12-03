
import streamlit as st
import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize

st.set_page_config(page_title="Mathematical Analysis for Finance", page_icon="📊", layout="wide")

st.markdown("""
<style>
    .main {background: #f7f9fc;}
    .block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1200px;}
    .hero {padding: 2rem; border-radius: 18px; background: linear-gradient(120deg,#102a43,#236477); color: white;}
    .hero h1 {color: white; font-size: 2.25rem; margin-bottom: .35rem;}
    .hero p {color: #e5f3f7; font-size: 1.05rem;}
    .small-note {color: #607080; font-size: .9rem;}
    div[data-testid="stMetric"] {background: white; border: 1px solid #e5eaf0; padding: 14px; border-radius: 12px;}
</style>
""", unsafe_allow_html=True)

def money(x, symbol):
    return f"{symbol}{x:,.2f}"

def npv(rate, cashflows):
    return sum(cf / ((1 + rate) ** t) for t, cf in enumerate(cashflows))

def calculate_irr(cashflows):
    # Search a broad range for a sign change, then solve the NPV equation.
    grid = np.linspace(-0.95, 5.0, 3000)
    vals = [npv(r, cashflows) for r in grid]
    for i in range(len(grid)-1):
        if vals[i] == 0:
            return grid[i]
        if vals[i] * vals[i+1] < 0:
            return brentq(lambda r: npv(r, cashflows), grid[i], grid[i+1])
    return None

def amortization(principal, annual_rate, months):
    monthly_rate = annual_rate / 12
    if monthly_rate == 0:
        payment = principal / months
    else:
        payment = principal * monthly_rate / (1 - (1 + monthly_rate) ** (-months))
    balance = principal
    rows = []
    for month in range(1, months + 1):
        interest = balance * monthly_rate
        principal_paid = min(payment - interest, balance)
        balance = max(0, balance - principal_paid)
        rows.append([month, payment, interest, principal_paid, balance])
    return payment, pd.DataFrame(rows, columns=["Month", "Payment", "Interest", "Principal repaid", "Remaining balance"])

def bond_price(face, coupon_rate, ytm, years, frequency):
    periods = int(round(years * frequency))
    coupon = face * coupon_rate / frequency
    rate = ytm / frequency
    return sum(coupon / (1 + rate)**t for t in range(1, periods+1)) + face / (1 + rate)**periods

def bond_duration(face, coupon_rate, ytm, years, frequency):
    periods = int(round(years * frequency))
    coupon = face * coupon_rate / frequency
    rate = ytm / frequency
    price = bond_price(face, coupon_rate, ytm, years, frequency)
    weighted = 0
    for t in range(1, periods+1):
        cf = coupon + (face if t == periods else 0)
        weighted += (t / frequency) * cf / (1 + rate)**t
    macaulay = weighted / price
    modified = macaulay / (1 + ytm / frequency)
    return price, macaulay, modified

st.markdown("""
<div class="hero">
<h1>Mathematical Analysis for Finance</h1>
<p>Five practical financial tools in one Python-powered webpage</p>
<p><b>Group 1 project</b> · Investment decisions · Loans · Portfolio risk · Bonds · Savings</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("Project menu")
    page = st.radio("Choose a digital artifact", [
        "Project overview",
        "1. Investment feasibility",
        "2. Loan & installment comparison",
        "3. Portfolio return & risk",
        "4. Bond price, yield & duration",
        "5. Inflation-adjusted savings"
    ])
    st.divider()
    currency = st.selectbox("Currency symbol", ["Rs ", "$", "€", "£"], index=0)
    st.caption("Educational calculator. Results depend on the assumptions entered.")

if page == "Project overview":
    st.subheader("Project summary")
    st.write("Mathematical Analysis for Finance uses mathematical methods to help people make better financial decisions. It focuses on money, investments, loans, savings, interest rates and financial risks.")
    st.write("This project presents five digital artifacts that make financial calculations easier, faster and more accurate.")
    cols = st.columns(2)
    items = [
        ("1. Business Investment Feasibility Analyzer", "Uses Net Present Value (NPV), Internal Rate of Return (IRR) and discounted cash flow to evaluate investments."),
        ("2. Loan and Installment Comparison Engine", "Compares loan offers and installment plans using monthly payments, interest rates, total loan costs and repayment schedules."),
        ("3. Portfolio Return and Risk Optimizer", "Uses expected returns, covariance and mathematical optimization to explore diversified investment portfolios."),
        ("4. Bond Price, Yield and Duration Calculator", "Calculates bond value and yield, and measures how bond prices respond to interest-rate changes."),
        ("5. Inflation-Adjusted Wealth and Savings Planner", "Estimates future savings while considering inflation, regular contributions and investment returns.")
    ]
    for i, (heading, desc) in enumerate(items):
        with cols[i % 2]:
            st.markdown(f"### {heading}")
            st.write(desc)
    st.info("Use the project menu on the left to open each calculator. Change the sample inputs to explore how the results change.")
    st.subheader("Conclusion")
    st.write("These five digital artifacts show how mathematics can be applied to real-life financial problems. They help users save time, reduce calculation errors, understand financial risks and make better-informed decisions.")

elif page == "1. Investment feasibility":
    st.subheader("Business Investment Feasibility Analyzer")
    st.write("Evaluate a project using discounted cash flow, Net Present Value (NPV) and Internal Rate of Return (IRR).")
    c1, c2, c3 = st.columns(3)
    with c1: initial = st.number_input("Initial investment", min_value=0.0, value=100000.0, step=5000.0)
    with c2: discount = st.number_input("Discount rate (%)", min_value=0.0, max_value=100.0, value=12.0, step=0.5) / 100
    with c3: years = st.number_input("Project duration (years)", min_value=1, max_value=30, value=5)
    st.caption("Enter the expected cash inflow for each year.")
    inflows = []
    cols = st.columns(min(years, 5))
    for y in range(years):
        with cols[y % len(cols)]:
            inflows.append(st.number_input(f"Year {y+1} inflow", min_value=0.0, value=30000.0, step=1000.0, key=f"inv_{y}"))
    cashflows = [-initial] + inflows
    value = npv(discount, cashflows)
    irr = calculate_irr(cashflows)
    discounted = [cf / ((1 + discount)**t) for t, cf in enumerate(cashflows)]
    a, b, c = st.columns(3)
    a.metric("Net Present Value (NPV)", money(value, currency))
    b.metric("Internal Rate of Return (IRR)", "No solution found" if irr is None else f"{irr*100:.2f}%")
    c.metric("Total undiscounted inflows", money(sum(inflows), currency))
    if value > 0:
        st.success("At this discount rate, the project has a positive NPV and may be financially attractive.")
    elif value < 0:
        st.warning("At this discount rate, the project has a negative NPV. Review the assumptions before investing.")
    else:
        st.info("The project NPV is approximately zero at the selected discount rate.")
    table = pd.DataFrame({"Year": range(years+1), "Cash flow": cashflows, "Discounted cash flow": discounted})
    st.dataframe(table.style.format({"Cash flow": "{:,.2f}", "Discounted cash flow": "{:,.2f}"}), use_container_width=True)
    st.caption("Formula: NPV = Σ Cash flowₜ / (1 + discount rate)ᵗ. IRR is the rate that makes NPV equal to zero.")

elif page == "2. Loan & installment comparison":
    st.subheader("Loan and Installment Comparison Engine")
    st.write("Compare two loan offers using the monthly installment, total repayment and total interest.")
    st.caption("Enter annual rates as percentages. The calculator assumes fixed monthly payments and a constant rate.")
    offers = []
    for idx, label in enumerate(["Loan offer A", "Loan offer B"]):
        with st.expander(label, expanded=True):
            x, y, z = st.columns(3)
            with x: principal = st.number_input(f"{label}: loan amount", min_value=1.0, value=500000.0 if idx == 0 else 500000.0, step=10000.0, key=f"lp{idx}")
            with y: rate = st.number_input(f"{label}: annual interest (%)", min_value=0.0, max_value=100.0, value=14.0 if idx == 0 else 16.0, step=0.25, key=f"lr{idx}") / 100
            with z: years = st.number_input(f"{label}: duration (years)", min_value=1, max_value=30, value=5, key=f"ly{idx}")
            payment, schedule = amortization(principal, rate, int(years*12))
            total = payment * years * 12
            offers.append((payment, total, total-principal, schedule, principal, rate, years))
    comp = pd.DataFrame([
        ["Offer A", offers[0][0], offers[0][1], offers[0][2]],
        ["Offer B", offers[1][0], offers[1][1], offers[1][2]]
    ], columns=["Offer", "Monthly payment", "Total repayment", "Total interest"])
    st.dataframe(comp.style.format({c: (lambda v: money(v, currency)) for c in comp.columns[1:]}), use_container_width=True)
    best = "A" if offers[0][1] <= offers[1][1] else "B"
    st.success(f"Based on total repayment alone, Offer {best} costs less. Also compare fees and other loan conditions.")
    chosen = st.selectbox("View repayment schedule", ["Offer A", "Offer B"])
    idx = 0 if chosen == "Offer A" else 1
    st.metric(f"{chosen} monthly installment", money(offers[idx][0], currency))
    st.dataframe(offers[idx][3].style.format({c: "{:,.2f}" for c in offers[idx][3].columns[1:]}), use_container_width=True)
    st.caption("Monthly payment formula: P × r / [1 − (1 + r)⁻ⁿ], where P = principal, r = monthly rate and n = number of monthly payments.")

elif page == "3. Portfolio return & risk":
    st.subheader("Portfolio Return and Risk Optimizer")
    st.write("Explore how combining two assets can affect expected return and investment risk.")
    st.caption("This simplified model uses two assets and their correlation. It is an educational illustration, not a prediction.")
    c1, c2, c3 = st.columns(3)
    with c1: r1 = st.number_input("Asset A expected annual return (%)", value=10.0, step=0.5) / 100
    with c2: r2 = st.number_input("Asset B expected annual return (%)", value=7.0, step=0.5) / 100
    with c3: rf = st.number_input("Risk-free rate (%)", value=3.0, step=0.25) / 100
    d1, d2, d3 = st.columns(3)
    with d1: s1 = st.number_input("Asset A annual volatility (%)", min_value=0.0, value=18.0, step=0.5) / 100
    with d2: s2 = st.number_input("Asset B annual volatility (%)", min_value=0.0, value=12.0, step=0.5) / 100
    with d3: corr = st.slider("Correlation between assets", min_value=-1.0, max_value=1.0, value=0.2, step=0.05)
    cov = np.array([[s1*s1, corr*s1*s2], [corr*s1*s2, s2*s2]])
    returns = np.array([r1, r2])
    def portfolio(weights):
        ret = float(weights @ returns)
        risk = float(np.sqrt(max(0, weights @ cov @ weights)))
        return ret, risk
    weights_a = np.linspace(0, 1, 101)
    rows = []
    for w in weights_a:
        ret, risk = portfolio(np.array([w, 1-w]))
        rows.append([w, 1-w, ret, risk, (ret-rf)/risk if risk > 0 else 0])
    df = pd.DataFrame(rows, columns=["Weight A", "Weight B", "Expected return", "Risk (volatility)", "Sharpe ratio"])
    best_row = df.iloc[df["Sharpe ratio"].values.argmax()]
    min_row = df.iloc[df["Risk (volatility)"].values.argmin()]
    chosen_w = st.slider("Choose percentage invested in Asset A", 0, 100, 50)
    ret, risk = portfolio(np.array([chosen_w/100, 1-chosen_w/100]))
    a, b, c = st.columns(3)
    a.metric("Portfolio expected return", f"{ret*100:.2f}%")
    b.metric("Portfolio risk", f"{risk*100:.2f}%")
    c.metric("Sharpe ratio", f"{(ret-rf)/risk:.2f}" if risk > 0 else "N/A")
    st.markdown("#### Model portfolio comparisons")
    x, y = st.columns(2)
    x.metric("Highest Sharpe ratio in tested range", f"{best_row['Sharpe ratio']:.2f}", f"Asset A weight: {best_row['Weight A']*100:.0f}%")
    y.metric("Lowest-risk mix in tested range", f"{min_row['Risk (volatility)']*100:.2f}%", f"Asset A weight: {min_row['Weight A']*100:.0f}%")
    st.line_chart(df.set_index("Weight A")[["Expected return", "Risk (volatility)"]])
    st.dataframe(df.iloc[::10].style.format({"Weight A":"{:.0%}", "Weight B":"{:.0%}", "Expected return":"{:.2%}", "Risk (volatility)":"{:.2%}", "Sharpe ratio":"{:.2f}"}), use_container_width=True)
    st.caption("Expected return = weighted average of asset returns. Portfolio variance = wᵀΣw, where Σ is the covariance matrix.")

elif page == "4. Bond price, yield & duration":
    st.subheader("Bond Price, Yield and Duration Calculator")
    st.write("Calculate the present value of a bond's future coupon payments and face value, then estimate its interest-rate sensitivity.")
    c1, c2, c3 = st.columns(3)
    with c1: face = st.number_input("Face value", min_value=1.0, value=100000.0, step=1000.0)
    with c2: coupon = st.number_input("Annual coupon rate (%)", min_value=0.0, max_value=100.0, value=8.0, step=0.25) / 100
    with c3: years = st.number_input("Years to maturity", min_value=1, max_value=50, value=5)
    d1, d2 = st.columns(2)
    with d1: ytm = st.number_input("Yield to maturity (%)", min_value=0.0, max_value=100.0, value=10.0, step=0.25) / 100
    with d2: freq_label = st.selectbox("Coupon payment frequency", ["Annual", "Semi-annual", "Quarterly"])
    freq = {"Annual":1, "Semi-annual":2, "Quarterly":4}[freq_label]
    price, mac, mod = bond_duration(face, coupon, ytm, years, freq)
    a, b, c = st.columns(3)
    a.metric("Estimated bond price", money(price, currency))
    b.metric("Macaulay duration", f"{mac:.2f} years")
    c.metric("Modified duration", f"{mod:.2f} years")
    st.write(f"**Par value:** {money(face, currency)} · **Annual coupon:** {money(face*coupon, currency)}")
    st.markdown("#### Price change when market yield changes")
    delta = st.slider("Change in yield (percentage points)", -5.0, 5.0, 1.0, 0.25)
    new_yield = max(0.0, ytm + delta/100)
    new_price = bond_price(face, coupon, new_yield, years, freq)
    approx_pct = -mod * (delta/100) * 100
    x, y = st.columns(2)
    x.metric("Recalculated bond price", money(new_price, currency), f"{new_price-price:,.2f}")
    y.metric("Duration-based approximate price change", f"{approx_pct:.2f}%")
    st.caption("Bond price = present value of coupon payments + present value of face value. Modified duration estimates the percentage price change for a small yield change; the recalculated price is more exact under this model.")

elif page == "5. Inflation-adjusted savings":
    st.subheader("Inflation-Adjusted Wealth and Savings Planner")
    st.write("Estimate how regular savings and investment returns may grow over time, and show their future purchasing power after inflation.")
    c1, c2, c3 = st.columns(3)
    with c1: opening = st.number_input("Starting savings", min_value=0.0, value=50000.0, step=5000.0)
    with c2: contribution = st.number_input("Monthly contribution", min_value=0.0, value=10000.0, step=500.0)
    with c3: years = st.number_input("Saving period (years)", min_value=1, max_value=60, value=10)
    d1, d2 = st.columns(2)
    with d1: annual_return = st.number_input("Expected annual return (%)", min_value=-50.0, max_value=100.0, value=8.0, step=0.25) / 100
    with d2: inflation = st.number_input("Expected annual inflation (%)", min_value=0.0, max_value=100.0, value=5.0, step=0.25) / 100
    monthly_rate = (1 + annual_return)**(1/12) - 1
    balance = opening
    records = [[0, balance, balance]]
    for month in range(1, int(years*12)+1):
        balance = balance * (1 + monthly_rate) + contribution
        if month % 12 == 0:
            year = month // 12
            real_value = balance / ((1+inflation)**year)
            records.append([year, balance, real_value])
    final_nominal = balance
    final_real = final_nominal / ((1+inflation)**years)
    total_deposited = opening + contribution * years * 12
    a, b, c = st.columns(3)
    a.metric("Estimated future savings", money(final_nominal, currency))
    b.metric("Value in today's purchasing power", money(final_real, currency))
    c.metric("Total amount deposited", money(total_deposited, currency))
    st.write(f"**Estimated growth above deposits (before tax/fees):** {money(final_nominal-total_deposited, currency)}")
    table = pd.DataFrame(records, columns=["Year", "Nominal balance", "Inflation-adjusted balance"])
    st.line_chart(table.set_index("Year")[["Nominal balance", "Inflation-adjusted balance"]])
    st.dataframe(table.style.format({"Nominal balance": lambda v: money(v, currency), "Inflation-adjusted balance": lambda v: money(v, currency)}), use_container_width=True)
    st.caption("The estimate assumes contributions are made at the end of each month and a steady effective monthly return. Actual returns and inflation vary.")

st.divider()
st.markdown('<p class="small-note">Mathematical Analysis for Finance · Group 1 project · For learning and demonstration only. This webpage does not provide personal financial advice.</p>', unsafe_allow_html=True)
