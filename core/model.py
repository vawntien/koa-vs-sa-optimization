class VRPTWModel:
    def __init__(self, data_manager):
        self.data = data_manager
        self.vehicle_cap = self.data.config['fleet']['vehicle_capacity']
        self.max_vehicles = 25
        self.num_customers = self.data.num_nodes - 1

        self.penalty_weight = 1000
        self.limit_penalty = 100000
        self.cap_penalty = 100000
        self.tw_penalty = 5000

    def calculate_fitness(self, solution):
        total_dist = 0.0
        vehicle_count = 1
        time_violations = 0
        cap_violations = 0

        current_load = 0.0
        current_time = 0.0
        last_node = 0

        for customer in solution:
            cust_idx = int(customer)
            d = self.data.demands[cust_idx]

            if d > self.vehicle_cap:
                cap_violations += 1

            dist_leg = self.data.dist_matrix[last_node][cust_idx]
            time_leg = self.data.time_matrix[last_node][cust_idx]

            arrival_time = current_time + self.data.service_time[last_node] + time_leg
            start_service = max(arrival_time, self.data.ready_time[cust_idx])

            is_overload = (current_load + d > self.vehicle_cap)
            time_to_depot = self.data.time_matrix[cust_idx][0]
            arrival_depot = start_service + self.data.service_time[cust_idx] + time_to_depot
            is_depot_late = (arrival_depot > self.data.due_date[0])
            is_customer_late = (start_service > self.data.due_date[cust_idx])

            if (not is_overload) and (not is_depot_late) and (not is_customer_late):
                total_dist += dist_leg
                current_load += d
                current_time = start_service
                last_node = cust_idx
            else:
                total_dist += self.data.dist_matrix[last_node][0]
                vehicle_count += 1

                dist_new = self.data.dist_matrix[0][cust_idx]
                time_new = self.data.time_matrix[0][cust_idx]

                total_dist += dist_new
                current_load = d
                arrival_time = time_new
                start_service = max(arrival_time, self.data.ready_time[cust_idx])

                if start_service > self.data.due_date[cust_idx]:
                    time_violations += 1

                current_time = start_service
                last_node = cust_idx

        total_dist += self.data.dist_matrix[last_node][0]

        cost = total_dist
        cost += time_violations * self.tw_penalty
        cost += cap_violations * self.cap_penalty

        if vehicle_count > self.max_vehicles:
            extra = vehicle_count - self.max_vehicles
            cost += extra * self.limit_penalty
        else:
            cost += vehicle_count * self.penalty_weight

        return cost

    def get_solution_metrics(self, solution):
        vehicle_count = 1
        time_violations = 0
        cap_violations = 0

        current_load = 0.0
        current_time = 0.0
        last_node = 0

        for customer in solution:
            cust_idx = int(customer)
            d = self.data.demands[cust_idx]

            if d > self.vehicle_cap:
                cap_violations += 1

            time_leg = self.data.time_matrix[last_node][cust_idx]
            arrival_time = current_time + self.data.service_time[last_node] + time_leg
            start_service = max(arrival_time, self.data.ready_time[cust_idx])

            is_overload = (current_load + d > self.vehicle_cap)
            time_to_depot = self.data.time_matrix[cust_idx][0]
            arrival_depot = start_service + self.data.service_time[cust_idx] + time_to_depot
            is_depot_late = (arrival_depot > self.data.due_date[0])
            is_customer_late = (start_service > self.data.due_date[cust_idx])

            if (not is_overload) and (not is_depot_late) and (not is_customer_late):
                current_load += d
                current_time = start_service
                last_node = cust_idx
            else:
                vehicle_count += 1

                time_new = self.data.time_matrix[0][cust_idx]
                current_load = d
                arrival_time = time_new
                start_service = max(arrival_time, self.data.ready_time[cust_idx])

                if start_service > self.data.due_date[cust_idx]:
                    time_violations += 1

                current_time = start_service
                last_node = cust_idx

        veh_violation = max(0, vehicle_count - self.max_vehicles)

        return {
            "total_vehicles": vehicle_count,
            "max_vehicle_limit": self.max_vehicles,
            "vehicle_limit_violations": veh_violation,
            "tw_violations": time_violations,
            "cap_violations": cap_violations
        }