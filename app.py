# import streamlit as st
# import numpy as np
# import matplotlib.pyplot as plt
# import random
# import math
# import pandas as pd
# import json
# import io

# # ==============================================================================
# # 
# # ==============================================================================
# st.set_page_config(page_title="VRPTW Optimization - Hard Constraints", layout="wide", page_icon="🚛")

# st.markdown("""
# <style>
#     /* 1. Nền tổng thể dịu hơn (Xám xanh nhạt - Off-white) */
#     .stApp {
#         background-color: #1f545d;
#     }

#     /* 2. Style cho Metric Box (Thẻ chỉ số) */
#     div[data-testid="stMetric"] {
#         background-color: #0c616e; /* Nền thẻ màu trắng */
#         padding: 15px;
#         border-radius: 10px;
#         box-shadow: 0 4px 6px rgba(0,0,0,0.05); /* Bóng đổ nhẹ tạo chiều sâu */
#         border: 1px solid #e0e0e0;
#     }

#     /* 3. Style riêng cho các khối cảnh báo Error/Success tự tạo */
#     .metric-container-error {
#         border-left: 5px solid #ff4b4b !important;
#         background-color: #fff5f5 !important;
#         padding: 10px;
#         border-radius: 5px;
#         margin-bottom: 10px;
#         box-shadow: 0 2px 4px rgba(0,0,0,0.05);
#     }
    
#     /* 4. Style cho List Lộ trình */
#     .route-step-card {
#         padding: 12px;
#         border-radius: 8px;
#         margin-bottom: 8px;
#         border: 1px solid #eee;
#         box-shadow: 0 1px 3px rgba(0,0,0,0.05);
#         font-family: monospace; 
#         font-size: 0.9rem;
#     }
    
#     /* Màu sắc từng bước đi */
#     .step-start {
#         background-color: #e6fffa; 
#         border-left: 4px solid #00b894;
#         color: #00634d;
#     }
#     .step-customer {
#         background-color: #ffffff; 
#         border-left: 4px solid #0984e3; 
#         color: #2d3436;
#     }
#     .step-end {
#         background-color: #fff0f0; 
#         border-left: 4px solid #d63031;
#         color: #c0392b;
#     }
    
#     /* Mũi tên */
#     .route-arrow {
#         color: #b2bec3;
#         font-size: 0.8rem;
#         margin: 4px 0 4px 15px;
#     }
# </style>
# """, unsafe_allow_html=True)

# st.title("🚛 VRPTW Solver: Hard Constraints Logic")
# st.markdown("Hệ thống tối ưu hóa lộ trình xe với ràng buộc cứng (Tự động cắt xe khi vi phạm).")

# # ==============================================================================
# # 2. QUẢN LÝ DỮ LIỆU (DATA MANAGER) -
# # ==============================================================================

# class SolomonDataManager:
#     def __init__(self, config_file, link_file, node_file):
#         # Vẫn nhận 3 tham số file upload như yêu cầu của bạn
#         self.config = self.load_config(config_file)
#         self.nodes_df = self.load_nodes(node_file)
#         self.num_nodes = len(self.nodes_df)
        
#         # --- QUAN TRỌNG: Dùng hàm calculate_distance_matrix (Euclidean) ---
#         # Code của bạn tự tính khoảng cách, không dùng file link
#         self.dist_matrix, self.time_matrix = self.calculate_distance_matrix()
        
#         self.demands = self.nodes_df["DEMAND"].values
#         self.ready_time = self.nodes_df["READYTIME"].values
#         self.due_date = self.nodes_df["DUEDATE"].values
#         self.service_time = self.nodes_df["SERVICETIME"].values
#         self.coords = self.nodes_df[["XCOORD", "YCOORD"]].values

#     def load_config(self, file_obj):
#         return json.load(file_obj)

#     def load_nodes(self, file_obj):
#         df = pd.read_excel(file_obj)
#         df.columns = [c.strip().replace(".", "").upper() for c in df.columns]
        
