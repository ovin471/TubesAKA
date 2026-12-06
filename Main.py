import csv
import os
import time

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st


def power_iterative(r, n):          # Θ(n)
    result = 1.0
    for _ in range(n):
        result *= r
    return result


def power_recursive(r, n):          # Θ(log n)
    if n == 0:
        return 1.0
    half = power_recursive(r, n // 2)
    if n % 2 == 0:
        return half * half
    return half * half * r


ALGOS = {"Iteratif": power_iterative, "Rekursif": power_recursive}

def measure(func, r, n):
    repeat = 15 if n <= 100_000 else 5      # n besar lambat, kurangi pengulangan
    times = []
    for _ in range(repeat):
        t0 = time.perf_counter_ns()
        value = func(r, n)
        times.append(time.perf_counter_ns() - t0)
    times.sort()
    return times[len(times) // 2], value    # median (ns), hasil r^n

@st.cache_data
def load_products(filename="amazon_products.csv", limit=1000):
    base = os.path.dirname(os.path.abspath(__file__))
    products = []
    with open(os.path.join(base, filename), encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            try:
                reviews = int(float(row["reviews"]))
            except (ValueError, KeyError):
                continue
            if reviews <= 0:
                continue
            products.append({"title": row["title"], "reviews": reviews})
            if len(products) >= limit:
                break
    return products

st.set_page_config(page_title="Proyeksi Ulasan Amazon", layout="wide")
st.title("Proyeksi Pertumbuhan Ulasan: Iteratif vs Rekursif")
st.caption("Model: U(n) = U0 · r^n")

products = load_products()

with st.sidebar:
    st.header("Pengaturan")
    algo = st.radio("Algoritma", ["Iteratif", "Rekursif", "Keduanya"])
    idx = st.selectbox(
        "Produk", range(len(products)),
        format_func=lambda i: products[i]["title"][:60],
    )
    u0 = products[idx]["reviews"]
    st.caption(f"Ulasan awal (U0): {u0:,}")
    r = st.number_input("Faktor pertumbuhan r", value=1.0005,
                        step=0.0001, format="%.4f")
    n = st.number_input("Input size n", min_value=0, max_value=1_000_000,
                        value=1000, step=100)

u0 = products[idx]["reviews"]
selected = list(ALGOS) if algo == "Keduanya" else [algo]

st.subheader("1. Hitung untuk satu nilai n")
if st.button("Hitung"):
    rows = []
    for name in selected:
        t, val = measure(ALGOS[name], r, n)
        rows.append({
            "Algoritma": name,
            "n": n,
            "r^n": val,
            "Proyeksi U(n)": u0 * val,
            "Waktu (ns)": t,
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True)

st.subheader("2. Benchmark berbagai ukuran input")
sizes = st.multiselect(
    "Ukuran input",
    [1, 10, 50, 100, 500, 1000, 5000, 10000, 100000, 1000000],
    default=[1, 10, 100, 1000, 10000, 100000],
)
log_scale = st.checkbox("Skala logaritmik", value=True)

if st.button("Jalankan benchmark"):
    if not sizes:
        st.warning("Pilih minimal satu ukuran input terlebih dahulu.")
    else:
        rows= []
    for s in sorted(sizes):
        row = {"n": s}
        for name in selected:
            t, _ = measure(ALGOS[name], r, s)
            row[f"{name} (ns)"] = t
        rows.append(row)
    df = pd.DataFrame(rows)

    st.dataframe(df, use_container_width=True)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    for name in selected:
        ax.plot(df["n"], df[f"{name} (ns)"], marker="o", label=name)
    if log_scale:
        ax.set_xscale("log")
        ax.set_yscale("log")
    ax.set_xlabel("Input size n")
    ax.set_ylabel("Running time (ns)")
    ax.set_title("Perbandingan running time")
    ax.grid(True, alpha=0.3)
    ax.legend()
    st.pyplot(fig)

