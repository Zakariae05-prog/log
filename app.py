import streamlit as st
import pandas as pd
import numpy as np
import random
import math

# =========================
# CONFIG
# =========================
st.set_page_config(page_title="Warehouse 4.0 AI", layout="wide")

st.title("🏭 Warehouse 4.0 AI - Smart Logistics System")
st.markdown("AI Optimized Picking + Dynamic Layout + Heavy/Normal Zones")

# =========================
# DATA INIT
# =========================
if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame({
        "Product": ["A", "B", "C", "D", "E", "F"],
        "X": [0, 1, 2, 3, 4, 5],
        "Y": [0, 1, 2, 3, 4, 5],
        "Stock": [20, 15, 30, 12, 18, 25],
        "Defect": [0.1, 0.05, 0.2, 0.08, 0.12, 0.07],
        "Type": ["NORMAL", "HEAVY", "NORMAL", "HEAVY", "NORMAL", "NORMAL"]
    })

if "history" not in st.session_state:
    st.session_state.history = []

# =========================
# DISTANCE
# =========================
def distance(a, b):
    return math.sqrt((a[0]-b[0])**2 + (a[1]-b[1])**2)

# =========================
# PICKING OPTIMIZATION (GREEDY NN)
# =========================
def optimize_picking(order, df):
    path = []
    current = (0, 0)
    remaining = order.copy()

    while remaining:
        best = None
        best_d = float("inf")

        for p in remaining:
            row = df[df["Product"] == p].iloc[0]
            d = distance(current, (row["X"], row["Y"]))

            if d < best_d:
                best_d = d
                best = p

        path.append(best)
        row = df[df["Product"] == best].iloc[0]
        current = (row["X"], row["Y"])
        remaining.remove(best)

    return path

# =========================
# DISTANCE TOTAL
# =========================
def total_distance(path, df):
    total = 0
    current = (0, 0)

    for p in path:
        row = df[df["Product"] == p].iloc[0]
        pos = (row["X"], row["Y"])
        total += distance(current, pos)
        current = pos

    return round(total, 2)

# =========================
# LAYOUT OPTIMIZATION (HEAVY / NORMAL)
# =========================
def optimize_layout(df):

    heavy_positions = [(0,0), (0,1), (1,0)]
    normal_positions = [(3,3), (3,4), (4,3), (4,4), (5,5)]

    h_idx = 0
    n_idx = 0

    for i in range(len(df)):
        if df.loc[i, "Type"] == "HEAVY" and h_idx < len(heavy_positions):
            df.loc[i, "X"], df.loc[i, "Y"] = heavy_positions[h_idx]
            h_idx += 1

        elif df.loc[i, "Type"] == "NORMAL" and n_idx < len(normal_positions):
            df.loc[i, "X"], df.loc[i, "Y"] = normal_positions[n_idx]
            n_idx += 1

    return df

# =========================
# KPI CALCULATION
# =========================
def calculate_kpi(normal_d, optimized_d):
    saved = normal_d - optimized_d
    time_saved = saved * 2
    cost_saved = saved * 0.5
    co2_saved = saved * 0.2

    return time_saved, cost_saved, co2_saved

# =========================
# UI SECTION
# =========================
df = st.session_state.df

st.subheader("📦 Warehouse Data")
st.dataframe(df)

# =========================
# ORDER SECTION
# =========================
st.subheader("🛒 Create Order")

order = st.multiselect("Select products", df["Product"].tolist())

if st.button("🚀 Optimize Picking"):

    if order:

        ai_path = optimize_picking(order, df)
        normal_path = order

        ai_dist = total_distance(ai_path, df)
        normal_dist = total_distance(normal_path, df)

        time_saved, cost_saved, co2_saved = calculate_kpi(normal_dist, ai_dist)

        st.success("✔ AI Optimization Completed")

        st.write("### 🤖 AI Path")
        st.write(" → ".join(ai_path))

        st.write(f"📏 Normal Distance: {normal_dist}")
        st.write(f"📏 AI Distance: {ai_dist}")

        st.metric("⏱ Time Saved (sec)", round(time_saved,2))
        st.metric("💰 Cost Saved", round(cost_saved,2))
        st.metric("🌱 CO2 Reduced", round(co2_saved,2))

        st.session_state.history += order

    else:
        st.warning("Select at least one product")

# =========================
# LAYOUT OPTIMIZATION
# =========================
if st.button("🔄 Optimize Warehouse Layout"):

    st.session_state.df = optimize_layout(df)
    st.success("🏭 Layout Optimized (Heavy + Normal Zones)")
    st.dataframe(st.session_state.df)

# =========================
# DEMAND ANALYSIS
# =========================
st.subheader("📊 Demand Analysis")

if st.session_state.history:

    demand = pd.Series(st.session_state.history).value_counts()
    st.bar_chart(demand)

else:
    st.info("No history yet")

# =========================
# SCAN SIMULATION
# =========================
st.subheader("📡 Product Scan (IoT Simulation)")

scan = st.selectbox("Scan product", df["Product"])

if st.button("Scan"):

    row = df[df["Product"] == scan].iloc[0]
    defect = random.random() < row["Defect"]

    st.session_state.history.append(scan)

    if defect:
        st.error(f"❌ {scan} DEFECT DETECTED")
    else:
        st.success(f"✅ {scan} OK")

    df.loc[df["Product"] == scan, "Stock"] -= 1

# =========================
# ALERT SYSTEM
# =========================
st.subheader("🚨 Alerts")

low_stock = df[df["Stock"] < 10]

if not low_stock.empty:
    for _, r in low_stock.iterrows():
        st.warning(f"⚠ Low Stock: {r['Product']} ({r['Stock']})")
else:
    st.info("No alerts")

# =========================
# FINAL VIEW
# =========================
st.subheader("🗺 Warehouse Layout")

st.scatter_chart(df.set_index("Product")[["X", "Y"]])
