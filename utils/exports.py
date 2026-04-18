import json

def generate_json_report(sa_metrics, sa_cost, koa_metrics, koa_cost, cap):
    return json.dumps({
        "SA": {"cost": sa_cost, "metrics": sa_metrics},
        "KOA": {"cost": koa_cost, "metrics": koa_metrics},
        "capacity": cap
    }, indent=2)