import numpy as np
import pandas as pd
import json
import streamlit as st

class SolomonDataManager:
    def __init__(self, config_file, link_file, node_file):
        self.config = json.load(config_file)
        self.nodes_df = self.load_nodes(node_file)
        self.num_nodes = len(self.nodes_df)

        self.dist_matrix, self.time_matrix = self.calculate_distance_matrix()

        self.demands = self.nodes_df["DEMAND"].values
        self.ready_time = self.nodes_df["READYTIME"].values
        self.due_date = self.nodes_df["DUEDATE"].values
        self.service_time = self.nodes_df["SERVICETIME"].values
        self.coords = self.nodes_df[["XCOORD", "YCOORD"]].values

    def load_nodes(self, file_obj):
        df = pd.read_excel(file_obj)
        df.columns = [c.strip().replace(".", "").upper() for c in df.columns]

        if not df.empty and df.iloc[0]['DEMAND'] > 0:
            st.warning("Auto add depot")
            depot = pd.DataFrame([{
                'NO': 0, 'XCOORD': 40, 'YCOORD': 50,
                'DEMAND': 0, 'READYTIME': 0,
                'DUEDATE': 1236, 'SERVICETIME': 0
            }])
            df = pd.concat([depot, df], ignore_index=True)
        return df

    def calculate_distance_matrix(self):
        n = self.num_nodes
        coords = self.nodes_df[["XCOORD", "YCOORD"]].values

        dist = np.zeros((n, n))
        time = np.zeros((n, n))

        for i in range(n):
            for j in range(n):
                if i != j:
                    d = np.linalg.norm(coords[i] - coords[j])
                    dist[i][j] = d
                    time[i][j] = d

        return dist, time