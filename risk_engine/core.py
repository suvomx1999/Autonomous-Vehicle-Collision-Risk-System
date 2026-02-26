import numpy as np
from scipy.stats import norm, lognorm, invgamma
from typing import Dict, Any, List
import time

class RiskEngine:
    def __init__(self, n_simulations: int = 10000, time_horizon: float = 5.0, dt: float = 0.1):
        self.n_simulations = n_simulations
        self.time_horizon = time_horizon
        self.dt = dt
        self.p_prior_collision = 0.0001  # Informative prior

    def _sample_variable(self, mu: float, sigma: float, dist_type: str = "normal"):
        if dist_type == "normal":
            return np.random.normal(mu, sigma, self.n_simulations)
        elif dist_type == "lognormal":
            # In log-normal, mu and sigma are parameters for the underlying normal dist
            # Adjusting to prevent overflow and ensure physical plausibility
            return np.random.lognormal(mean=np.log(max(mu, 0.01)), sigma=sigma, size=self.n_simulations)
        return np.full(self.n_simulations, mu)

    def _get_friction_distribution(self, weather: str):
        # Friction coefficient mu follows a Normal distribution based on weather
        weather_params = {
            "clear": (0.8, 0.05),
            "rain": (0.5, 0.1),
            "snow": (0.3, 0.08),
            "fog": (0.45, 0.1)
        }
        mu_mean, mu_sigma = weather_params.get(weather.lower(), (0.7, 0.1))
        return np.random.normal(mu_mean, mu_sigma, self.n_simulations)

    def run_monte_carlo(self, inputs: Dict[str, Any]) -> float:
        """
        Step 3: Monte Carlo Simulation Engine
        Improved with lead vehicle acceleration and dynamic friction.
        """
        # Sampling uncertain inputs
        v_e = self._sample_variable(inputs.get('v_e', 0), inputs.get('v_e_sigma', 0.5), "normal")
        v_rel = self._sample_variable(inputs.get('v_rel', 0), inputs.get('v_rel_sigma', 1.0), "normal")
        d = self._sample_variable(inputs.get('d', 10), inputs.get('d_sigma', 0.2), "lognormal")
        tau = self._sample_variable(inputs.get('tau', 1.5), inputs.get('tau_sigma', 0.3), "lognormal")
        
        # Sample lead vehicle acceleration (uncertain)
        a_l = self._sample_variable(inputs.get('a_l', 0.0), inputs.get('a_l_sigma', 1.0), "normal")
        
        # Sample friction coefficient
        mu = self._get_friction_distribution(inputs.get('weather', 'clear'))
        g = 9.81
        
        # Centripetal acceleration (v^2 * kappa) reduces available friction for braking
        # mu_available^2 = mu_total^2 - (a_centripetal/g)^2
        kappa = inputs.get('curvature', 0.0)
        a_cent = (v_e**2) * kappa
        mu_braking = np.sqrt(np.maximum(mu**2 - (a_cent/g)**2, 0.01))
        a_max = mu_braking * g
        
        # Simulation loop
        current_d = d.copy()
        current_v_rel = v_rel.copy()
        has_collided = np.zeros(self.n_simulations, dtype=bool)
        
        n_steps = int(self.time_horizon / self.dt)
        for step in range(n_steps):
            t = step * self.dt
            
            # Ego brakes after reaction time tau
            a_e = np.where(t >= tau, -a_max, 0.0)
            
            # Relative acceleration = Lead Accel - Ego Accel
            current_a_rel = a_l - a_e
            
            # Update kinematics (Constant acceleration over dt)
            current_d += current_v_rel * self.dt + 0.5 * current_a_rel * (self.dt**2)
            current_v_rel += current_a_rel * self.dt
            
            # Collision detection
            has_collided |= (current_d <= 0)
            
            if np.all(has_collided):
                break
                
        return np.mean(has_collided)

    def calculate_bayesian_posterior(self, inputs: Dict[str, Any]) -> float:
        """
        Step 2: Bayesian Risk Model Formulation
        Expanded with TTC and relative speed likelihoods.
        """
        # Context-aware prior
        weather_risk_bonus = {"clear": 0.0, "rain": 0.005, "snow": 0.02, "fog": 0.01}
        p_prior = self.p_prior_collision + weather_risk_bonus.get(inputs.get('weather', 'clear'), 0)
        p_prior = min(p_prior, 0.99)
        
        log_odds = np.log(p_prior / (1 - p_prior))
        
        # 1. Distance Likelihood
        p_d_c1 = norm.pdf(inputs['d'], loc=2.0, scale=3.0)
        p_d_c0 = norm.pdf(inputs['d'], loc=25.0, scale=12.0)
        log_odds += np.log(max(p_d_c1, 1e-9) / max(p_d_c0, 1e-9))
        
        # 2. Relative Speed Likelihood (Higher risk if approaching fast)
        p_vrel_c1 = norm.pdf(inputs['v_rel'], loc=-15.0, scale=5.0)
        p_vrel_c0 = norm.pdf(inputs['v_rel'], loc=0.0, scale=5.0)
        log_odds += np.log(max(p_vrel_c1, 1e-9) / max(p_vrel_c0, 1e-9))
        
        # 3. TTC Likelihood
        ttc = inputs['d'] / abs(inputs['v_rel']) if inputs['v_rel'] < 0 else 10.0
        p_ttc_c1 = norm.pdf(ttc, loc=1.0, scale=1.0)
        p_ttc_c0 = norm.pdf(ttc, loc=6.0, scale=3.0)
        log_odds += np.log(max(p_ttc_c1, 1e-9) / max(p_ttc_c0, 1e-9))
        
        posterior = 1 / (1 + np.exp(-log_odds))
        return posterior

    def fuse_risk(self, p_bayesian: float, p_mc: float, inputs: Dict[str, Any]) -> float:
        """
        Step 4: Integration
        Hybrid Strategy: Bayesian Update using MC as a high-fidelity likelihood.
        """
        # We treat MC frequency as a likelihood for the Bayesian model
        # L(MC | Collision) is high if MC is high
        # L(MC | No Collision) is high if MC is low
        
        # Simple approximation of the update:
        # If MC and Bayesian agree, confidence increases.
        # If they disagree, the result is pulled towards the one with more physical grounding (MC).
        
        # Dynamic weights based on sensor uncertainty level
        # If d_sigma is high, trust MC more.
        total_uncertainty = inputs.get('d_sigma', 0.2) + inputs.get('v_rel_sigma', 1.0) / 10.0
        w_mc = min(0.5 + total_uncertainty, 0.9)
        w_bayesian = 1.0 - w_mc
        
        return (w_mc * p_mc) + (w_bayesian * p_bayesian)

    def evaluate_risk(self, inputs: Dict[str, Any]) -> Dict[str, float]:
        start_time = time.time()
        
        p_bayesian = self.calculate_bayesian_posterior(inputs)
        p_mc = self.run_monte_carlo(inputs)
        p_final = self.fuse_risk(p_bayesian, p_mc, inputs)
        
        latency_ms = (time.time() - start_time) * 1000
        
        return {
            "p_bayesian": p_bayesian,
            "p_mc": p_mc,
            "p_final": p_final,
            "latency_ms": latency_ms
        }

if __name__ == "__main__":
    # Sample Test Case
    engine = RiskEngine()
    test_inputs = {
        "v_e": 25.0,        # m/s
        "v_e_sigma": 0.5,
        "v_rel": -5.0,      # m/s (approaching)
        "v_rel_sigma": 1.0,
        "d": 15.0,          # meters
        "d_sigma": 0.2,
        "tau": 1.5,         # seconds (reaction time)
        "tau_sigma": 0.3,
        "weather": "rain",
        "curvature": 0.01
    }
    
    result = engine.evaluate_risk(test_inputs)
    print(f"Risk Assessment Result: {result}")
