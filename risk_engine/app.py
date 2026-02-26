from flask import Flask, request, jsonify
from flask_cors import CORS
from core import RiskEngine
from pydantic import BaseModel, ValidationError
from typing import Dict, Any

app = Flask(__name__)
CORS(app)
engine = RiskEngine()

class RiskEvaluationInput(BaseModel):
    v_e: float
    v_e_sigma: float = 0.5
    v_rel: float
    v_rel_sigma: float = 1.0
    d: float
    d_sigma: float = 0.2
    tau: float = 1.5
    tau_sigma: float = 0.3
    weather: str = "clear"
    curvature: float = 0.0

@app.route('/api/risk/evaluate', methods=['POST'])
def evaluate_risk():
    try:
        data = request.json
        inputs = RiskEvaluationInput(**data)
        
        # Perform risk assessment
        results = engine.evaluate_risk(inputs.dict())
        
        return jsonify({
            "status": "success",
            "results": results,
            "inputs": inputs.dict()
        })
        
    except ValidationError as e:
        return jsonify({"status": "error", "message": e.errors()}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
