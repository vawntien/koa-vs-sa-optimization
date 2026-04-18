# 🚛 VRPTW Solver – Hard Constraints Optimization

A **Streamlit-based web application** for solving the **Vehicle Routing Problem with Time Windows (VRPTW)** using metaheuristic algorithms with **hard constraint handling**.

---

## 📌 Overview

This project implements a VRPTW solver where:

* Vehicles must serve customers within **time windows**
* Each vehicle has a **capacity constraint**
* Violations are handled using **hard constraint logic** (route is split immediately)
* Optimization is performed using:

  * 🔥 Simulated Annealing (SA)
  * 🌌 Kepler Optimization Algorithm (KOA)

The system provides:

* 📊 Interactive dashboard
* 🗺️ Route visualization
* 📄 JSON violation report export
* 📥 CSV route export

---

## 🧠 Key Features

### ✅ Hard Constraints Handling

* Automatically **cuts route** when:

  * Capacity exceeded
  * Customer time window violated
  * Cannot return depot on time

---

### ⚙️ Algorithms Implemented

| Algorithm | Description                                    |
| --------- | ---------------------------------------------- |
| SA        | Local search with probabilistic acceptance     |
| KOA       | Population-based physics-inspired optimization |

---

### 📊 Visualization

* Convergence chart (SA vs KOA)
* Vehicle usage comparison
* Route maps
* Step-by-step route breakdown (UI cards)

---

## 📁 Project Structure

```
vrptw_web/
│
├── app.py                     # Main Streamlit app
│
├── core/
│   ├── data_manager.py       # Load & preprocess data
│   └── model.py              # VRPTW model & fitness
│
├── algorithms/
│   ├── sa.py                 # Simulated Annealing
│   └── koa.py                # Kepler Optimization
│
├── utils/
│   ├── helpers.py            # Helper functions (decode, report)
│   └── visualization.py      # UI components (metrics, routes)
│
└── README.md
```

---

## 🚀 Getting Started

### 1. Install dependencies

```bash
pip install streamlit numpy pandas matplotlib openpyxl
```

---

### 2. Run the app

```bash
streamlit run app.py
```

---

### 3. Open in browser

```
http://localhost:8501
```

---

## 📂 Input Data Format

You need to upload **3 files**:

### 1. Config (JSON)

```json
{
  "fleet": {
    "vehicle_capacity": 200
  }
}
```

---

### 2. Node Data (Excel)

| NO | XCOORD | YCOORD | DEMAND | READYTIME | DUEDATE | SERVICETIME |
| -- | ------ | ------ | ------ | --------- | ------- | ----------- |

* Depot will be auto-added if missing

---

### 3. Link Data (CSV)

* Required by UI but **not used**
* Distance is computed via **Euclidean**

---

## 📊 Outputs

### 📄 JSON Report

* Vehicle usage
* Constraint violations
* Cost comparison (SA vs KOA)

---

### 📥 CSV Export

* Detailed route per vehicle
* Arrival time, load, distance

---

### 📈 Dashboard

* Convergence graph
* Vehicle comparison
* Route maps

---

## 🧩 Core Logic

### Fitness Function

```
Cost = Distance
     + Time Violations * penalty
     + Capacity Violations * penalty
     + Vehicle Count penalty
```

---

### Hard Constraint Strategy

Instead of soft penalties:

* Route is **terminated immediately**
* New vehicle is assigned

---

## 🎯 Use Cases

* Logistics optimization
* Vehicle routing research
* Metaheuristic algorithm comparison
* Teaching / academic projects

---

## 🛠 Tech Stack

* Python 3.11
* Streamlit
* NumPy
* Pandas
* Matplotlib

---

## 📌 Future Improvements

* Add more algorithms (GA, PSO)
* Real road network (instead of Euclidean)
* Map integration (Google Maps / Leaflet)
* Multi-depot support

---

## 👨‍💻 Author

Developed for learning & research in:

* Optimization algorithms
* Operations research
* AI-based routing systems

---

## ⭐ Notes

* UI is fully preserved from original version
* Code is refactored into clean modular structure
* Easy to extend and maintain

---

## 📜 License

This project is for **educational and research purposes**.