#         # Logic chèn Depot của bạn
#         if not df.empty and df.iloc[0]['DEMAND'] > 0:
#             st.warning("...")
#             depot_row = pd.DataFrame([{
#                 'NO': 0, 'XCOORD': 40, 'YCOORD': 50, 'DEMAND': 0,
#                 'READYTIME': 0, 'DUEDATE': 1236, 'SERVICETIME': 0
#             }])
#             df = pd.concat([depot_row, df], ignore_index=True)
#         return df

#     def calculate_distance_matrix(self):
#         # Logic tính Euclidean distance của bạn
#         n_nodes = self.num_nodes
#         coords = self.nodes_df[["XCOORD", "YCOORD"]].values
#         dist_mat = np.zeros((n_nodes, n_nodes))
#         time_mat = np.zeros((n_nodes, n_nodes))
#         for i in range(n_nodes):
#             for j in range(n_nodes):
#                 if i != j:
#                     d = np.linalg.norm(coords[i] - coords[j])
#                     dist_mat[i][j] = d
#                     time_mat[i][j] = d 
#         return dist_mat, time_mat

# # ==============================================================================
# # 3. MÔ HÌNH VRPTW (HARD CONSTRAINTS) - 
# # ==============================================================================

# class VRPTWModel:
#     def __init__(self, data_manager):
#         self.data = data_manager
#         self.vehicle_cap = self.data.config['fleet']['vehicle_capacity']
#         self.max_vehicles = 25 
#         self.num_customers = self.data.num_nodes - 1
        
#         # TRỌNG SỐ PHẠT (Theo code bạn gửi)
#         self.penalty_weight = 1000      
#         self.limit_penalty = 100000   
#         self.cap_penalty = 100000       
#         self.tw_penalty = 5000         

#     def calculate_fitness(self, solution):
#         total_dist = 0.0
#         vehicle_count = 1
#         time_violations = 0
#         cap_violations = 0
        
#         current_load = 0.0
#         current_time = 0.0
#         last_node = 0
        
#         for customer in solution:
#             cust_idx = int(customer)
#             d = self.data.demands[cust_idx]
            
#             if d > self.vehicle_cap: cap_violations += 1
            
#             dist_leg = self.data.dist_matrix[last_node][cust_idx]
#             time_leg = self.data.time_matrix[last_node][cust_idx]
            
#             arrival_time = current_time + self.data.service_time[last_node] + time_leg
#             start_service = max(arrival_time, self.data.ready_time[cust_idx])
            
#             # --- LOGIC CỨNG CỦA BẠN: CẮT XE NẾU VI PHẠM ---
#             is_overload = (current_load + d > self.vehicle_cap)
#             time_to_depot = self.data.time_matrix[cust_idx][0]
#             arrival_depot = start_service + self.data.service_time[cust_idx] + time_to_depot
#             is_depot_late = (arrival_depot > self.data.due_date[0])
#             is_customer_late = (start_service > self.data.due_date[cust_idx])
            
#             if (not is_overload) and (not is_depot_late) and (not is_customer_late):
#                 total_dist += dist_leg
#                 current_load += d
#                 current_time = start_service
#                 last_node = cust_idx
#             else:
#                 total_dist += self.data.dist_matrix[last_node][0] 
#                 vehicle_count += 1
                
#                 dist_new = self.data.dist_matrix[0][cust_idx]
#                 time_new = self.data.time_matrix[0][cust_idx]
                
#                 total_dist += dist_new
#                 current_load = d
#                 arrival_time = 0 + 0 + time_new 
#                 start_service = max(arrival_time, self.data.ready_time[cust_idx])
                
#                 if start_service > self.data.due_date[cust_idx]:
#                     time_violations += 1
                
#                 current_time = start_service
#                 last_node = cust_idx
                
#         total_dist += self.data.dist_matrix[last_node][0]
        
#         cost = total_dist 
#         cost += time_violations * self.tw_penalty
#         cost += cap_violations * self.cap_penalty
        
#         if vehicle_count > self.max_vehicles:
#             extra = vehicle_count - self.max_vehicles
#             cost += extra * self.limit_penalty
#         else:
#             cost += vehicle_count * self.penalty_weight
            
#         return cost

#     def get_solution_metrics(self, solution):

#         vehicle_count = 1
#         time_violations = 0
#         cap_violations = 0
#         current_load = 0.0
#         current_time = 0.0
#         last_node = 0
        
