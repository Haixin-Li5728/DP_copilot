import streamlit as st
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import time

# --- 1. 坐标与基础数据配置 ---
# 严格按照用户提供的坐标进行校准
POS = {
    "North Gate": (5, 12),
    "8th D": (3, 9),
    "4th D": (3, 7),
    "3rd D": (1, 7),
    "1st D": (1, 5),
    "2nd D": (3, 5),
    "29th D": (9, 6)
}
# =========================================================
# 2. 曼哈顿距离
# =========================================================

def get_manhattan_dist(p1, p2):
    return abs(POS[p1][0] - POS[p2][0]) + abs(POS[p1][1] - POS[p2][1])

locations = list(POS.keys())

dist_data = {
    loc: [get_manhattan_dist(loc, other) for other in locations]
    for loc in locations
}

df_dist = pd.DataFrame(dist_data, index=locations)

# =========================================================
# 3. 页面配置
# =========================================================

st.set_page_config(
    page_title="北邮快递动态贪心排序演示",
    layout="wide"
)

st.title("📦 北邮校园快递：EDF 动态贪心排序与路径演示系统")

st.markdown("""
### 🧠 算法核心

本系统展示：

- 贪心排序过程
- 包裹动态插入
- EDF（最早截止时间优先）
- 距离次级优化
- 校园配送路径动画

---

### 🎯 贪心策略

1. 优先保证最大准时率（Deadline First）
2. 在相同紧急程度下减少路径耗时（Distance Second）
""")

# =========================================================
# 4. Session 初始化
# =========================================================

if 'pending_pool' not in st.session_state:

    st.session_state.pending_pool = [
         {'id': 'P01', 'loc': '8th D',  'deadline': 30},
        {'id': 'P02', 'loc': '4th D',  'deadline': 18},
        {'id': 'P03', 'loc': '3rd D',  'deadline': 16},
        {'id': 'P04', 'loc': '1st D',  'deadline': 20},
        {'id': 'P05', 'loc': '2nd D',  'deadline': 24},
        {'id': 'P06', 'loc': '29th D', 'deadline': 18},
        {'id': 'P07', 'loc': '8th D',  'deadline': 28},
        {'id': 'P08', 'loc': '4th D',  'deadline': 32},
        {'id': 'P09', 'loc': '1st D',  'deadline': 36},
        {'id': 'P10', 'loc': '29th D', 'deadline': 14}
    ]   
st.session_state.original_arrival_order = st.session_state.pending_pool.copy()   

if 'current_time' not in st.session_state:
    st.session_state.current_time = 0

if 'current_loc' not in st.session_state:
    st.session_state.current_loc = "North Gate"

if 'logs' not in st.session_state:
    st.session_state.logs = []

if 'sort_logs' not in st.session_state:
    st.session_state.sort_logs = []

if 'history_path' not in st.session_state:
    st.session_state.history_path = []

# =========================================================
# 5. EDF 排序函数
# =========================================================

def edf_sort(pool, current_loc):

    temp = []

    for pkg in pool:

        d = df_dist.loc[current_loc, pkg['loc']]

        temp.append({
            'id': pkg['id'],
            'loc': pkg['loc'],
            'deadline': pkg['deadline'],
            'distance': d
        })

    # EDF + Distance
    temp = sorted(
        temp,
        key=lambda x: (x['deadline'], x['distance'])
    )

    return temp

# =========================================================
# 6. 左侧控制栏
# =========================================================

