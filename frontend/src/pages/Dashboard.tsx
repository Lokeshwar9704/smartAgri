import React, { useEffect, useState } from 'react';
import api, { socket } from '../services/api';
import { 
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend 
} from 'recharts';
import { 
  Heart, CloudSun, Flame, TrendingUp, AlertTriangle, Cpu, HelpCircle, 
  Droplet, Thermometer, ShieldCheck, Sun, Info
} from 'lucide-react';

interface TelemetryData {
  device_id: string;
  nitrogen: number;
  phosphorus: number;
  potassium: number;
  temperature: number;
  humidity: number;
  ph: number;
  rainfall: number;
  created_at: string;
}

interface DashboardSummary {
  user: { username: string; role: string };
  soil_health: { score: number; condition: string; fertility_rating: string };
  crop_recommendation: { recommendations: Array<{ crop: string; confidence: number; tips: string }> };
  yield_prediction: { expected_yield_tons: number; production_estimate_bags_50kg: number; yield_category: string };
  irrigation: { irrigation_required: boolean; schedule: string };
  disease_alerts_count: number;
  active_devices: Array<{ device_id: string; status: string }>;
}

const Dashboard: React.FC = () => {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [liveReading, setLiveReading] = useState<TelemetryData | null>(null);
  const [history, setHistory] = useState<TelemetryData[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const res = await api.get('/api/dashboard/summary');
        setSummary(res.data);
        
        // Fetch historical readings for the charts
        if (res.data.active_devices.length > 0) {
          const deviceId = res.data.active_devices[0].device_id;
          const histRes = await api.get(`/api/iot/history/${deviceId}?limit=15`);
          setHistory(histRes.data.reverse()); // Chronological sort
          if (histRes.data.length > 0) {
            setLiveReading(histRes.data[histRes.data.length - 1]);
          }
        }
      } catch (err) {
        console.error('Error fetching dashboard summary:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();

    // 2. Connect WebSockets for live streams
    socket.connect();
    
    socket.on('telemetry_update', (data: TelemetryData) => {
      setLiveReading(data);
      // Append to local chart data, keeping only recent 15
      setHistory((prev) => {
        const updated = [...prev, data];
        if (updated.length > 15) return updated.slice(1);
        return updated;
      });
      // Incrementally refresh device statuses
      setSummary((prev) => {
        if (!prev) return null;
        const updatedDevices = prev.active_devices.map(d => 
          d.device_id === data.device_id ? { ...d, status: 'Online' } : d
        );
        return { ...prev, active_devices: updatedDevices };
      });
    });

    socket.on('notification', (notif: { type: string; title: string; message: string }) => {
      // Trigger browser notification or simple custom visual banners
      console.log('Push notification received:', notif);
      if (notif.type === 'disease_alert' && summary) {
        setSummary(prev => prev ? { ...prev, disease_alerts_count: prev.disease_alerts_count + 1 } : null);
      }
    });

    return () => {
      socket.off('telemetry_update');
      socket.off('notification');
      socket.disconnect();
    };
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="flex flex-col items-center space-y-4">
          <div className="w-12 h-12 border-4 border-agri-green border-t-transparent rounded-full animate-spin" />
          <span className="text-slate-400 text-sm font-semibold tracking-wider">Syncing dashboard telemetry...</span>
        </div>
      </div>
    );
  }

  const latestSoilScore = summary?.soil_health.score || 0;
  const bestCrop = summary?.crop_recommendation?.recommendations[0]?.crop || 'None';
  const expectedYield = summary?.yield_prediction.expected_yield_tons || 0;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center space-y-2 md:space-y-0">
        <div>
          <h1 className="text-3xl font-extrabold text-white tracking-wide">Farming Cockpit</h1>
          <p className="text-sm text-slate-400 mt-0.5">
            Real-time telemetry and AI recommendations for <span className="text-agri-green font-semibold">User: {summary?.user.username}</span>
          </p>
        </div>
        <div className="px-4 py-2 rounded-xl bg-slate-900 border border-white/5 flex items-center space-x-3">
          <div className="w-2.5 h-2.5 rounded-full bg-agri-green animate-ping" />
          <span className="text-xs text-slate-300 font-semibold tracking-wider uppercase">Live Link Active</span>
        </div>
      </div>

      {/* Grid: 4 Core Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
        {/* Soil Card */}
        <div className="glass-card glass-card-hover p-6 flex items-center justify-between">
          <div className="space-y-2">
            <span className="text-xs text-slate-400 uppercase font-semibold tracking-wider">Soil Diagnostics</span>
            <div className="text-2xl font-bold text-white flex items-baseline space-x-1">
              <span>{latestSoilScore}</span>
              <span className="text-xs text-slate-400">/100</span>
            </div>
            <span className={`inline-block px-2 py-0.5 rounded-full text-[10px] font-bold ${
              latestSoilScore >= 80 ? 'bg-emerald-500/20 text-emerald-400' :
              latestSoilScore >= 50 ? 'bg-amber-500/20 text-amber-400' : 'bg-rose-500/20 text-rose-400'
            }`}>
              {summary?.soil_health.condition || 'No Data'}
            </span>
          </div>
          <div className="w-14 h-14 rounded-full border-4 border-agri-green/10 flex items-center justify-center relative">
            <Heart className="text-agri-green" size={24} />
            <div className="absolute inset-0 rounded-full border-t-4 border-agri-green animate-spin" style={{ animationDuration: '3s' }} />
          </div>
        </div>

        {/* Recommended Crop Card */}
        <div className="glass-card glass-card-hover p-6 flex items-center justify-between">
          <div className="space-y-2">
            <span className="text-xs text-slate-400 uppercase font-semibold tracking-wider">Top Recommended Crop</span>
            <div className="text-2xl font-bold text-white truncate max-w-[150px]">{bestCrop}</div>
            <div className="flex items-center space-x-1 text-[11px] text-slate-400">
              <ShieldCheck size={12} className="text-agri-green" />
              <span>Confidence: {summary?.crop_recommendation?.recommendations[0]?.confidence || 0}%</span>
            </div>
          </div>
          <div className="w-12 h-12 rounded-xl bg-gradient-to-tr from-agri-green/10 to-teal-500/10 flex items-center justify-center border border-white/5 text-agri-green">
            <Sun size={24} />
          </div>
        </div>

        {/* Yield Estimate Card */}
        <div className="glass-card glass-card-hover p-6 flex items-center justify-between">
          <div className="space-y-2">
            <span className="text-xs text-slate-400 uppercase font-semibold tracking-wider">Yield Forecast</span>
            <div className="text-2xl font-bold text-white flex items-baseline space-x-1">
              <span>{expectedYield}</span>
              <span className="text-xs text-slate-400">Tons/Acre</span>
            </div>
            <div className="flex items-center space-x-1 text-[11px] text-slate-400">
              <TrendingUp size={12} className="text-emerald-400" />
              <span>Category: {summary?.yield_prediction.yield_category || 'N/A'}</span>
            </div>
          </div>
          <div className="w-12 h-12 rounded-xl bg-gradient-to-tr from-emerald-500/10 to-teal-500/10 flex items-center justify-center border border-white/5 text-emerald-400">
            <TrendingUp size={24} />
          </div>
        </div>

        {/* Disease Alerts Card */}
        <div className="glass-card glass-card-hover p-6 flex items-center justify-between">
          <div className="space-y-2">
            <span className="text-xs text-slate-400 uppercase font-semibold tracking-wider">Disease Warnings</span>
            <div className="text-2xl font-bold text-rose-400 flex items-baseline space-x-1">
              <span>{summary?.disease_alerts_count || 0}</span>
              <span className="text-xs text-slate-400">Active</span>
            </div>
            <span className={`inline-block px-2 py-0.5 rounded-full text-[10px] font-bold ${
              (summary?.disease_alerts_count || 0) > 0 ? 'bg-rose-500/20 text-rose-400 animate-pulse' : 'bg-slate-800 text-slate-400'
            }`}>
              {(summary?.disease_alerts_count || 0) > 0 ? 'Action Required' : 'All Clear'}
            </span>
          </div>
          <div className={`w-12 h-12 rounded-xl flex items-center justify-center border ${
            (summary?.disease_alerts_count || 0) > 0 ? 'bg-rose-500/10 border-rose-500/20 text-rose-400' : 'bg-white/5 border-white/5 text-slate-400'
          }`}>
            <Flame size={24} />
          </div>
        </div>
      </div>

      {/* Live IoT Sensor Telemetries */}
      <div className="glass-panel rounded-2xl p-6 border border-white/5 space-y-5">
        <div className="flex justify-between items-center">
          <div className="flex items-center space-x-3">
            <div className="w-3 h-3 rounded-full status-online animate-ping" />
            <h2 className="text-lg font-bold text-white tracking-wide">Live Probe Telemetries</h2>
          </div>
          <span className="text-xs text-slate-400 font-medium">Node ID: {liveReading?.device_id || 'None'}</span>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="p-4 rounded-xl bg-slate-900/60 border border-white/5 flex flex-col space-y-1.5">
            <span className="text-xs text-slate-400 font-semibold flex items-center space-x-1">
              <Thermometer size={14} className="text-orange-400" />
              <span>Temperature</span>
            </span>
            <span className="text-xl font-extrabold text-white">{liveReading?.temperature ? `${liveReading.temperature}°C` : 'N/A'}</span>
          </div>

          <div className="p-4 rounded-xl bg-slate-900/60 border border-white/5 flex flex-col space-y-1.5">
            <span className="text-xs text-slate-400 font-semibold flex items-center space-x-1">
              <Droplet size={14} className="text-blue-400" />
              <span>Humidity</span>
            </span>
            <span className="text-xl font-extrabold text-white">{liveReading?.humidity ? `${liveReading.humidity}%` : 'N/A'}</span>
          </div>

          <div className="p-4 rounded-xl bg-slate-900/60 border border-white/5 flex flex-col space-y-1.5">
            <span className="text-xs text-slate-400 font-semibold flex items-center space-x-1">
              <HelpCircle size={14} className="text-purple-400" />
              <span>pH Level</span>
            </span>
            <span className="text-xl font-extrabold text-white">{liveReading?.ph ? `${liveReading.ph}` : 'N/A'}</span>
          </div>

          <div className="p-4 rounded-xl bg-slate-900/60 border border-white/5 flex flex-col space-y-1.5">
            <span className="text-xs text-slate-400 font-semibold flex items-center space-x-1">
              <CloudSun size={14} className="text-sky-400" />
              <span>Rainfall</span>
            </span>
            <span className="text-xl font-extrabold text-white">{liveReading?.rainfall ? `${liveReading.rainfall} mm` : 'N/A'}</span>
          </div>
        </div>

        {/* NPK progress bar indicators */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2">
          {/* Nitrogen */}
          <div className="space-y-1.5">
            <div className="flex justify-between text-xs font-semibold">
              <span className="text-slate-300">Nitrogen (N)</span>
              <span className="text-agri-green">{liveReading?.nitrogen || 0} mg/kg</span>
            </div>
            <div className="w-full h-2 bg-slate-900 rounded-full overflow-hidden border border-white/5">
              <div 
                className="h-full bg-gradient-to-r from-agri-green to-teal-400 transition-all duration-500" 
                style={{ width: `${Math.min(100, ((liveReading?.nitrogen || 0) / 150) * 100)}%` }}
              />
            </div>
          </div>

          {/* Phosphorus */}
          <div className="space-y-1.5">
            <div className="flex justify-between text-xs font-semibold">
              <span className="text-slate-300">Phosphorus (P)</span>
              <span className="text-teal-400">{liveReading?.phosphorus || 0} mg/kg</span>
            </div>
            <div className="w-full h-2 bg-slate-900 rounded-full overflow-hidden border border-white/5">
              <div 
                className="h-full bg-gradient-to-r from-teal-400 to-indigo-400 transition-all duration-500" 
                style={{ width: `${Math.min(100, ((liveReading?.phosphorus || 0) / 150) * 100)}%` }}
              />
            </div>
          </div>

          {/* Potassium */}
          <div className="space-y-1.5">
            <div className="flex justify-between text-xs font-semibold">
              <span className="text-slate-300">Potassium (K)</span>
              <span className="text-agri-accent">{liveReading?.potassium || 0} mg/kg</span>
            </div>
            <div className="w-full h-2 bg-slate-900 rounded-full overflow-hidden border border-white/5">
              <div 
                className="h-full bg-gradient-to-r from-indigo-400 to-agri-accent transition-all duration-500" 
                style={{ width: `${Math.min(100, ((liveReading?.potassium || 0) / 250) * 100)}%` }}
              />
            </div>
          </div>
        </div>
      </div>

      {/* Grid: Charts & Details */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recharts Analytics LineChart */}
        <div className="glass-panel rounded-2xl p-6 border border-white/5 lg:col-span-2 space-y-4">
          <h2 className="text-lg font-bold text-white tracking-wide">Historical Soil Health Telemetry</h2>
          <div className="h-72 w-full">
            {history.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={history} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                  <XAxis 
                    dataKey="created_at" 
                    tickFormatter={(tick) => new Date(tick).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    stroke="#94a3b8"
                    fontSize={11}
                  />
                  <YAxis stroke="#94a3b8" fontSize={11} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: 'rgba(15, 23, 42, 0.95)', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }}
                    labelFormatter={(label) => new Date(label).toLocaleString()}
                  />
                  <Legend verticalAlign="top" height={36} iconType="circle" wrapperStyle={{ fontSize: '12px' }} />
                  <Line name="Nitrogen" type="monotone" dataKey="nitrogen" stroke="#00F5D4" strokeWidth={2.5} dot={false} />
                  <Line name="Phosphorus" type="monotone" dataKey="phosphorus" stroke="#2563eb" strokeWidth={2} dot={false} />
                  <Line name="Potassium" type="monotone" dataKey="potassium" stroke="#7B2CBF" strokeWidth={2} dot={false} />
                  <Line name="Temperature" type="monotone" dataKey="temperature" stroke="#ea580c" strokeWidth={1.5} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-slate-500 text-sm">
                Awaiting telemetry logs history...
              </div>
            )}
          </div>
        </div>

        {/* Irrigation Advisory Panel */}
        <div className="glass-panel rounded-2xl p-6 border border-white/5 space-y-4 flex flex-col justify-between">
          <div>
            <h2 className="text-lg font-bold text-white tracking-wide mb-4">Irrigation Diagnostics</h2>
            
            <div className="p-4 rounded-xl bg-slate-900/60 border border-white/5 space-y-4">
              <div className="flex justify-between items-center">
                <span className="text-sm font-semibold text-slate-300">Water Flow Needed:</span>
                <span className={`px-2.5 py-0.5 rounded-full text-xs font-bold ${
                  summary?.irrigation.irrigation_required ? 'bg-emerald-500/20 text-emerald-400 animate-pulse' : 'bg-slate-800 text-slate-400'
                }`}>
                  {summary?.irrigation.irrigation_required ? 'Yes (Active)' : 'No (Delayed)'}
                </span>
              </div>

              {summary?.irrigation.irrigation_required && (
                <div className="flex justify-between items-center border-t border-white/5 pt-3">
                  <span className="text-sm font-semibold text-slate-300">Recommended Volume:</span>
                  <span className="text-sm text-agri-green font-bold">
                    {summary.irrigation.water_quantity_liters || 0} L/Acre
                  </span>
                </div>
              )}

              <div className="flex flex-col space-y-1 border-t border-white/5 pt-3">
                <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Advisory Action</span>
                <p className="text-sm text-slate-300">{summary?.irrigation.schedule}</p>
              </div>
            </div>
          </div>

          <div className="pt-4 border-t border-white/5 flex items-center space-x-2.5 text-xs text-slate-400">
            <Info size={16} className="text-agri-green flex-shrink-0" />
            <span>AI recommendation updates continuously with moisture and weather changes.</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