#         for customer in solution:
#             cust_idx = int(customer)
#             d = self.data.demands[cust_idx]
#             if d > self.vehicle_cap: cap_violations += 1
            
#             time_leg = self.data.time_matrix[last_node][cust_idx]
#             arrival_time = current_time + self.data.service_time[last_node] + time_leg
#             start_service = max(arrival_time, self.data.ready_time[cust_idx])
            
#             is_overload = (current_load + d > self.vehicle_cap)
#             time_to_depot = self.data.time_matrix[cust_idx][0]
#             arrival_depot = start_service + self.data.service_time[cust_idx] + time_to_depot
#             is_depot_late = (arrival_depot > self.data.due_date[0])
#             is_customer_late = (start_service > self.data.due_date[cust_idx])
            
#             if (not is_overload) and (not is_depot_late) and (not is_customer_late):
#                 current_load += d
#                 current_time = start_service
#                 last_node = cust_idx
#             else:
#                 vehicle_count += 1
#                 time_new = self.data.time_matrix[0][cust_idx]
#                 current_load = d
#                 arrival_time = 0 + 0 + time_new 
#                 start_service = max(arrival_time, self.data.ready_time[cust_idx])
                
#                 if start_service > self.data.due_date[cust_idx]:
#                     time_violations += 1
#                 current_time = start_service
#                 last_node = cust_idx
        
#         veh_violation = max(0, vehicle_count - self.max_vehicles)

#         return {
#             "total_vehicles": vehicle_count,
#             "max_vehicle_limit": self.max_vehicles,
#             "vehicle_limit_violations": veh_violation,
#             "tw_violations": time_violations,
#             "cap_violations": cap_violations
#         }

# # ==============================================================================
# # 4. THUẬT TOÁN (SA & KOA) 
# # ==============================================================================

# def decode_random_key(continuous_pos):
#     return np.argsort(continuous_pos) + 1 

# def get_neighbor_sa(solution):
#     new_sol = solution.copy()
#     n = len(new_sol)
#     if n < 2: return new_sol
#     if random.random() < 0.3:
#         i, j = random.sample(range(n), 2)
#         new_sol[i], new_sol[j] = new_sol[j], new_sol[i]
#     else:
#         i, j = sorted(random.sample(range(n), 2))
#         new_sol[i:j+1] = new_sol[i:j+1][::-1]
#     return new_sol

# def run_sa(model, initial_sol, max_iter=100, T_ini=5000, alpha=0.95):
#     current_sol = initial_sol.copy()
#     current_cost = model.calculate_fitness(current_sol)
#     best_sol = current_sol.copy()
#     best_cost = current_cost
#     T = T_ini
#     history = [current_cost] 
#     L_max = 50 
    
#     progress_bar = st.progress(0)
#     for it in range(max_iter - 1):
#         for _ in range(L_max):
#             new_sol = get_neighbor_sa(current_sol)
#             new_cost = model.calculate_fitness(new_sol)
#             delta = new_cost - current_cost
#             if delta < 0 or random.random() < math.exp(-delta / (T + 1e-9)):
#                 current_sol = new_sol
#                 current_cost = new_cost
#                 if new_cost < best_cost:
#                     best_cost = new_cost
#                     best_sol = new_sol.copy()
#         history.append(best_cost)
#         T *= alpha
#         if it % 10 == 0:
#             progress_bar.progress((it + 1) / max_iter, text=f"SA Iteration {it}")
#     progress_bar.empty()
#     metrics = model.get_solution_metrics(best_sol)
#     return best_cost, best_sol, history, metrics

# def run_koa_physics(model, input_population, max_iter=100):
#     X = np.array([ind.copy() for ind in input_population])
#     pop_size = len(X)
#     dim = model.num_customers
#     fitness = np.zeros(pop_size)
#     best_discrete_sols = []
    
#     for i in range(pop_size):
#         perm = decode_random_key(X[i])
#         fit = model.calculate_fitness(perm)
#         fitness[i] = fit
#         best_discrete_sols.append(perm)
        
