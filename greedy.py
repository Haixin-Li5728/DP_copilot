import streamlit as st
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import time

# --- 1. 基础数据与距离矩阵 ---
locations = ["北门", "学八", "学四", "学三", "学一", "学二", "学二十九"]
dist_matrix = {
    "北门":     [0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.5],
    "学八":     [2.5, 0, 1.5, 2.0, 2.5, 3.0, 5.0],
    "学四":     [3.0, 1.5, 0, 1.0, 1.5, 2.0, 6.0],
    "学三":     [3.5, 2.0, 1.0, 0, 1.0, 2.0, 6.5],
    "学一":     [4.0, 2.5, 1.5, 1.0, 0, 1.0, 7.0],
    "学二":     [4.5, 3.0, 2.0, 2.0, 1.0, 0, 6.0],
    "学二十九": [5.5, 5.0, 6.0, 6.5, 7.0, 6.0, 0]
}
df_dist = pd.DataFrame(dist_matrix, index=locations)

# 模拟地图坐标 (用于绘图展示)
pos = {
    "北门": (5, 10), "学八": (5, 8), "学四": (3, 7),
    "学三": (1, 7), "学一": (1, 5), "学二": (3, 5), "学二十九": (9, 6)
}

# --- 2. 页面配置 ---
st.set_page_config(page_title="北邮快递派送算法演示", layout="wide")
st.title("📦 北邮校园快递：多点动态贪心配送演示系统")
st.info("本系统结合 VLM 空间解析与动态贪心算法，模拟真实配送流程。")

# 初始化 Session State (用于存储动态包裹)
if 'pending_pool' not in st.session_state:
    st.session_state.pending_pool = [
        {'id': 'P01', 'loc': '学八', 'deadline': 10},
        {'id': 'P02', 'loc': '学四', 'deadline': 15}
    ]
if 'history' not in st.session_state:
    st.session_state.history = []

# --- 3. 侧边栏：交互控制 ---
with st.sidebar:
    st.header("控制面板")
    if st.button("🆕 模拟新包裹到达 (北门)"):
        new_pkgs = [
            {'id': 'P03', 'loc': '学一', 'deadline': 25},
            {'id': 'P04', 'loc': '学二', 'deadline': 30},
            {'id': 'P05', 'loc': '学二十九', 'deadline': 20}
        ]
        st.session_state.pending_pool.extend(new_pkgs)
        st.success("新包裹已刷新！")

    st.subheader("当前待办池")
    st.table(pd.DataFrame(st.session_state.pending_pool))

# --- 4. 核心算法逻辑展示 ---
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("🚚 实时配送地图")
    map_placeholder = st.empty()
    status_text = st.empty()

    if st.button("▶ 开始自动派送演练"):
        current_loc = "北门"
        current_time = 0
        path_edges = []
        
        while st.session_state.pending_pool:
            best_pkg = None
            min_dist = float('inf')

            # 贪心选择
            for pkg in st.session_state.pending_pool:
                d = df_dist.loc[current_loc, pkg['loc']]
                if current_time + d <= pkg['deadline']:
                    if d < min_dist:
                        min_dist = d
                        best_pkg = pkg
            
            if best_pkg:
                # 记录路径
                start_node = current_loc
                end_node = best_pkg['loc']
                path_edges.append((start_node, end_node))
                
                # 更新状态
                current_time += min_dist
                current_loc = end_node
                st.session_state.pending_pool.remove(best_pkg)
                st.session_state.history.append(f"送达 {best_pkg['id']} 至 {end_node}, 耗时 {current_time}min")
                
                # 绘图更新
                fig, ax = plt.subplots(figsize=(8, 6))
                G = nx.Graph()
                G.add_nodes_from(locations)
                nx.draw(G, pos, with_labels=True, node_color='lightblue', node_size=1500, font_family='sans-serif', ax=ax)
                
                # 高亮当前路径
                nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='red', width=2, ax=ax)
                nx.draw_networkx_nodes(G, pos, nodelist=[current_loc], node_color='orange', node_size=2000, ax=ax)
                
                map_placeholder.pyplot(fig)
                status_text.write(f"📍 当前位置: **{current_loc}** | 🕒 已用时间: **{current_time:.1f} min**")
                time.sleep(1.5) # 模拟移动延迟
            else:
                st.error("剩余包裹已全部超时，派送无法继续！")
                break
        st.balloons()

with col2:
    st.subheader("📋 派送日志记录")
    for log in st.session_state.history:
        st.write(f"✅ {log}")