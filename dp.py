import streamlit as st
import pandas as pd
import numpy as np
import time

# --- 数据准备 (使用前述20间教室数据) ---
raw_data = {
    "教室": ["教三-101", "创新楼-302", "教四-202", "教一-303", "主楼-502", "教四-410", "创新楼-105", "图书馆-1F", "主楼-210"],
    "成本": [35, 35, 30, 28, 32, 18, 25, 40, 26],
    "价值": [98, 92, 90, 86, 84, 82, 80, 78, 75],
    "评分": [98, 92, 90, 86, 84, 82, 80, 78, 75]
}
df = pd.DataFrame(raw_data)

# --- 页面配置 ---
st.set_page_config(page_title="北邮智慧校园预算分配决策系统", layout="wide")
st.title("🏛️ 场景二：动态规划“决策现场”实时演示")
st.markdown("---")

with st.sidebar:
    st.header("🎛️ 演示参数")
    W = st.slider("年度总预算 (万元)", 20 , 200, 150)
    beta = st.slider("权重系数 (价值 vs 评分)", 0.0, 1.0, 0.5)
    speed = st.slider("决策思考速度", 0.1, 2.0, 0.5)

# --- 算法逻辑 ---
if st.button("🚀 启动算法：开始逐一审批升级申请"):
    n = len(df)
    v_comb = [round(beta * v + (1 - beta) * s, 1) for v, s in zip(df["价值"], df["评分"])]
    costs = df["成本"].tolist()
    
    dp = np.zeros((n + 1, W + 1))
    
    # 动态展示区域
    col_visual, col_table = st.columns([1, 1])
    
    with col_visual:
        st.subheader("💡 专家委员会决策中...")
        decision_box = st.empty()
        compare_metrics = st.empty()

    with col_table:
        st.subheader("📊 动态规划表 (部分预算节点)")
        table_place = st.empty()

    # 模拟 DP 填充过程
    for i in range(1, n + 1):
        name = df["教室"][i-1]
        c_i = costs[i-1]
        v_i = v_comb[i-1]
        
        # 挑选几个关键预算点进行表格展示，避免表格过宽
        sample_budgets = list(range(0, W + 1, max(1, W // 8)))
        if W not in sample_budgets: sample_budgets.append(W)
        
        for w in range(1, W + 1):
            if c_i <= w:
                # 状态转移：对比选与不选
                option_ignore = dp[i-1][w]
                option_accept = dp[i-1][w - c_i] + v_i
                dp[i][w] = max(option_ignore, option_accept)
            else:
                dp[i][w] = dp[i-1][w]
        
        # 视觉演示更新
        with col_visual:
            decision_box.info(f"**当前审批项目：{name}**\n\n所需预算: `{c_i}` 万 | 综合评估分: `{v_i}`")
            compare_metrics.status(f"决策逻辑分析：\n\n 如果选该教室，价值将达到 {dp[i-1][w - c_i] + v_i if c_i <= W else '预算不足'}\n\n 如果不选，维持 {dp[i-1][W]}")
        
        # 表格更新
        sub_dp = pd.DataFrame(dp[:i+1, sample_budgets], 
                              columns=[f"{b}万" for b in sample_budgets],
                              index=["初始"] + df["教室"].tolist()[:i])
        table_place.dataframe(sub_dp.style.highlight_max(axis=0))
        
        time.sleep(speed)

    st.success("🎉 全局预算分配计算完成！")

    # --- 决策回溯演示 ---
    st.markdown("---")
    st.subheader("🔍 最终决策链路回溯 (Backtracking)")
    
    res_w = W
    selected = []
    
    path_col1, path_col2 = st.columns(2)
    for i in range(n, 0, -1):
        if dp[i][res_w] != dp[i-1][res_w]:
            item = df.iloc[i-1]
            path_col1.write(f"✅ **确认升级**：{item['教室']} (利用其在预算 {res_w} 万时的最优子结构)")
            res_w -= costs[i-1]
            selected.append(item)
        else:
            path_col2.write(f"⏭️ **暂缓升级**：{df['教室'][i-1]} (不满足全局最优组合)")


    st.write("### 🏆 最终最优分配方案清单")
    st.table(pd.DataFrame(selected))