#     best_idx = np.argmin(fitness)
#     Sun_Pos = X[best_idx].copy()
#     Sun_Score = fitness[best_idx]
#     Sun_Sol_Discrete = best_discrete_sols[best_idx].copy()
#     history = [Sun_Score]
    
#     progress_bar = st.progress(0)
#     for t in range(max_iter - 1):
#         h = random.random()
#         R = np.zeros(pop_size)
#         for i in range(pop_size):
#             R[i] = np.linalg.norm(Sun_Pos - X[i])
#         if np.max(R) != 0:
#             R_norm = (R - np.min(R)) / (np.max(R) - np.min(R) + 1e-10)
#         else:
#             R_norm = R
#         G = np.exp(-20.0 * (t / max_iter))
        
#         for i in range(pop_size):
#             if i == best_idx: continue 
#             r1 = random.random()
#             U1 = (np.random.rand(dim) < 0.5) * 2 - 1
#             direction = (Sun_Pos - X[i])
#             if R_norm[i] < 0.5:
#                 X[i] = X[i] + h * (r1 * direction) + G * direction
#             else:
#                 X[i] = X[i] + U1 * direction
#             X[i] = np.clip(X[i], 0, 1)
#             perm = decode_random_key(X[i])
#             new_fit = model.calculate_fitness(perm)
#             if new_fit < fitness[i]:
#                 fitness[i] = new_fit
#                 best_discrete_sols[i] = perm
#                 if new_fit < Sun_Score:
#                     Sun_Score = new_fit
#                     Sun_Pos = X[i].copy()
#                     Sun_Sol_Discrete = perm.copy()
#                     best_idx = i
#         history.append(Sun_Score)
#         if t % 10 == 0:
#             progress_bar.progress((t + 1) / max_iter, text=f"KOA Iteration {t}")
#     progress_bar.empty()
#     metrics = model.get_solution_metrics(Sun_Sol_Discrete)
#     return Sun_Score, Sun_Sol_Discrete, history, metrics

# # ==============================================================================
# # 5. UI HELPERS & EXPORTS (CHUYỂN ĐỔI SANG STREAMLIT)
# # ==============================================================================

# def generate_json_report(sa_metrics, sa_cost, koa_metrics, koa_cost, vehicle_cap):
#     data = {
#         "problem_info": {
#             "vehicle_capacity_limit": vehicle_cap,
#             "max_vehicle_allowed": sa_metrics["max_vehicle_limit"]
#         },
#         "algorithms_performance": {
#             "SA": {
#                 "total_cost": sa_cost,
#                 "vehicles_used": sa_metrics["total_vehicles"],
#                 "violations_summary": {
#                     "vehicle_limit_exceeded": sa_metrics["vehicle_limit_violations"],
#                     "time_window_violations": sa_metrics["tw_violations"],
#                     "capacity_violations": sa_metrics["cap_violations"]
#                 }
#             },
#             "KOA": {
#                 "total_cost": koa_cost,
#                 "vehicles_used": koa_metrics["total_vehicles"],
#                 "violations_summary": {
#                     "vehicle_limit_exceeded": koa_metrics["vehicle_limit_violations"],
#                     "time_window_violations": koa_metrics["tw_violations"],
#                     "capacity_violations": koa_metrics["cap_violations"]
#                 }
#             }
#         }
#     }
#     return json.dumps(data, indent=4, ensure_ascii=False)

# def create_solution_dataframe(model, solution, algo_name):
#     # Logic tạo bảng chuyển thành hàm trả về DataFrame
#     rows = []
#     vehicle_id = 1
#     current_load = 0
#     current_time = 0
#     last_node = 0
    
#     rows.append({"Algorithm": algo_name, "Vehicle": vehicle_id, "Step": "Start", "Node_ID": 0, "Type": "Depot", "Load_After": 0, "Arrival": 0, "Distance_Leg": 0})

#     for customer in solution:
#         cust_idx = int(customer)
#         d = model.data.demands[cust_idx]
#         dist_leg = model.data.dist_matrix[last_node][cust_idx]
#         time_leg = model.data.time_matrix[last_node][cust_idx]
#         arrival_time = current_time + model.data.service_time[last_node] + time_leg
#         start_service = max(arrival_time, model.data.ready_time[cust_idx])
        
