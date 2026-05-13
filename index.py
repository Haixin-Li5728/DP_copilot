import streamlit as st
import os

# --- 页面配置 ---
st.set_page_config(page_title="算法设计系统", layout="wide")
st.title("📊 算法设计系统主页面")
st.markdown("---")

# 初始化 session_state
if "page" not in st.session_state:
    st.session_state.page = "main"

# --- 功能选择 ---
st.sidebar.header("🎛️ 选择算法模块")
option = st.sidebar.radio(
    "请选择要运行的算法模块：",
    ("动态规划 (dp.py)", "贪心算法 (greedy.py)")
)

# --- 执行选择的模块 ---
if option == "动态规划 (dp.py)":
    st.write("### 当前选择：动态规划 (dp.py)")
    if st.button("🚀 运行动态规划演示"):
        st.session_state.page = "dp"
        st.write("请刷新页面以加载动态规划演示。")

elif option == "贪心算法 (greedy.py)":
    st.write("### 当前选择：贪心算法 (greedy.py)")
    if st.button("🚀 运行贪心算法演示"):
        st.session_state.page = "greedy"
        st.write("请刷新页面以加载贪心算法演示。")

# --- 页面跳转逻辑 ---
if st.session_state.page == "dp":
    st.write("正在加载动态规划演示...")
    os.system("streamlit run dp.py")
    st.stop()
elif st.session_state.page == "greedy":
    st.write("正在加载贪心算法演示...")
    os.system("streamlit run greedy.py")
    st.stop()

st.markdown("---")
st.info("请在左侧选择算法模块，并点击运行按钮开始演示。然后手动刷新页面以加载选定的演示。")