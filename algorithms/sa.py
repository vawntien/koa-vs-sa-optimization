import random
import math
import streamlit as st

def get_neighbor_sa(solution):
    new_sol = solution.copy()
    n = len(new_sol)

    if random.random() < 0.5:
        i, j = random.sample(range(n), 2)
        new_sol[i], new_sol[j] = new_sol[j], new_sol[i]

    return new_sol


def run_sa(model, initial_sol, max_iter=100):
    current = initial_sol.copy()
    best = current.copy()

    best_cost = model.calculate_fitness(best)

    history = []

    for _ in range(max_iter):
        new = get_neighbor_sa(current)
        new_cost = model.calculate_fitness(new)

        if new_cost < best_cost:
            best = new
            best_cost = new_cost

        history.append(best_cost)

    metrics = model.get_solution_metrics(best)

    return best_cost, best, history, metrics