#         is_overload = (current_load + d > model.vehicle_cap)
#         time_to_depot = model.data.time_matrix[cust_idx][0]
#         is_depot_late = (start_service + model.data.service_time[cust_idx] + time_to_depot > model.data.due_date[0])
#         is_customer_late = (start_service > model.data.due_date[cust_idx])
        
#         if (not is_overload) and (not is_depot_late) and (not is_customer_late):
#             current_load += d
#             current_time = start_service
#             last_node = cust_idx
#             rows.append({"Algorithm": algo_name, "Vehicle": vehicle_id, "Step": "Visit", "Node_ID": cust_idx, "Type": "Customer", "Load_After": current_load, "Arrival": arrival_time, "Distance_Leg": dist_leg})
#         else:
#             rows.append({"Algorithm": algo_name, "Vehicle": vehicle_id, "Step": "End", "Node_ID": 0, "Type": "Depot", "Load_After": current_load, "Arrival": current_time + model.data.service_time[last_node] + model.data.time_matrix[last_node][0], "Distance_Leg": model.data.dist_matrix[last_node][0]})
#             vehicle_id += 1
#             current_load = d
#             dist_leg = model.data.dist_matrix[0][cust_idx]
#             time_leg = model.data.time_matrix[0][cust_idx]
#             arrival_time = 0 + 0 + time_leg
#             start_service = max(arrival_time, model.data.ready_time[cust_idx])
#             current_time = start_service
#             last_node = cust_idx
#             rows.append({"Algorithm": algo_name, "Vehicle": vehicle_id, "Step": "Start", "Node_ID": 0, "Type": "Depot", "Load_After": 0, "Arrival": 0, "Distance_Leg": 0})
#             rows.append({"Algorithm": algo_name, "Vehicle": vehicle_id, "Step": "Visit", "Node_ID": cust_idx, "Type": "Customer", "Load_After": current_load, "Arrival": arrival_time, "Distance_Leg": dist_leg})

#     rows.append({"Algorithm": algo_name, "Vehicle": vehicle_id, "Step": "End", "Node_ID": 0, "Type": "Depot", "Load_After": current_load, "Arrival": current_time + model.data.service_time[last_node] + model.data.time_matrix[last_node][0], "Distance_Leg": model.data.dist_matrix[last_node][0]})
#     return pd.DataFrame(rows)

# def plot_solution_on_ax(model, solution, title, ax):

#     routes = []
#     current_route = []
#     current_load = 0; last_node = 0; current_time = 0
#     for cust in solution:
#         cust_idx = int(cust); d = model.data.demands[cust_idx]
#         time_leg = model.data.time_matrix[last_node][cust_idx]
#         arrival = current_time + model.data.service_time[last_node] + time_leg
#         start = max(arrival, model.data.ready_time[cust_idx])
#         is_overload = (current_load + d > model.vehicle_cap)
#         time_to_depot = model.data.time_matrix[cust_idx][0]
#         is_depot_late = (start + model.data.service_time[cust_idx] + time_to_depot > model.data.due_date[0])
#         is_customer_late = (start > model.data.due_date[cust_idx])
        
#         if (not is_overload) and (not is_depot_late) and (not is_customer_late):
#             current_route.append(cust_idx)
#             current_load += d; current_time = start; last_node = cust_idx
#         else:
#             if current_route: routes.append(current_route)
#             current_route = [cust_idx]
#             current_load = d; last_node = cust_idx
#             time_leg = model.data.time_matrix[0][cust_idx]
#             current_time = max(time_leg, model.data.ready_time[cust_idx])
#     if current_route: routes.append(current_route)

#     coords = model.data.coords
#     ax.scatter(coords[0,0], coords[0,1], c='red', marker='*', s=200, label='Depot', zorder=10)
#     ax.scatter(coords[1:,0], coords[1:,1], c='blue', s=30, alpha=0.6)
#     colors = plt.cm.rainbow(np.linspace(0, 1, len(routes)))
#     for route, color in zip(routes, colors):
#         path_nodes = [0] + route + [0]
#         path_coords = coords[path_nodes]
#         ax.plot(path_coords[:,0], path_coords[:,1], c=color, linewidth=1.5, alpha=0.8)
#     ax.set_title(title); ax.grid(True, alpha=0.3)

