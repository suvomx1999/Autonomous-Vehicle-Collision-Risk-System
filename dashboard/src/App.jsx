import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import { 
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  AreaChart, Area
} from 'recharts';
import { 
  AlertTriangle, Shield, Gauge, CloudRain, 
  Wind, Thermometer, Activity, Play, Pause, RefreshCw
} from 'lucide-react';

const API_BASE_URL = 'http://localhost:8080/api/risk/evaluate';

const App = () => {
  const [inputs, setInputs] = useState({
    v_e: 25.0,
    v_e_sigma: 0.5,
    v_rel: -5.0,
    v_rel_sigma: 1.0,
    d: 30.0,
    d_sigma: 0.2,
    tau: 1.5,
    tau_sigma: 0.3,
    weather: 'clear',
    curvature: 0.0,
    a_l: 0.0,
    a_l_sigma: 1.0
  });

  const [results, setResults] = useState(null);
  const [history, setHistory] = useState([]);
  const [isAutoUpdating, setIsAutoUpdating] = useState(false);
  const [error, setError] = useState(null);

  const fetchRisk = useCallback(async () => {
    try {
      const response = await axios.post(API_BASE_URL, inputs);
      if (response.data.status === 'success') {
        const newResult = response.data.results;
        setResults(newResult);
        setHistory(prev => {
          const newHistory = [...prev, {
            time: new Date().toLocaleTimeString(),
            final: parseFloat((newResult.p_final * 100).toFixed(2)),
            mc: parseFloat((newResult.p_mc * 100).toFixed(2)),
            bayesian: parseFloat((newResult.p_bayesian * 100).toFixed(2))
          }];
          return newHistory.slice(-20); // Keep last 20 points
        });
        setError(null);
      }
    } catch (err) {
      setError('Backend connection failed. Check API Gateway.');
      setIsAutoUpdating(false);
    }
  }, [inputs]);

  useEffect(() => {
    let interval;
    if (isAutoUpdating) {
      interval = setInterval(fetchRisk, 1000);
    }
    return () => clearInterval(interval);
  }, [isAutoUpdating, fetchRisk]);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setInputs(prev => ({
      ...prev,
      [name]: name === 'weather' ? value : parseFloat(value)
    }));
  };

  const getRiskColor = (risk) => {
    if (risk < 0.2) return 'text-emerald-400';
    if (risk < 0.5) return 'text-amber-400';
    return 'text-rose-500';
  };

  const getRiskBg = (risk) => {
    if (risk < 0.2) return 'bg-emerald-500/10 border-emerald-500/20';
    if (risk < 0.5) return 'bg-amber-500/10 border-amber-500/20';
    return 'bg-rose-500/10 border-rose-500/20';
  };

  return (
    <div className="min-h-screen p-8 bg-slate-950">
      <header className="flex items-center justify-between mb-12">
        <div>
          <h1 className="text-3xl font-bold flex items-center gap-3">
            <Shield className="w-8 h-8 text-indigo-500" />
            AV Collision Risk System
          </h1>
          <p className="text-slate-400 mt-2">Hybrid Bayesian-Monte Carlo Uncertainty Engine</p>
        </div>
        <div className="flex gap-4">
          <button 
            onClick={fetchRisk}
            className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 rounded-lg flex items-center gap-2 transition"
          >
            <RefreshCw className="w-4 h-4" /> Evaluate
          </button>
          <button 
            onClick={() => setIsAutoUpdating(!isAutoUpdating)}
            className={`px-4 py-2 rounded-lg flex items-center gap-2 transition ${
              isAutoUpdating ? 'bg-rose-600/20 text-rose-500 border border-rose-500/30' : 'bg-emerald-600/20 text-emerald-500 border border-emerald-500/30'
            }`}
          >
            {isAutoUpdating ? <><Pause className="w-4 h-4" /> Stop</> : <><Play className="w-4 h-4" /> Live Feed</>}
          </button>
        </div>
      </header>

      {error && (
        <div className="mb-8 p-4 bg-rose-500/10 border border-rose-500/20 text-rose-500 rounded-lg flex items-center gap-3">
          <AlertTriangle className="w-5 h-5" /> {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Input Panel */}
        <div className="lg:col-span-4 space-y-6">
          <div className="bg-slate-900/50 border border-slate-800 p-6 rounded-2xl">
            <h2 className="text-lg font-semibold mb-6 flex items-center gap-2">
              <Activity className="w-5 h-5 text-indigo-400" /> Sensor Inputs
            </h2>
            
            <div className="space-y-6">
              {[
                { label: 'Ego Speed (m/s)', name: 'v_e', min: 0, max: 50, step: 1 },
                { label: 'Relative Speed (m/s)', name: 'v_rel', min: -30, max: 30, step: 1 },
                { label: 'Distance (m)', name: 'd', min: 0, max: 100, step: 1 },
                { label: 'Reaction Time (s)', name: 'tau', min: 0.1, max: 3.0, step: 0.1 }
              ].map(field => (
                <div key={field.name}>
                  <div className="flex justify-between mb-2">
                    <label className="text-sm text-slate-400">{field.label}</label>
                    <span className="text-sm font-mono text-indigo-400">{inputs[field.name]}</span>
                  </div>
                  <input 
                    type="range"
                    name={field.name}
                    min={field.min}
                    max={field.max}
                    step={field.step}
                    value={inputs[field.name]}
                    onChange={handleInputChange}
                    className="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-indigo-500"
                  />
                </div>
              ))}

              <div>
                <label className="text-sm text-slate-400 block mb-2">Weather Condition</label>
                <select 
                  name="weather"
                  value={inputs.weather}
                  onChange={handleInputChange}
                  className="w-full bg-slate-800 border border-slate-700 text-slate-200 p-2 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none"
                >
                  <option value="clear">Clear Skies</option>
                  <option value="rain">Heavy Rain</option>
                  <option value="snow">Deep Snow</option>
                  <option value="fog">Thick Fog</option>
                </select>
              </div>
            </div>
          </div>
        </div>

        {/* Dashboard Center */}
        <div className="lg:col-span-8 space-y-8">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className={`p-6 rounded-2xl border transition-colors ${getRiskBg(results?.p_final || 0)}`}>
              <div className="text-slate-400 text-sm mb-2">Fused Risk Probability</div>
              <div className={`text-4xl font-bold ${getRiskColor(results?.p_final || 0)}`}>
                {results ? (results.p_final * 100).toFixed(1) : '0.0'}%
              </div>
            </div>
            <div className="p-6 bg-slate-900/50 border border-slate-800 rounded-2xl">
              <div className="text-slate-400 text-sm mb-2">Monte Carlo Risk</div>
              <div className="text-4xl font-bold text-slate-200">
                {results ? (results.p_mc * 100).toFixed(1) : '0.0'}%
              </div>
            </div>
            <div className="p-6 bg-slate-900/50 border border-slate-800 rounded-2xl">
              <div className="text-slate-400 text-sm mb-2">System Latency</div>
              <div className="text-4xl font-bold text-slate-200">
                {results ? results.latency_ms.toFixed(1) : '0.0'}ms
              </div>
            </div>
          </div>

          <div className="bg-slate-900/50 border border-slate-800 p-6 rounded-2xl h-[400px]">
            <h3 className="text-lg font-semibold mb-6">Real-Time Risk Trend</h3>
            <ResponsiveContainer width="100%" height="90%">
              <AreaChart data={history}>
                <defs>
                  <linearGradient id="colorRisk" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#6366f1" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
                <XAxis dataKey="time" stroke="#64748b" tick={{fontSize: 12}} />
                <YAxis stroke="#64748b" domain={[0, 100]} tick={{fontSize: 12}} />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #1e293b' }}
                  itemStyle={{ color: '#f8fafc' }}
                />
                <Area 
                  type="monotone" 
                  dataKey="final" 
                  stroke="#6366f1" 
                  strokeWidth={3}
                  fillOpacity={1} 
                  fill="url(#colorRisk)" 
                  name="Fused Risk (%)"
                />
                <Line 
                  type="monotone" 
                  dataKey="mc" 
                  stroke="#94a3b8" 
                  strokeDasharray="5 5" 
                  name="MC Baseline (%)" 
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

export default App;
