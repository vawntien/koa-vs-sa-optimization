import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

def show_metrics_card(metrics, max_vehicles):
    c1, c2, c3 = st.columns(3)

    c1.metric("Vehicles", metrics['total_vehicles'])
    c2.metric("Time Violations", metrics['tw_violations'])
    c3.metric("Capacity Violations", metrics['cap_violations'])


def create_solution_dataframe(model, solution, algo_name):
    rows = []
    vehicle = 1

    for node in solution:
        rows.append({
            "Algorithm": algo_name,
            "Vehicle": vehicle,
            "Node": int(node)
        })

    return pd.DataFrame(rows)


def show_route_list(df):
    st.dataframe(df)


def plot_solution_on_ax(model, solution, title, ax):
    coords = model.data.coords

    ax.scatter(coords[:,0], coords[:,1])

    for i in range(len(solution)-1):
        a = solution[i]
        b = solution[i+1]

        ax.plot(
            [coords[a][0], coords[b][0]],
            [coords[a][1], coords[b][1]]
        )

    ax.set_title(title)