# def show_metrics_card(metrics, max_vehicles):
#     c1, c2, c3 = st.columns(3)
#     v_count = metrics['total_vehicles']
#     limit_viol = metrics['vehicle_limit_violations']
    
#     # Hiển thị đẹp theo phong cách Dashboard
#     if limit_viol > 0:
#         c1.markdown(f"""
#         <div class="metric-container-error">
#             <p style="margin:0; color:#666;">🚌 Số xe sử dụng</p>
#             <h2 style="margin:0; color:#d63031;">{v_count}</h2>
#             <p style="margin:0; font-size:0.8rem; color:#d63031;">⚠️ Vượt giới hạn ({limit_viol})</p>
#         </div>""", unsafe_allow_html=True)
#     else:
#         c1.metric("🚌 Số xe sử dụng", v_count, "Trong giới hạn")

#     c2.metric("⏰ Vi phạm Time", metrics['tw_violations'], "Hard Constraints")
#     c3.metric("📦 Vi phạm Tải", metrics['cap_violations'], "Hard Constraints")

# def show_route_list(df_route):
#     # Hiển thị list view màu mè đẹp mắt
#     vehicles = df_route['Vehicle'].unique()
#     for v_id in vehicles:
#         v_data = df_route[df_route['Vehicle'] == v_id]
#         with st.expander(f"🚛 **Xe số {v_id}** (Quãng đường: {v_data['Distance_Leg'].sum():.1f})"):
#             for _, row in v_data.iterrows():
#                 step_type = row['Type']
#                 if step_type == 'Depot' and row['Step'] == 'Start':
#                     st.markdown(f'<div class="route-step-card step-start"><b>🟢 KHỞI HÀNH</b><br>Lúc: 0.0</div>', unsafe_allow_html=True)
#                 elif step_type == 'Customer':
#                     st.markdown(f'<div class="route-arrow">⬇️ <i>Đi {row["Distance_Leg"]:.1f} km</i></div>', unsafe_allow_html=True)
#                     st.markdown(f'<div class="route-step-card step-customer"><b>🏠 KHÁCH {row["Node_ID"]}</b><br>Đến: <b>{row["Arrival"]:.1f}</b> | Tải: {row["Load_After"]}</div>', unsafe_allow_html=True)
#                 elif step_type == 'Depot' and row['Step'] == 'End':
#                     st.markdown(f'<div class="route-arrow">⬇️ <i>Về {row["Distance_Leg"]:.1f} km</i></div>', unsafe_allow_html=True)
#                     st.markdown(f'<div class="route-step-card step-end"><b>🔴 KẾT THÚC</b><br>Tổng giờ: <b>{row["Arrival"]:.1f}</b></div>', unsafe_allow_html=True)

# # ==============================================================================
# # 6. GIAO DIỆN CHÍNH (MAIN APP)
# # ==============================================================================

# with st.sidebar:
#     st.header("1. Upload Dữ liệu")
#     config_file = st.file_uploader("Config (JSON)", type=['json'])
#     node_file = st.file_uploader("Node Data (Excel)", type=['xlsx'])
#     link_file = st.file_uploader("Link Data (CSV)", type=['csv']) # Vẫn hiển thị cho đủ 3 file
    
#     st.divider()
#     st.header("2. Tham số")
#     iter_num = st.number_input("Iterations", min_value=10, max_value=5000, value=200, step=50)
#     pop_size = st.number_input("Population KOA", min_value=10, max_value=200, value=50, step=10)
#     st.divider()
#     run_btn = st.button("🚀 Chạy Tối Ưu Hóa", type="primary")

# if run_btn:
#     if config_file and node_file and link_file:
#         try:
#             with st.spinner('Đang xử lý dữ liệu...'):
#                 # NHẬN ĐỦ 3 FILE, NHƯNG DATA MANAGER SẼ TỰ TÍNH KHOẢNG CÁCH EUCLIDEAN BÊN TRONG
#                 data_mgr = SolomonDataManager(config_file, link_file, node_file)
#                 model = VRPTWModel(data_mgr)
            