with st.sidebar:

    st.header("⚙️ 动态调度控制台")

    # -----------------------------------------------------
    # 插入新包裹
    # -----------------------------------------------------

    if st.button("🆕 模拟动态新包裹到达"):

    # =====================================================
    # 动态新增包裹
    # =====================================================

        new_pkgs = [
            {'id': 'P11', 'loc': '2nd D',  'deadline': 14},
            {'id': 'P12', 'loc': '3rd D',  'deadline': 22},
            {'id': 'P13', 'loc': '8th D',  'deadline': 26},
            {'id': 'P14', 'loc': '29th D', 'deadline': 30},
            {'id': 'P15', 'loc': '4th D',  'deadline': 34},
            {'id': 'P16', 'loc': '1st D',  'deadline': 38},
            {'id': 'P17', 'loc': '29th D', 'deadline': 42},
            {'id': 'P18', 'loc': '2nd D',  'deadline': 46},
            {'id': 'P19', 'loc': '3rd D',  'deadline': 50},

            # 故意设计的极限冲突任务
            {'id': 'P20', 'loc': '29th D', 'deadline': 17}
        ]

        # =====================================================
        # 保存插入前队列
        # =====================================================

        before_pool = st.session_state.pending_pool.copy()

        # =====================================================
        # 插入新包裹
        # =====================================================

        st.session_state.pending_pool.extend(new_pkgs)

        # 原始到达顺序同步记录
        st.session_state.original_arrival_order.extend(new_pkgs)

        st.success("📦 动态新包裹已加入系统")

        # =====================================================
        # 插入前 EDF 排序
        # =====================================================

        before_sort = edf_sort(
            before_pool,
            st.session_state.current_loc
        )

        # =====================================================
        # 插入后 EDF 排序
        # =====================================================

        after_sort = edf_sort(
            st.session_state.pending_pool,
            st.session_state.current_loc
        )

        # =====================================================
        # 记录每个新包裹的插入位置
        # =====================================================

        for pkg in new_pkgs:

            insert_idx = 0

            for i, sorted_pkg in enumerate(after_sort):

                if sorted_pkg['id'] == pkg['id']:

                    insert_idx = i

                    break

            st.session_state.sort_logs.append(
                f"""
                🆕 新包裹 {pkg['id']} 动态插入

                📍 目标地点: {pkg['loc']}

                ⏰ Deadline: {pkg['deadline']}

                📌 EDF 重排序后位于第 {insert_idx + 1} 位
                """
            )

    st.success("新包裹已动态插入 EDF 队列")

    # -----------------------------------------------------
    # 当前状态
    # -----------------------------------------------------

    st.subheader("📍 当前状态")

    st.write(f"当前位置：{st.session_state.current_loc}")

    st.write(f"当前时间：{st.session_state.current_time} min")

    # -----------------------------------------------------
    # EDF 排序展示
    # -----------------------------------------------------
    st.subheader("🧠 原始 包裹 到达顺序")
    if st.session_state.original_arrival_order:

        original_df = pd.DataFrame([
            {
                "到达顺序": i + 1,
                "包裹ID": pkg['id'],
                "目标地点": pkg['loc'],
                "Deadline": pkg['deadline']
            }
            for i, pkg in enumerate(
                st.session_state.original_arrival_order
            )
        ])

        st.dataframe(
            original_df,
            use_container_width=True,
            height=300
    )

    st.subheader("🧠 当前 EDF 排序结果")

    if st.session_state.pending_pool:

        current_sorted = edf_sort(
            st.session_state.pending_pool,
            st.session_state.current_loc
        )

        show_df = pd.DataFrame(current_sorted)

        show_df.columns = [
            '包裹ID',
            '目标地点',
            'Deadline',
            '距离'
        ]

        st.dataframe(show_df, use_container_width=True)

# =========================================================
# 7. 页面布局
# =========================================================

col_map, col_sort, col_log = st.columns([3, 2, 1])

# =========================================================
# 8. 绘制校园路径
# =========================================================

def draw_manhattan_path(ax, start_pos, end_pos, color='red'):

    mid_point = (end_pos[0], start_pos[1])

    ax.plot(
        [start_pos[0], mid_point[0]],
        [start_pos[1], mid_point[1]],
        color=color,
        linestyle='--',
        linewidth=2
    )

    ax.plot(
        [mid_point[0], end_pos[0]],
        [mid_point[1], end_pos[1]],
        color=color,
        linestyle='--',
        linewidth=2
    )

# =========================================================
# 9. 地图区域
# =========================================================

