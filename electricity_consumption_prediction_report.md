# Technical Specification & Architecture Report: Electricity Consumption Prediction

This document details the system design, database configurations, regression models, and user interface panels for the **Electricity Consumption Prediction** application.

---

## 1. Executive Summary

The Electricity Consumption Prediction application is an interactive Single Page Application (SPA) designed to forecast daily electric utility loads. Powered by scikit-learn's Random Forest regression and served by a lightweight Flask backend, the system processes environment and occupancy parameters to output dynamic consumption (kWh) and pricing projections.

---

## 2. Technology Stack

The components used to build the application are:

| Layer | Component | Version / Standard | Purpose |
| :--- | :--- | :--- | :--- |
| **Backend Framework** | Flask | `3.0.3` | Serves static content and hosts predictive JSON endpoints |
| **Machine Learning** | scikit-learn | `1.6+` | Preprocessing Standard Scaler and Random Forest Regressor |
| **Data Engine** | Pandas & NumPy | Core libraries | Structured CSV table handling and array shape conversions |
| **Client Script** | Vanilla JS | Modern ES6 | Inputs change listeners, REST queries, and DOM updates |
| **Graphics Engine** | ApexCharts | Vector-based SVG | Renders non-linear Temperature vs Consumption scatter plots |
| **Styling** | Vanilla CSS3 | Modern CSS | Responsive layouts and dark lime neon overlays |

---

## 3. Data Schema & CSV Structure

Daily records are stored in:
`projects/electricity/electricity_consumption_data.csv`

The database contains 365 daily rows with the following schema:

| Column | Data Type | Description |
| :--- | :--- | :--- |
| **Date** | Date | Calendar date (`YYYY-MM-DD`) |
| **Temperature** | Float | Daily mean temperature in °C ($[5.0, 38.0]$) |
| **Humidity** | Float | Daily mean relative humidity percentage ($[10.0, 90.0]$) |
| **Day_Of_Week** | String | Name of day (e.g. `Monday` to `Sunday`) |
| **Is_Holiday** | Integer | Holiday or weekend flag ($0 = \text{Workday}$, $1 = \text{Off-day}$) |
| **Number_Of_Occupants** | Integer | Occupancy count metrics ($[1, 6]$) |
| **Consumption_kWh** | Float | Target electrical load consumption (kWh) |

---

## 4. Machine Learning & Predictive Logic

### A. Non-Linear Feature Mapping (Parabolic Temperature Curve)
Electricity consumption exhibits a quadratic (U-shaped) relationship relative to temperature due to heating below 18°C and cooling above 24°C:
$$\text{Consumption} \propto (Temp - 21.0)^2$$
A **Random Forest Regressor** (100 estimators) is utilized to fit these non-linear boundary features without requiring manual polynomial transformations.

### B. Feature Scaling (Standardization)
The features $\mathbf{x} = [Temp, Humid, Holiday, Occupants]^T$ are standardized using training data metrics:
$$\mathbf{z} = \frac{\mathbf{x} - \mathbf{\mu}}{\mathbf{\sigma}}$$

### C. Cost Modeling
The daily cost estimate is calculated assuming a flat commercial utility tariff of $\$0.15$ per kWh:
$$\text{Cost} = \text{Consumption} \times 0.15$$

---

## 5. UI Style System

- **Dashboard Layout**: Organized into KPI cards, input sliders (left), prediction gauges (right), and a wide scatter plot canvas at the bottom showing temperature-load correlation.
- **Color Accent Palette**:
  - Background: `#0B0E14` (Deep dark)
  - Neon Lime highlight: `#39FF14`
  - Neon Cyan highlight: `#00F2FF`
  - Neon Magenta highlight: `#FF00E6`
  - Neon Red highlight: `#FF073A`

---

## 6. Execution Guide

### Run Server
Execute the Flask server:
```bash
python "projects/electricity/app.py"
```
Access the application page at:
```text
http://127.0.0.1:5003
```
