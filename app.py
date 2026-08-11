import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# ---------------------------------------------------------
# 1. 页面基本配置
# ---------------------------------------------------------
st.set_page_config(page_title="足底压力分析 MVP", layout="wide")

st.title("🦶 足底压力与步态数据分析系统 (MVP Demo)")
st.caption("基于生物力学算法与 Python 可视化的轻量化原型应用")

# ---------------------------------------------------------
# 2. 侧边栏：参数交互
# ---------------------------------------------------------
st.sidebar.header("⚙️ 控制面板")
sampling_rate = st.sidebar.slider("采样频率 (Hz)", min_value=20, max_value=200, value=50)
threshold = st.sidebar.slider("足跟接地识别阈值 (N)", min_value=10, max_value=100, value=30)

# ---------------------------------------------------------
# 3. 数据生成引擎 (代码内置生成数据，无需外部文件)
# ---------------------------------------------------------
@st.cache_data
def generate_gait_data(fps):
    t = np.linspace(0, 5, fps * 5)
    # 模拟足底压力冲击波形 (正弦波平方 + 高斯噪声)
    force = 200 * np.maximum(0, np.sin(2 * np.pi * 1.2 * t))**2 + np.random.normal(0, 5, len(t))
    force = np.maximum(0, force)
    return pd.DataFrame({"时间(s)": t, "压力(N)": force})

# 生成数据
df = generate_gait_data(sampling_rate)

# ---------------------------------------------------------
# 4. 简易生物力学特征提取算法
# ---------------------------------------------------------
hs_indices = df[df["压力(N)"] > threshold].index
peak_force = df["压力(N)"].max()
mean_force = df[df["压力(N)"] > threshold]["压力(N)"].mean() if len(hs_indices) > 0 else 0

# ---------------------------------------------------------
# 5. 主界面布局：关键指标展示
# ---------------------------------------------------------
col1, col2, col3 = st.columns(3)
col1.metric("峰值压力 (Peak Force)", f"{peak_force:.1f} N")
col2.metric("支撑期平均压力", f"{mean_force:.1f} N")
col3.metric("检测到有效采样点数", f"{len(hs_indices)} 个")

st.markdown("---")

# ---------------------------------------------------------
# 6. 动态交互图表 (Plotly)
# ---------------------------------------------------------
st.subheader("📈 动态力-时间曲线图")

fig = px.line(df, x="时间(s)", y="压力(N)", title="足底总压力变化趋势")
fig.add_hline(y=threshold, line_dash="dash", line_color="red", annotation_text="触地判定阈值")

st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------
# 7. 诊断评估报告区域
# ---------------------------------------------------------
with st.expander("📄 查看内置模拟数据与初步诊断建议"):
    st.dataframe(df.head(10), use_container_width=True)
    if peak_force > 180:
        st.warning("⚠️ 诊断提示：检测到局部压力冲击较高，建议结合足底压力热力图进一步评估。")
    else:
        st.success("✅ 诊断提示：当前步态压力分布处于正常范围。")
