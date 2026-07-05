import React, { useState } from 'react';
import api from '../services/api';
import { 
  Sprout, Heart, TrendingUp, Info, HelpCircle, ShieldCheck, 
  AlertCircle, ChevronRight, Activity, Beaker 
} from 'lucide-react';

const Predictions: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'soil' | 'crop' | 'yield'>('soil');
  
  // Soil Form Inputs
  const [soilN, setSoilN] = useState(70);
  const [soilP, setSoilP] = useState(50);
  const [soilK, setSoilK] = useState(80);
  const [soilPH, setSoilPH] = useState(6.5);
  const [soilResult, setSoilResult] = useState<any>(null);

  // Crop Form Inputs
  const [cropN, setCropN] = useState(75);
  const [cropP, setCropP] = useState(50);
  const [cropK, setCropK] = useState(85);
  const [cropTemp, setCropTemp] = useState(25.0);
  const [cropHum, setCropHum] = useState(78.0);
  const [cropPH, setCropPH] = useState(6.5);
  const [cropRain, setCropRain] = useState(120.0);
  const [cropResult, setCropResult] = useState<any>(null);

  // Yield Form Inputs
  const [yieldCrop, setYieldCrop] = useState('Rice');
  const [yieldSoil, setYieldSoil] = useState(80);
  const [yieldMoisture, setYieldMoisture] = useState(55);
  const [yieldTemp, setYieldTemp] = useState(26);
  const [yieldRain, setYieldRain] = useState(150);
  const [yieldResult, setYieldResult] = useState<any>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSoilSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setSoilResult(null);
    try {
      const res = await api.post('/api/predictions/soil', {
        nitrogen: soilN,
        phosphorus: soilP,
        potassium: soilK,
        ph: soilPH
      });
      setSoilResult(res.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Soil analysis calculation failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleCropSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setCropResult(null);
    try {
      const res = await api.post('/api/predictions/crop', {
        nitrogen: cropN,
        phosphorus: cropP,
        potassium: cropK,
        temperature: cropTemp,
        humidity: cropHum,
        ph: cropPH,
        rainfall: cropRain
      });
      setCropResult(res.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Crop recommendation ML prediction failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleYieldSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setYieldResult(null);
    try {
      const res = await api.post('/api/predictions/yield', {
        crop: yieldCrop,
        soil_score: yieldSoil,
        moisture: yieldMoisture,
        temperature: yieldTemp,
        rainfall: yieldRain
      });
      setYieldResult(res.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Crop yield simulation calculation failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Title */}
      <div>
        <h1 className="text-3xl font-extrabold text-white tracking-wide">Agronomic Predictors</h1>
        <p className="text-sm text-slate-400 mt-0.5">Run machine learning and analytic models on soil metrics</p>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-white/5 space-x-6">
        <button
          onClick={() => setActiveTab('soil')}
          className={`pb-3 text-sm font-semibold tracking-wider uppercase transition border-b-2 ${
            activeTab === 'soil' ? 'border-agri-green text-white' : 'border-transparent text-slate-400 hover:text-slate-200'
          }`}
        >
          Soil Audit
        </button>
        <button
          onClick={() => setActiveTab('crop')}
          className={`pb-3 text-sm font-semibold tracking-wider uppercase transition border-b-2 ${
            activeTab === 'crop' ? 'border-agri-green text-white' : 'border-transparent text-slate-400 hover:text-slate-200'
          }`}
        >
          Crop Recommendation
        </button>
        <button
          onClick={() => setActiveTab('yield')}
          className={`pb-3 text-sm font-semibold tracking-wider uppercase transition border-b-2 ${
            activeTab === 'yield' ? 'border-agri-green text-white' : 'border-transparent text-slate-400 hover:text-slate-200'
          }`}
        >
          Yield Predictor
        </button>
      </div>

      {error && (
        <div className="px-4 py-3 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-400 text-sm flex items-center space-x-2">
          <AlertCircle size={16} />
          <span>{error}</span>
        </div>
      )}

      {/* Content Panels */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">
        {/* Form Panel */}
        <div className="glass-panel rounded-2xl p-6 border border-white/5 lg:col-span-1">
          {activeTab === 'soil' && (
            <form onSubmit={handleSoilSubmit} className="space-y-4">
              <h2 className="text-lg font-bold text-white mb-2 flex items-center space-x-2">
                <Beaker size={18} className="text-agri-green" />
                <span>Soil Telemetry Input</span>
              </h2>

              <div className="space-y-1">
                <label className="text-xs text-slate-300 font-medium">Nitrogen (N) - mg/kg</label>
                <input
                  type="number"
                  value={soilN}
                  onChange={(e) => setSoilN(Number(e.target.value))}
                  className="w-full px-4 py-2.5 glass-input"
                  min="0" max="150" required
                />
              </div>

              <div className="space-y-1">
                <label className="text-xs text-slate-300 font-medium">Phosphorus (P) - mg/kg</label>
                <input
                  type="number"
                  value={soilP}
                  onChange={(e) => setSoilP(Number(e.target.value))}
                  className="w-full px-4 py-2.5 glass-input"
                  min="0" max="150" required
                />
              </div>

              <div className="space-y-1">
                <label className="text-xs text-slate-300 font-medium">Potassium (K) - mg/kg</label>
                <input
                  type="number"
                  value={soilK}
                  onChange={(e) => setSoilK(Number(e.target.value))}
                  className="w-full px-4 py-2.5 glass-input"
                  min="0" max="250" required
                />
              </div>

              <div className="space-y-1">
                <label className="text-xs text-slate-300 font-medium">Soil pH Level</label>
                <input
                  type="number"
                  step="0.1"
                  value={soilPH}
                  onChange={(e) => setSoilPH(Number(e.target.value))}
                  className="w-full px-4 py-2.5 glass-input"
                  min="3" max="10" required
                />
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full py-3 px-4 rounded-xl bg-gradient-to-r from-agri-green to-teal-500 text-slate-950 font-bold tracking-wide transition duration-300 disabled:opacity-50"
              >
                {loading ? 'Processing...' : 'Audit Soil Health'}
              </button>
            </form>
          )}

          {activeTab === 'crop' && (
            <form onSubmit={handleCropSubmit} className="space-y-3.5">
              <h2 className="text-lg font-bold text-white mb-2 flex items-center space-x-2">
                <Activity size={18} className="text-agri-green" />
                <span>ML Telemetry Parameters</span>
              </h2>

              <div className="grid grid-cols-3 gap-2">
                <div className="space-y-1">
                  <label className="text-[10px] text-slate-400 font-semibold uppercase">N</label>
                  <input type="number" value={cropN} onChange={(e) => setCropN(Number(e.target.value))} className="w-full px-3 py-2 glass-input text-sm" required />
                </div>
                <div className="space-y-1">
                  <label className="text-[10px] text-slate-400 font-semibold uppercase">P</label>
                  <input type="number" value={cropP} onChange={(e) => setCropP(Number(e.target.value))} className="w-full px-3 py-2 glass-input text-sm" required />
                </div>
                <div className="space-y-1">
                  <label className="text-[10px] text-slate-400 font-semibold uppercase">K</label>
                  <input type="number" value={cropK} onChange={(e) => setCropK(Number(e.target.value))} className="w-full px-3 py-2 glass-input text-sm" required />
                </div>
              </div>

              <div className="space-y-1">
                <label className="text-xs text-slate-300 font-medium">Temperature (°C)</label>
                <input type="number" step="0.1" value={cropTemp} onChange={(e) => setCropTemp(Number(e.target.value))} className="w-full px-4 py-2 glass-input" required />
              </div>

              <div className="space-y-1">
                <label className="text-xs text-slate-300 font-medium">Humidity (%)</label>
                <input type="number" step="0.1" value={cropHum} onChange={(e) => setCropHum(Number(e.target.value))} className="w-full px-4 py-2 glass-input" required />
              </div>

              <div className="space-y-1">
                <label className="text-xs text-slate-300 font-medium">pH Level</label>
                <input type="number" step="0.1" value={cropPH} onChange={(e) => setCropPH(Number(e.target.value))} className="w-full px-4 py-2 glass-input" required />
              </div>

              <div className="space-y-1">
                <label className="text-xs text-slate-300 font-medium">Avg Annual Rainfall (mm)</label>
                <input type="number" step="0.1" value={cropRain} onChange={(e) => setCropRain(Number(e.target.value))} className="w-full px-4 py-2 glass-input" required />
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full py-3 px-4 rounded-xl bg-gradient-to-r from-agri-green to-teal-500 text-slate-950 font-bold tracking-wide transition duration-300 disabled:opacity-50"
              >
                {loading ? 'Processing...' : 'Recommend Optimal Crop'}
              </button>
            </form>
          )}

          {activeTab === 'yield' && (
            <form onSubmit={handleYieldSubmit} className="space-y-4">
              <h2 className="text-lg font-bold text-white mb-2 flex items-center space-x-2">
                <TrendingUp size={18} className="text-agri-green" />
                <span>Yield Simulator Input</span>
              </h2>

              <div className="space-y-1">
                <label className="text-xs text-slate-300 font-medium">Target Crop Species</label>
                <select
                  value={yieldCrop}
                  onChange={(e) => setYieldCrop(e.target.value)}
                  className="w-full px-4 py-2.5 glass-input focus:bg-slate-900"
                >
                  <option value="Rice">Rice</option>
                  <option value="Maize">Maize</option>
                  <option value="Jute">Jute</option>
                  <option value="Cotton">Cotton</option>
                  <option value="Coffee">Coffee</option>
                  <option value="Banana">Banana</option>
                  <option value="Watermelon">Watermelon</option>
                  <option value="Mango">Mango</option>
                </select>
              </div>

              <div className="space-y-1">
                <label className="text-xs text-slate-300 font-medium">Soil Quality Score (0-100)</label>
                <input type="number" value={yieldSoil} onChange={(e) => setYieldSoil(Number(e.target.value))} className="w-full px-4 py-2.5 glass-input" min="0" max="100" required />
              </div>

              <div className="space-y-1">
                <label className="text-xs text-slate-300 font-medium">Current Soil Moisture (%)</label>
                <input type="number" value={yieldMoisture} onChange={(e) => setYieldMoisture(Number(e.target.value))} className="w-full px-4 py-2.5 glass-input" min="0" max="100" required />
              </div>

              <div className="space-y-1">
                <label className="text-xs text-slate-300 font-medium">Simulated Temperature (°C)</label>
                <input type="number" value={yieldTemp} onChange={(e) => setYieldTemp(Number(e.target.value))} className="w-full px-4 py-2.5 glass-input" required />
              </div>

              <div className="space-y-1">
                <label className="text-xs text-slate-300 font-medium">Expected Seasonal Rainfall (mm)</label>
                <input type="number" value={yieldRain} onChange={(e) => setYieldRain(Number(e.target.value))} className="w-full px-4 py-2.5 glass-input" required />
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full py-3 px-4 rounded-xl bg-gradient-to-r from-agri-green to-teal-500 text-slate-950 font-bold tracking-wide transition duration-300 disabled:opacity-50"
              >
                {loading ? 'Simulating...' : 'Estimate Yield Output'}
              </button>
            </form>
          )}
        </div>

        {/* Results Panel */}
        <div className="lg:col-span-2 space-y-6">
          {/* Soil Audit Result */}
          {activeTab === 'soil' && (
            <div className="glass-panel rounded-2xl p-6 border border-white/5 min-h-[400px] flex flex-col justify-between">
              {soilResult ? (
                <div className="space-y-6">
                  <div className="flex justify-between items-center pb-4 border-b border-white/5">
                    <div>
                      <h3 className="text-xl font-bold text-white">Diagnostic Soil Audit Report</h3>
                      <p className="text-xs text-slate-400 mt-0.5">Calculated at: {new Date(soilResult.created_at).toLocaleString()}</p>
                    </div>
                    <div className="text-right">
                      <span className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Quality Score</span>
                      <div className="text-3xl font-extrabold text-agri-green">{soilResult.score}/100</div>
                    </div>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="p-4 rounded-xl bg-slate-900/60 border border-white/5 space-y-2">
                      <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Classification</span>
                      <div className="text-lg font-bold text-white">{soilResult.condition} Soil</div>
                      <p className="text-xs text-slate-300">Overall nutrient fertility grade evaluates as <span className="text-agri-green font-semibold">{soilResult.fertility_rating}</span>.</p>
                    </div>

                    <div className="p-4 rounded-xl bg-slate-900/60 border border-white/5 space-y-2">
                      <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Target Correctives</span>
                      <div className="text-sm font-bold text-slate-200">Recommended Fertilizers:</div>
                      <div className="flex flex-wrap gap-1.5 pt-1">
                        {soilResult.recommended_fertilizers.map((fert: string, i: number) => (
                          <span key={i} className="px-2.5 py-1 rounded-lg bg-agri-green/10 border border-agri-green/20 text-xs text-agri-green font-semibold">{fert}</span>
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* Deductions details */}
                  <div className="space-y-2">
                    <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Nutrient Diagnostics Audit</span>
                    <div className="space-y-2">
                      {soilResult.deductions.map((d: any, i: number) => (
                        <div key={i} className="flex justify-between items-center p-3 rounded-xl bg-white/5 border border-white/5 text-sm">
                          <span className="font-medium text-slate-200">{d.nutrient}</span>
                          <div className="flex items-center space-x-3">
                            <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                              d.status === 'Optimum' ? 'bg-emerald-500/20 text-emerald-400' : 'bg-rose-500/20 text-rose-400'
                            }`}>
                              {d.status}
                            </span>
                            {d.deduction > 0 && (
                              <span className="text-rose-400 font-bold">-{d.deduction.toFixed(1)} pts</span>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Advisory Notes */}
                  <div className="p-4 rounded-xl bg-slate-900/60 border border-white/5 space-y-2">
                    <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Agronomist Advisory Instructions</span>
                    <ul className="space-y-2 text-sm text-slate-300">
                      {soilResult.advisory_notes.map((note: string, i: number) => (
                        <li key={i} className="flex items-start space-x-2">
                          <ChevronRight size={16} className="text-agri-green flex-shrink-0 mt-0.5" />
                          <span>{note}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              ) : (
                <div className="m-auto text-center space-y-3">
                  <div className="w-16 h-16 rounded-full bg-white/5 border border-white/10 flex items-center justify-center mx-auto text-slate-400">
                    <Beaker size={28} />
                  </div>
                  <div>
                    <h3 className="text-white font-bold">Awaiting Audit Execution</h3>
                    <p className="text-xs text-slate-400 mt-0.5">Submit soil telemetry data inputs to audit quality index.</p>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Crop Recommendation Result */}
          {activeTab === 'crop' && (
            <div className="glass-panel rounded-2xl p-6 border border-white/5 min-h-[400px] flex flex-col justify-between">
              {cropResult ? (
                <div className="space-y-6">
                  <div>
                    <h3 className="text-xl font-bold text-white">Crop Suitability Diagnostic</h3>
                    <p className="text-xs text-slate-400 mt-0.5">Top suitable matches predicted using the Random Forest ML classifier</p>
                  </div>

                  <div className="space-y-4">
                    {cropResult.recommendations.map((rec: any, idx: number) => (
                      <div key={idx} className="p-4 rounded-xl bg-slate-900/60 border border-white/5 space-y-3">
                        <div className="flex justify-between items-center">
                          <div className="flex items-center space-x-3">
                            <span className="text-lg font-bold text-white">{idx + 1}. {rec.crop}</span>
                            {idx === 0 && (
                              <span className="px-2 py-0.5 bg-agri-green/20 text-agri-green rounded text-[10px] font-bold uppercase tracking-wider">Best Match</span>
                            )}
                          </div>
                          <span className="text-sm font-bold text-agri-green">{rec.confidence}% suitability</span>
                        </div>

                        {/* Suitability match progress bar */}
                        <div className="w-full h-1.5 bg-slate-950 rounded-full overflow-hidden border border-white/5">
                          <div 
                            className="h-full bg-gradient-to-r from-agri-green to-teal-400" 
                            style={{ width: `${rec.confidence}%` }}
                          />
                        </div>

                        <p className="text-xs text-slate-300 flex items-start space-x-1.5 pt-1">
                          <Info size={14} className="text-agri-green flex-shrink-0 mt-0.5" />
                          <span><strong>Tips: </strong>{rec.tips}</span>
                        </p>
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="m-auto text-center space-y-3">
                  <div className="w-16 h-16 rounded-full bg-white/5 border border-white/10 flex items-center justify-center mx-auto text-slate-400">
                    <Activity size={28} />
                  </div>
                  <div>
                    <h3 className="text-white font-bold">Awaiting Recommendation Call</h3>
                    <p className="text-xs text-slate-400 mt-0.5">Submit soil and microclimates parameters to trigger crop recommendation.</p>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Yield Result */}
          {activeTab === 'yield' && (
            <div className="glass-panel rounded-2xl p-6 border border-white/5 min-h-[400px] flex flex-col justify-between">
              {yieldResult ? (
                <div className="space-y-6">
                  <div>
                    <h3 className="text-xl font-bold text-white">Expected Crop Yield Analytics</h3>
                    <p className="text-xs text-slate-400 mt-0.5">Calculated production outputs for <span className="text-agri-green font-semibold">{yieldResult.crop}</span></p>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="p-5 rounded-xl bg-slate-900/60 border border-white/5 flex flex-col items-center justify-center text-center space-y-2">
                      <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Estimated Biomass</span>
                      <div className="text-4xl font-black text-white">{yieldResult.expected_yield_tons} <span className="text-sm font-semibold text-slate-400">Tons/Acre</span></div>
                      <span className="px-2.5 py-0.5 rounded-full bg-emerald-500/20 text-emerald-400 text-xs font-bold">{yieldResult.yield_category} Yield Class</span>
                    </div>

                    <div className="p-5 rounded-xl bg-slate-900/60 border border-white/5 flex flex-col items-center justify-center text-center space-y-2">
                      <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Production Output</span>
                      <div className="text-3xl font-black text-white">{yieldResult.production_estimate_bags_50kg} <span className="text-sm font-semibold text-slate-400">Bags (50kg)</span></div>
                      <p className="text-[11px] text-slate-400">Estimate calculated for a single cultivated acre parcel.</p>
                    </div>
                  </div>

                  {/* Stress Risk Factors */}
                  <div className="p-4 rounded-xl bg-slate-900/60 border border-white/5 space-y-3">
                    <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Crop Stress Risk Factors</span>
                    <div className="space-y-2">
                      {yieldResult.risk_factors.map((risk: string, i: number) => (
                        <div key={i} className="flex items-center space-x-2.5 text-sm p-3 rounded-lg bg-white/5 border border-white/5">
                          <div className={`w-2 h-2 rounded-full ${
                            risk.includes('Optimal') ? 'bg-emerald-400 shadow-[0_0_6px_#34d399]' : 'bg-rose-500 shadow-[0_0_6px_#f43f5e]'
                          }`} />
                          <span className="text-slate-300">{risk}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              ) : (
                <div className="m-auto text-center space-y-3">
                  <div className="w-16 h-16 rounded-full bg-white/5 border border-white/10 flex items-center justify-center mx-auto text-slate-400">
                    <TrendingUp size={28} />
                  </div>
                  <div>
                    <h3 className="text-white font-bold">Awaiting Yield Run</h3>
                    <p className="text-xs text-slate-400 mt-0.5">Submit values to calculate tons/acre production yields and risk parameters.</p>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Predictions;