#             st.success(f"✅ Đã tải dữ liệu! {data_mgr.num_nodes} Nodes | Capacity: {model.vehicle_cap}")

#             # Init Pop
#             dim = model.num_customers
#             initial_pop_continuous = np.random.rand(pop_size, dim)
#             init_fitnesses = [model.calculate_fitness(decode_random_key(ind)) for ind in initial_pop_continuous]
#             best_init_idx = np.argmin(init_fitnesses)
#             best_init_perm_for_SA = decode_random_key(initial_pop_continuous[best_init_idx])

#             c1, c2 = st.columns(2)
#             # SA
#             with c1:
#                 st.subheader("🔥 Simulated Annealing")
#                 with st.spinner('Running SA...'):
#                     sa_cost, sa_route, sa_hist, sa_metrics = run_sa(model, best_init_perm_for_SA, max_iter=iter_num)
#                 show_metrics_card(sa_metrics, model.max_vehicles)
#                 st.metric("Chi phí (Cost)", f"{sa_cost:,.0f}")
            
#             # KOA
#             with c2:
#                 st.subheader("🌌 Kepler Optimization")
#                 with st.spinner('Running KOA...'):
#                     koa_cost, koa_route, koa_hist, koa_metrics = run_koa_physics(model, initial_pop_continuous, max_iter=iter_num)
#                 show_metrics_card(koa_metrics, model.max_vehicles)
#                 st.metric("Chi phí (Cost)", f"{koa_cost:,.0f}")

#             st.divider()
            
#             # JSON REPORT GENERATION (NÚT TẢI BÁO CÁO NHƯ ẢNH BẠN MUỐN)
#             json_str = generate_json_report(sa_metrics, sa_cost, koa_metrics, koa_cost, model.vehicle_cap)
#             st.download_button(
#                 label="📄 Tải Báo Cáo JSON (Violation Report)",
#                 data=json_str,
#                 file_name="violation_report.json",
#                 mime="application/json",
#                 type="primary" 
#             )

#             # TABS HIỂN THỊ
#             t1, t2, t3 = st.tabs(["📊 Biểu đồ", "📜 Lộ trình SA", "📜 Lộ trình KOA"])
#             with t1:
#                 # Vẽ biểu đồ 2x2 giống code gốc của bạn
#                 fig, axes = plt.subplots(2, 2, figsize=(16, 12))
                
#                 # 1. Hội tụ
#                 axes[0,0].plot(sa_hist, label='SA', color='red', linestyle='--')
#                 axes[0,0].plot(koa_hist, label='KOA', color='green')
#                 axes[0,0].set_title(f'Biểu đồ hội tụ')
#                 axes[0,0].set_ylabel('Tổng chi phí')
#                 axes[0,0].legend(); axes[0,0].grid(True)
                
#                 # 2. Số xe (Bar chart)
#                 vehs = [sa_metrics['total_vehicles'], koa_metrics['total_vehicles']]
#                 bars = axes[0,1].bar(['SA', 'KOA'], vehs, color=['red', 'green'])
#                 axes[0,1].bar_label(bars, fmt='%.0f', padding=3, fontweight='bold', fontsize=12)
#                 axes[0,1].axhline(y=25, color='blue', linestyle='--', label='Limit (25)')
#                 axes[0,1].set_title('So sánh Số Xe Sử Dụng'); axes[0,1].legend()

#                 # 3 & 4. Map
#                 plot_solution_on_ax(model, sa_route, f"SA Map (Cost: {sa_cost:,.0f} | {sa_metrics['total_vehicles']} xe)", axes[1,0])
#                 plot_solution_on_ax(model, koa_route, f"KOA Map (Cost: {koa_cost:,.0f} | {koa_metrics['total_vehicles']} xe)", axes[1,1])
                
#                 st.pyplot(fig)

#             with t2:
#                 df_sa = create_solution_dataframe(model, sa_route, "SA")
#                 show_route_list(df_sa)
#                 st.download_button("📥 Tải CSV SA", df_sa.to_csv(index=False).encode('utf-8'), "solution_SA.csv", "text/csv")
            
