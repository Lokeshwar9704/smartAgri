import React, { useEffect, useState } from 'react';
import api from '../services/api';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer 
} from 'recharts';
import { 
  Users, Cpu, Activity, ShieldCheck, Trash2, ShieldAlert,
  AlertCircle, RefreshCw, BarChart3, Database 
} from 'lucide-react';

interface SystemAnalytics {
  users_count: number;
  reports_count: number;
  disease_count: number;
  readings_count: number;
  devices_count: number;
  average_soil_health_score: number;
  system_status: string;
  api_rate_limit_hits: number;
}

interface UserProfile {
  _id: string;
  username: string;
  email: string;
  role: string;
  created_at: string;
}

const Admin: React.FC = () => {
  const [analytics, setAnalytics] = useState<SystemAnalytics | null>(null);
  const [users, setUsers] = useState<UserProfile[]>([]);
  const [modelsData, setModelsData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    const fetchAdminData = async () => {
      try {
        const analyticsRes = await api.get('/api/admin/analytics');
        setAnalytics(analyticsRes.data);

        const usersRes = await api.get('/api/admin/users');
        setUsers(usersRes.data);

        const modelsRes = await api.get('/api/admin/models');
        // Map dictionary into list for Recharts format
        const formatted = Object.keys(modelsRes.data).map(key => ({
          name: key,
          Accuracy: modelsRes.data[key].Accuracy * 100,
          Precision: modelsRes.data[key].Precision * 100,
          Recall: modelsRes.data[key].Recall * 100,
          F1_Score: modelsRes.data[key].F1_Score * 100,
        }));
        setModelsData(formatted);
      } catch (err) {
        console.error('Failed to load admin telemetry:', err);
        setError('Error loading administration details. Verify permissions.');
      } finally {
        setLoading(false);
      }
    };

    fetchAdminData();
  }, [refreshKey]);

  const handleDeleteUser = async (username: string) => {
    if (!window.confirm(`Are you sure you want to permanently delete user account "${username}"?`)) {
      return;
    }
    try {
      await api.delete(`/api/admin/users/${username}`);
      setRefreshKey(prev => prev + 1); // Trigger data reload
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to delete user.');
    }
  };

  if (loading && !analytics) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="w-10 h-10 border-4 border-agri-green border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Title */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-extrabold text-white tracking-wide">Admin Dashboard</h1>
          <p className="text-sm text-slate-400 mt-0.5">Control center for users accounts, database models, and ML tracking</p>
        </div>
        <button 
          onClick={() => setRefreshKey(prev => prev + 1)}
          className="p-2 bg-slate-900 border border-white/10 hover:border-agri-green/30 text-white rounded-xl transition duration-300"
        >
          <RefreshCw size={18} />
        </button>
      </div>

      {error && (
        <div className="px-4 py-3 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-400 text-sm flex items-center space-x-2">
          <AlertCircle size={16} />
          <span>{error}</span>
        </div>
      )}

      {/* Grid: Stats analytics counters */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="glass-panel rounded-2xl p-5 border border-white/5 flex items-center justify-between">
          <div>
            <span className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Registered Nodes</span>
            <div className="text-2xl font-black text-white mt-1">{analytics?.users_count}</div>
          </div>
          <Users className="text-agri-green" size={28} />
        </div>

        <div className="glass-panel rounded-2xl p-5 border border-white/5 flex items-center justify-between">
          <div>
            <span className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">IoT Sensor Telemetries</span>
            <div className="text-2xl font-black text-white mt-1">{analytics?.readings_count}</div>
          </div>
          <Database className="text-blue-400" size={28} />
        </div>

        <div className="glass-panel rounded-2xl p-5 border border-white/5 flex items-center justify-between">
          <div>
            <span className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Disease Scans</span>
            <div className="text-2xl font-black text-white mt-1">{analytics?.disease_count}</div>
          </div>
          <Activity className="text-rose-400" size={28} />
        </div>

        <div className="glass-panel rounded-2xl p-5 border border-white/5 flex items-center justify-between">
          <div>
            <span className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Mean Soil Index</span>
            <div className="text-2xl font-black text-white mt-1">{analytics?.average_soil_health_score}/100</div>
          </div>
          <ShieldCheck className="text-emerald-400" size={28} />
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* MLflow Model Performance Benchmark */}
        <div className="glass-panel rounded-2xl p-6 border border-white/5 lg:col-span-2 space-y-4">
          <h2 className="text-lg font-bold text-white tracking-wide flex items-center space-x-2">
            <BarChart3 size={18} className="text-agri-green" />
            <span>ML Classifier Performance Benchmarks</span>
          </h2>
          <div className="h-72 w-full pt-2">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={modelsData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="name" stroke="#94a3b8" fontSize={11} />
                <YAxis domain={[80, 100]} stroke="#94a3b8" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: 'rgba(15, 23, 42, 0.95)', borderColor: 'rgba(255,255,255,0.1)' }} />
                <Legend iconType="circle" wrapperStyle={{ fontSize: '11px' }} />
                <Bar name="Accuracy" dataKey="Accuracy" fill="#00F5D4" radius={[4, 4, 0, 0]} />
                <Bar name="Precision" dataKey="Precision" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                <Bar name="Recall" dataKey="Recall" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
                <Bar name="F1-Score" dataKey="F1_Score" fill="#ec4899" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* System Settings & Telemetry Status */}
        <div className="glass-panel rounded-2xl p-6 border border-white/5 lg:col-span-1 space-y-4">
          <h2 className="text-lg font-bold text-white tracking-wide flex items-center space-x-2">
            <Cpu size={18} className="text-agri-green" />
            <span>System Telemetries</span>
          </h2>
          
          <div className="space-y-3.5 pt-1 text-sm">
            <div className="flex justify-between items-center py-2.5 border-b border-white/5">
              <span className="text-slate-300">Gateway Status</span>
              <span className="text-emerald-400 font-bold">Online (Active)</span>
            </div>
            <div className="flex justify-between items-center py-2.5 border-b border-white/5">
              <span className="text-slate-300">MQTT Mosquitto Broker</span>
              <span className="text-emerald-400 font-bold">Listening</span>
            </div>
            <div className="flex justify-between items-center py-2.5 border-b border-white/5">
              <span className="text-slate-300">Active IoT Nodes</span>
              <span className="text-agri-green font-bold">{analytics?.devices_count} Probes</span>
            </div>
            <div className="flex justify-between items-center py-2.5 border-b border-white/5">
              <span className="text-slate-300">API Gateway Calls</span>
              <span className="text-slate-300 font-bold">{analytics?.api_rate_limit_hits} / hr</span>
            </div>
            <div className="flex justify-between items-center py-2.5">
              <span className="text-slate-300">MLflow Experiment Registry</span>
              <span className="text-slate-400 italic">2 Runs Logged</span>
            </div>
          </div>
        </div>
      </div>

      {/* User Management Panel */}
      <div className="glass-panel rounded-2xl p-6 border border-white/5 space-y-4">
        <h2 className="text-lg font-bold text-white tracking-wide flex items-center space-x-2">
          <Users size={18} className="text-agri-green" />
          <span>User Accounts Administration</span>
        </h2>
        
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-900 text-slate-400 uppercase text-[10px] font-bold tracking-wider border-b border-white/5">
              <tr>
                <th className="px-6 py-3.5">Username</th>
                <th className="px-6 py-3.5">Email</th>
                <th className="px-6 py-3.5">Role</th>
                <th className="px-6 py-3.5">Date Created</th>
                <th className="px-6 py-3.5 text-center">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5 text-slate-200">
              {users.map((u) => (
                <tr key={u._id} className="hover:bg-white/5 transition">
                  <td className="px-6 py-4 font-semibold text-white">{u.username}</td>
                  <td className="px-6 py-4 text-slate-300">{u.email}</td>
                  <td className="px-6 py-4">
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${
                      u.role === 'admin' ? 'bg-agri-green/10 border border-agri-green/20 text-agri-green' : 'bg-slate-800 text-slate-400'
                    }`}>
                      {u.role}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-slate-400">{new Date(u.created_at).toLocaleDateString()}</td>
                  <td className="px-6 py-4 text-center">
                    <button
                      onClick={() => handleDeleteUser(u.username)}
                      className="p-1.5 rounded-lg border border-rose-500/20 text-rose-400 hover:text-white hover:bg-rose-500/10 transition"
                      title="Terminate Account"
                    >
                      <Trash2 size={15} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Admin;
