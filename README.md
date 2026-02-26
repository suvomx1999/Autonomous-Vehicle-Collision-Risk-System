# Uncertainty-Aware Autonomous Vehicle Collision Risk System

This project implements a research-grade probabilistic modeling system designed to predict collision risks for autonomous vehicles. It combines **Bayesian Belief Networks** with **Monte Carlo Trajectory Simulations** to provide a robust, uncertainty-aware risk score.

## 🚀 Architecture Overview

The system is built using a modern full-stack microservices architecture:

1.  **Risk Engine (Python)**:
    *   **Bayesian Model**: Uses log-odds for recursive belief updates based on noisy sensor observations (Distance, Relative Speed, TTC).
    *   **Monte Carlo Engine**: Executes 10,000 parallel vectorized simulations using **NumPy** to predict potential collisions within a 5-second horizon.
    *   **Physics-Grounded**: Accounts for weather-dependent friction coefficients and road curvature effects on braking performance.
2.  **API Gateway (Spring Boot)**:
    *   Acts as the central orchestrator between the frontend and the computational engine.
    *   Handles request validation, error management, and provides a scalable RESTful interface.
3.  **Dashboard (React + Vite)**:
    *   Real-time visualization of risk probabilities.
    *   Interactive sliders for adjusting sensor inputs (Ego Speed, Distance, etc.).
    *   Dynamic trend charts using **Recharts** and modern styling with **Tailwind CSS**.

## 🛠️ Tech Stack

*   **Frontend**: React, Vite, Tailwind CSS, Lucide React, Recharts, Axios.
*   **Backend**: Java 17, Spring Boot 3.2.3, Maven.
*   **Engine**: Python 3.9+, NumPy, SciPy, Flask, Pydantic.
*   **Infrastructure**: REST API, WebSocket-ready, Vectorized computation.

## 🚦 Getting Started

### Prerequisites
*   Node.js (v20+)
*   Java 17 (JDK)
*   Python 3.9+
*   Maven

### Running the Project

#### 1. Start the Risk Engine (Python)
```bash
cd risk_engine
pip install -r requirements.txt
python3 app.py
```
*Runs on http://localhost:5001*

#### 2. Start the API Gateway (Spring Boot)
```bash
cd api_gateway
mvn spring-boot:run
```
*Runs on http://localhost:8080*

#### 3. Start the Dashboard (React)
```bash
cd dashboard
npm install
npm run dev
```
*Runs on http://localhost:5173*

## 📊 Mathematical Formulation

### Bayesian Posterior
$$P(C \mid \mathbf{X}) = \frac{P(\mathbf{X} \mid C) P(C)}{P(\mathbf{X})}$$
We utilize log-odds to prevent numerical underflow and allow for continuous additive updates as new sensor frames arrive.

### Monte Carlo Simulation
The engine samples from uncertain input distributions:
*   $d \sim \text{Log-Normal}(\mu_d, \sigma_d)$
*   $v_{rel} \sim \mathcal{N}(\mu_{v_{rel}}, \sigma_{v_{rel}})$
*   $\tau \sim \text{Log-Normal}(\mu_\tau, \sigma_\tau)$ (Reaction Time)

## ⚖️ License
This project is developed for research and educational purposes in autonomous vehicle safety.
