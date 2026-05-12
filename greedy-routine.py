import pandas as pd

# 1. 初始化距离矩阵 (单位: 分钟)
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

def dynamic_greedy_delivery(initial_packages, event_stream):
    """
    event_stream: 字典，key为时间点，value为在该时间新到达的包裹列表
    """
    current_loc = "北门"
    current_time = 0
    delivered_count =0
    route = []
    pending_pkgs = initial_packages.copy()
    
    # 模拟派送过程
    while pending_pkgs or any(t > current_time for t in event_stream):
        # 1. 检查此时刻是否有新包裹到达
        for arrival_time, new_pkgs in list(event_stream.items()):
            if arrival_time <= current_time:
                pending_pkgs.extend(new_pkgs)
                del event_stream[arrival_time] # 已加入待办，移除事件

        best_pkg = None
        min_dist = float('inf')

        # 2. 在当前所有待办中进行动态贪心选择
        for pkg in pending_pkgs:
            travel_time = df_dist.loc[current_loc, pkg['loc']]
            if current_time + travel_time <= pkg['deadline']:
                if travel_time < min_dist:
                    min_dist = travel_time
                    best_pkg = pkg
        
        if best_pkg:
            current_time += min_dist
            route.append(f"{best_pkg['id']}(时间:{current_time:.1f})")
            current_time += 1 # 卸货耗时
            current_loc = best_pkg['loc']
            pending_pkgs.remove(best_pkg)
            delivered_count += 1
        else:
            # 若当前无包裹可送，但未来仍有新包裹，则时间推进（模拟等待）
            if event_stream:
                current_time = min(event_stream.keys())
            else:
                break
                
    return route, delivered_count
# 测试数据
test_packages = [
    {'id': 'P01', 'loc': '学二十九', 'deadline': 10},
    {'id': 'P02', 'loc': '学四', 'deadline': 20},
    {'id': 'P03', 'loc': '学八', 'deadline': 12},
    {'id': 'P04', 'loc': '学一', 'deadline': 30}
]

route, count = dynamic_greedy_delivery(test_packages, {})
print(f"成功派送路径: {' -> '.join(route)}")
print(f"准时送达总数: {count}")