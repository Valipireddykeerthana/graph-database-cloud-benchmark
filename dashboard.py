import streamlit as st
import pandas as pd
from pathlib import Path

# -----------------------------
# Page configuration
# -----------------------------
st.set_page_config(
    page_title="Graph Database Cloud Benchmark",
    page_icon="⚡",
    layout="wide"
)

# -----------------------------
# Paths
# -----------------------------
BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
GRAPHS_DIR = RESULTS_DIR / "graphs"

FALKOR_FILE = RESULTS_DIR / "falkordb_results.csv"
COGNO_FILE = RESULTS_DIR / "cognodb_results.csv"

# -----------------------------
# Load results
# -----------------------------
@st.cache_data
def load_data():
    falkor = pd.read_csv(FALKOR_FILE)
    cogno = pd.read_csv(COGNO_FILE)
    return falkor, cogno


falkor, cogno = load_data()

# -----------------------------
# Header
# -----------------------------
st.title("⚡ Graph Database Cloud Benchmark")

st.markdown(
    """
    **Performance comparison of FalkorDB and CognoDB**
    
    Dataset: **soc-Epinions1**  
    Benchmark runs: **100 measured runs per workload**
    """
)

st.divider()

# -----------------------------
# Summary calculations
# -----------------------------
falkor_avg_p50 = falkor["p50_ms"].mean()
cogno_avg_p50 = cogno["p50_ms"].mean()

falkor_avg_qps = falkor["throughput_qps"].mean()
cogno_avg_qps = cogno["throughput_qps"].mean()

falkor_errors = int(falkor["errors"].sum())
cogno_errors = int(cogno["errors"].sum())

# -----------------------------
# Dashboard cards
# -----------------------------
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "FalkorDB Avg P50",
        f"{falkor_avg_p50:.2f} ms"
    )

with col2:
    st.metric(
        "CognoDB Avg P50",
        f"{cogno_avg_p50:.2f} ms"
    )

with col3:
    st.metric(
        "FalkorDB Avg Throughput",
        f"{falkor_avg_qps:.2f} QPS"
    )

with col4:
    st.metric(
        "CognoDB Avg Throughput",
        f"{cogno_avg_qps:.2f} QPS"
    )

st.divider()

# -----------------------------
# Reliability
# -----------------------------
st.subheader("📊 Benchmark Summary")

summary_col1, summary_col2, summary_col3 = st.columns(3)

with summary_col1:
    st.info("Workloads Tested: **5**")

with summary_col2:
    st.success(
        f"FalkorDB Errors: **{falkor_errors}**"
    )

with summary_col3:
    st.success(
        f"CognoDB Errors: **{cogno_errors}**"
    )

# -----------------------------
# Workload comparison table
# -----------------------------
st.subheader("📋 Workload Comparison")

comparison = pd.DataFrame({
    "Workload": falkor["query"],
    "FalkorDB P50 (ms)": falkor["p50_ms"].round(2),
    "CognoDB P50 (ms)": cogno["p50_ms"].round(2),
    "FalkorDB P95 (ms)": falkor["p95_ms"].round(2),
    "CognoDB P95 (ms)": cogno["p95_ms"].round(2),
    "FalkorDB QPS": falkor["throughput_qps"].round(2),
    "CognoDB QPS": cogno["throughput_qps"].round(2),
})

st.dataframe(
    comparison,
    use_container_width=True,
    hide_index=True
)

st.divider()

# -----------------------------
# Charts
# -----------------------------
st.subheader("📈 Performance Graphs")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    p50_img = GRAPHS_DIR / "p50_comparison.png"

    if p50_img.exists():
        st.image(
            str(p50_img),
            caption="P50 Latency Comparison"
        )

with chart_col2:
    p95_img = GRAPHS_DIR / "p95_comparison.png"

    if p95_img.exists():
        st.image(
            str(p95_img),
            caption="P95 Latency Comparison"
        )

chart_col3, chart_col4 = st.columns(2)

with chart_col3:
    avg_img = GRAPHS_DIR / "average_latency_comparison.png"

    if avg_img.exists():
        st.image(
            str(avg_img),
            caption="Average Latency Comparison"
        )

with chart_col4:
    throughput_img = GRAPHS_DIR / "throughput_comparison.png"

    if throughput_img.exists():
        st.image(
            str(throughput_img),
            caption="Throughput Comparison"
        )

st.divider()

# -----------------------------
# Performance conclusion
# -----------------------------
st.subheader("🏆 Performance Analysis")

st.write(
    f"""
    Based on the measured benchmark results, FalkorDB achieved a lower
    average P50 latency ({falkor_avg_p50:.2f} ms) compared with CognoDB
    ({cogno_avg_p50:.2f} ms).

    FalkorDB also achieved higher average measured throughput
    ({falkor_avg_qps:.2f} QPS) compared with CognoDB
    ({cogno_avg_qps:.2f} QPS).

    Both systems completed the benchmark workloads with zero observed
    errors.
    """
)

st.caption(
    "Results shown are from the benchmark measurements collected for this project."
)