#             with t3:
#                 df_koa = create_solution_dataframe(model, koa_route, "KOA")
#                 show_route_list(df_koa)
#                 st.download_button("📥 Tải CSV KOA", df_koa.to_csv(index=False).encode('utf-8'), "solution_KOA.csv", "text/csv")

#         except Exception as e:
#             st.error(f"Lỗi hệ thống: {e}")
#     else:
#         st.info("👈 Vui lòng tải lên đủ 3 file: Config, Nodes, và Links.")

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

from core.data_manager import SolomonDataManager
from core.model import VRPTWModel
from algorithms.sa import run_sa
from algorithms.koa import run_koa_physics
from utils.helpers import decode_random_key, generate_json_report
from utils.visualization import show_metrics_card, show_route_list, plot_solution_on_ax, create_solution_dataframe

# ================= UI CONFIG =================
st.set_page_config(page_title="VRPTW Optimization", layout="wide", page_icon="🚛")

st.title("🚛 VRPTW Solver: Hard Constraints")
st.markdown("Tối ưu hóa lộ trình xe với ràng buộc cứng")

# ================= SIDEBAR =================
with st.sidebar:
    st.header("Upload dữ liệu")
    config_file = st.file_uploader("Config", type=['json'])
    node_file = st.file_uploader("Nodes", type=['xlsx'])
    link_file = st.file_uploader("Links", type=['csv'])

    st.divider()

    iter_num = st.number_input("Iterations", 10, 5000, 200)
    pop_size = st.number_input("Population", 10, 200, 50)

    run_btn = st.button("🚀 Run")

# ================= MAIN =================
if run_btn:

    if not (config_file and node_file and link_file):
        st.warning("Upload đủ 3 file")
        st.stop()

    try:
        with st.spinner("Loading data..."):
            data_mgr = SolomonDataManager(config_file, link_file, node_file)
            model = VRPTWModel(data_mgr)

        st.success(f"Loaded {data_mgr.num_nodes} nodes")

        # INIT
        dim = model.num_customers
        pop = np.random.rand(pop_size, dim)

        fitness = [model.calculate_fitness(decode_random_key(ind)) for ind in pop]
        best_init = decode_random_key(pop[np.argmin(fitness)])

        # ================= RUN =================
        c1, c2 = st.columns(2)

        with c1:
            st.subheader("🔥 SA")
            sa_cost, sa_route, sa_hist, sa_metrics = run_sa(model, best_init, iter_num)
            show_metrics_card(sa_metrics, model.max_vehicles)
            st.metric("Cost", f"{sa_cost:,.0f}")

        with c2:
            st.subheader("🌌 KOA")
            koa_cost, koa_route, koa_hist, koa_metrics = run_koa_physics(model, pop, iter_num)
            show_metrics_card(koa_metrics, model.max_vehicles)
            st.metric("Cost", f"{koa_cost:,.0f}")

        st.divider()

        # ================= DOWNLOAD =================
        json_str = generate_json_report(sa_metrics, sa_cost, koa_metrics, koa_cost, model.vehicle_cap)

        st.download_button("📄 Download JSON", json_str, "report.json")

        # ================= TABS =================
        t1, t2, t3 = st.tabs(["📊 Chart", "📜 SA Route", "📜 KOA Route"])

        with t1:
            fig, axes = plt.subplots(2, 2, figsize=(16, 12))

            axes[0,0].plot(sa_hist, label='SA')
            axes[0,0].plot(koa_hist, label='KOA')
            axes[0,0].legend()
            axes[0,0].set_title("Convergence")

            vehs = [sa_metrics['total_vehicles'], koa_metrics['total_vehicles']]
            axes[0,1].bar(['SA', 'KOA'], vehs)
            axes[0,1].set_title("Vehicles")

            plot_solution_on_ax(model, sa_route, "SA", axes[1,0])
            plot_solution_on_ax(model, koa_route, "KOA", axes[1,1])

            st.pyplot(fig)

        with t2:
            df = create_solution_dataframe(model, sa_route, "SA")
            show_route_list(df)

        with t3:
            df = create_solution_dataframe(model, koa_route, "KOA")
            show_route_list(df)

    except Exception as e:
        st.error(e)