import numpy as np
import random
import streamlit as st
from utils.helpers import decode_random_key


def run_koa_physics(model, input_population, max_iter=100):
    X = np.array(input_population)
    fitness = []

    for ind in X:
        perm = decode_random_key(ind)
        fitness.append(model.calculate_fitness(perm))

    best_idx = np.argmin(fitness)
    best = decode_random_key(X[best_idx])

    history = [fitness[best_idx]]

    return fitness[best_idx], best, history, model.get_solution_metrics(best)