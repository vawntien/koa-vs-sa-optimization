import numpy as np
import json

def decode_random_key(x):
    return np.argsort(x) + 1


def generate_json_report(sa_metrics, sa_cost, koa_metrics, koa_cost, cap):
    return json.dumps({
        "SA": sa_metrics,
        "KOA": koa_metrics
    }, indent=2)