with col_map:

    map_placeholder = st.empty()

    status_placeholder = st.empty()

    # -----------------------------------------------------
    # 开始算法演示
    # -----------------------------------------------------

    if st.button("🚀 开始 EDF 贪心动态演示"):

        while st.session_state.pending_pool:

            # =================================================
            # Step1：展示当前排序
            # =================================================

            current_sorted = edf_sort(
                st.session_state.pending_pool,
                st.session_state.current_loc
            )
            # =================================================
            # Step2:记录当前 EDF 排序过程
            # =================================================

            sort_text = f"""
            🔄 当前 EDF 重排序结果

            Current Time = {st.session_state.current_time}

            """

            for idx, pkg in enumerate(current_sorted):

                arrival_time = (
                    st.session_state.current_time
                    + pkg['distance']
                )

                feasible = "✅" if arrival_time <= pkg['deadline'] else "❌"

                sort_text += (
                    f"""
            {idx+1}. {pkg['id']}
            -> {pkg['loc']}
            | DDL={pkg['deadline']}
            | Dist={pkg['distance']}
            | ETA={arrival_time}
            {feasible}
            """
                )

            st.session_state.sort_logs.append(sort_text)
            # =================================================
            # Step3：选择最优包裹
            # =================================================

            best_pkg = None

            for pkg in current_sorted:

                arrival_time = (
                    st.session_state.current_time
                    + pkg['distance']
                )

                if arrival_time <= pkg['deadline']:

                    best_pkg = pkg
                    break

            # =================================================
            # 无可行包裹
            # =================================================

            if best_pkg is None:

                st.error(
                    "⚠️ 剩余包裹均无法准时送达，算法终止"
                )

                break

            # =================================================
            # Step4：演示排序过程
            # =================================================

            status_placeholder.info(
                f"""
                🧠 EDF 贪心决策中...

                当前选择：

                📦 {best_pkg['id']}

                🎯 地点：{best_pkg['loc']}

                ⏰ Deadline：{best_pkg['deadline']}

                📏 距离：{best_pkg['distance']}
                """
            )

            time.sleep(1.5)

            # =================================================
            # Step5：绘图
            # =================================================

            fig, ax = plt.subplots(figsize=(10, 8))

            # 绘制节点
            for name, p in POS.items():

                ax.scatter(
                    p[0],
                    p[1],
                    s=450,
                    color='skyblue',
                    edgecolors='black'
                )

                ax.text(
                    p[0],
                    p[1]-0.4,
                    name,
                    fontsize=11,
                    ha='center',
                    fontweight='bold'
                )

            # -------------------------------------------------
            # 绘制历史路径
            # -------------------------------------------------

            for path in st.session_state.history_path:

                draw_manhattan_path(
                    ax,
                    POS[path[0]],
                    POS[path[1]],
                    color='gray'
                )

            # -------------------------------------------------
            # 当前路径高亮
            # -------------------------------------------------

            draw_manhattan_path(
                ax,
                POS[st.session_state.current_loc],
                POS[best_pkg['loc']],
                color='red'
            )

            # 当前派送员位置
            ax.scatter(
                POS[best_pkg['loc']][0],
                POS[best_pkg['loc']][1],
                s=700,
                color='orange',
                edgecolors='black',
                zorder=5
            )

            ax.set_xlim(-1, 11)

            ax.set_ylim(3, 14)

            ax.grid(True, linestyle=':')

            ax.set_title(
                f"""
                BUPT Campus EDF Routing
                Current Time = {st.session_state.current_time} min
                """,
                fontsize=15
            )

            map_placeholder.pyplot(fig)

            # =================================================
            # Step6：更新状态
            # =================================================

            start_loc = st.session_state.current_loc

            end_loc = best_pkg['loc']

            st.session_state.history_path.append(
                (start_loc, end_loc)
            )

            st.session_state.current_time += (
                best_pkg['distance'] + 1
            )

            st.session_state.current_loc = end_loc

            # 删除已完成包裹
            for pkg in st.session_state.pending_pool:

                if pkg['id'] == best_pkg['id']:

                    st.session_state.pending_pool.remove(pkg)

                    break

            # =================================================
            # Step7：日志
            # =================================================

            st.session_state.logs.append(
                f"""
                ✅ 完成配送:
                {best_pkg['id']}
                -> {best_pkg['loc']}
                | DDL={best_pkg['deadline']}
                | 距离={best_pkg['distance']}
                | 当前总时间={st.session_state.current_time}
                """
            )

            time.sleep(1.5)

        st.balloons()

# =========================================================
# 10. 排序日志区域
# =========================================================

with col_sort:

    st.subheader("🧠 贪心排序动态过程")

    if st.session_state.sort_logs:

        for log in st.session_state.sort_logs[::-1]:

            st.info(log)

    else:

        st.write("暂无动态插入记录")

# =========================================================
# 11. 配送日志
# =========================================================

with col_log:

    st.subheader("📜 配送日志")

    if st.session_state.logs:

        for log in st.session_state.logs[::-1]:

            st.success(log)

    else:

        st.write("暂无配送记录")