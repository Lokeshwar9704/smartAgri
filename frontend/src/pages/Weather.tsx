import React, { useEffect, useState } from 'react';
import api from '../services/api';
import { 
  CloudSun, Wind, Droplet, Sun, AlertTriangle, Info, Calendar 
} from 'lucide-react';
import { 
  LineChart as ReLineChart, Line, XAxis as ReXAxis, YAxis as ReYAxis, 
  CartesianGrid as ReCartesianGrid, Tooltip as ReTooltip, ResponsiveContainer as ReResponsiveContainer,
  Legend
} from 'recharts';

interface WeatherForecast {
  lat: number;
  lon: number;
  current: {
    temp: number;
    humidity: number;
    wind_speed: number;
    weather: Array<{ description: string; main: string; icon: string }>;
  };
  daily: Array<{
    dt: number;
    temp: { min: number; max: number; day: number };
    humidity: number;
    pop: number;
    weather: Array<{ description: string; main: string; icon: string }>;
  }>;
}

const Weather: React.FC = () => {
  const [city, setCity] = useState('Hyderabad');
  const [forecast, setForecast] = useState<WeatherForecast | null>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchWeather = async () => {
    setLoading(true);
    try {
      // coordinates mapped based on target agricultural cities
      const coords: Record<string, { lat: number; lon: number }> = {
        Hyderabad: { lat: 17.3850, lon: 78.4867 },
        Delhi: { lat: 28.6139, lon: 77.2090 },
        Mumbai: { lat: 19.0760, lon: 72.8777 },
        Bangalore: { lat: 12.9716, lon: 77.5946 },
        Chennai: { lat: 13.0827, lon: 80.2707 }
      };
      
      const pos = coords[city] || coords['Hyderabad'];
      
      const forecastRes = await api.get(`/api/weather/forecast?city=${city}&lat=${pos.lat}&lon=${pos.lon}`);
      setForecast(forecastRes.data);

      const histRes = await api.get(`/api/weather/history?city=${city}&limit=10`);
      setHistory(histRes.data.reverse());
    } catch (err) {
      console.error('Weather load error:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWeather();
  }, [city]);

  if (loading && !forecast) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="w-10 h-10 border-4 border-agri-green border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  // Get active farming warnings based on rain probability
  const farmingAlerts: string[] = [];
  forecast?.daily.forEach((day, index) => {
    if (day.pop >= 0.8) {
      const dayName = new Date(day.dt * 1000).toLocaleDateString([], { weekday: 'long' });
      farmingAlerts.push(`⚠️ Heavy rainfall forecast for ${dayName} (${Math.round(day.pop * 100)}%). Delay any planned chemical fertilizer spraying.`);
    }
    if (day.temp.max > 38) {
      const dayName = new Date(day.dt * 1000).toLocaleDateString([], { weekday: 'long' });
      farmingAlerts.push(`🔥 High thermal stress warning on ${dayName} (${Math.round(day.temp.max)}°C). Increase irrigation schedules to prevent soil drying.`);
    }
  });

  if (farmingAlerts.length === 0) {
    farmingAlerts.push("✅ Standard microclimate conditions predicted. No immediate seasonal alerts.");
  }

  return (
    <div className="space-y-6">
      {/* Title & Filter */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center space-y-2 md:space-y-0">
        <div>
          <h1 className="text-3xl font-extrabold text-white tracking-wide">Weather Integration</h1>
          <p className="text-sm text-slate-400 mt-0.5">Microclimate agricultural indicators and forecasts</p>
        </div>
        <select
          value={city}
          onChange={(e) => setCity(e.target.value)}
          className="px-4 py-2.5 glass-input focus:bg-slate-900 border-white/10"
        >
          <option value="Hyderabad">Hyderabad Region</option>
          <option value="Delhi">Delhi Region</option>
          <option value="Mumbai">Mumbai Region</option>
          <option value="Bangalore">Bangalore Region</option>
          <option value="Chennai">Chennai Region</option>
        </select>
      </div>

      {/* Current Weather Card */}
      {forecast && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="glass-panel rounded-2xl p-6 border border-white/5 lg:col-span-1 flex flex-col justify-between">
            <div className="space-y-4">
              <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Current Microclimate</span>
              <div className="flex items-center space-x-4">
                {/* Weather emoji representation */}
                <div className="text-5xl">
                  {forecast.current.weather[0].main === 'Rain' ? '🌧️' : 
                   forecast.current.weather[0].main === 'Clouds' ? '⛅' : '☀️'}
                </div>
                <div>
                  <div className="text-4xl font-extrabold text-white">{forecast.current.temp}°C</div>
                  <div className="text-xs text-slate-400 capitalize">{forecast.current.weather[0].description}</div>
                </div>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4 mt-6 border-t border-white/5 pt-6">
              <div className="flex items-center space-x-2.5">
                <div className="p-2 rounded-lg bg-white/5 text-blue-400">
                  <Droplet size={18} />
                </div>
                <div>
                  <div className="text-xs text-slate-400">Humidity</div>
                  <div className="text-sm font-bold text-slate-200">{forecast.current.humidity}%</div>
                </div>
              </div>

              <div className="flex items-center space-x-2.5">
                <div className="p-2 rounded-lg bg-white/5 text-teal-400">
                  <Wind size={18} />
                </div>
                <div>
                  <div className="text-xs text-slate-400">Wind Velocity</div>
                  <div className="text-sm font-bold text-slate-200">{forecast.current.wind_speed} m/s</div>
                </div>
              </div>
            </div>
          </div>

          {/* Seasonal Alerts */}
          <div className="glass-panel rounded-2xl p-6 border border-white/5 lg:col-span-2 space-y-4">
            <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider flex items-center space-x-1">
              <AlertTriangle size={14} className="text-agri-green" />
              <span>Farming Advisors & Notifications</span>
            </span>

            <div className="space-y-2.5">
              {farmingAlerts.map((alert, i) => (
                <div key={i} className="p-3.5 rounded-xl bg-white/5 border border-white/5 text-sm text-slate-300">
                  {alert}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* 7-Day Forecast Grid */}
      <div className="space-y-3">
        <h2 className="text-lg font-bold text-white tracking-wide flex items-center space-x-2">
          <Calendar size={18} className="text-agri-green" />
          <span>7-Day Agricultural Forecast</span>
        </h2>

        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-3">
          {forecast?.daily.map((day, i) => {
            const dateObj = new Date(day.dt * 1000);
            const weekday = dateObj.toLocaleDateString([], { weekday: 'short' });
            const dayNum = dateObj.toLocaleDateString([], { day: 'numeric', month: 'short' });
            
            return (
              <div key={i} className="glass-panel rounded-xl p-4 border border-white/5 flex flex-col items-center justify-between text-center space-y-3">
                <div className="space-y-0.5">
                  <div className="text-sm font-bold text-white">{weekday}</div>
                  <div className="text-[10px] text-slate-400">{dayNum}</div>
                </div>
                
                <div className="text-3xl">
                  {day.weather[0].main === 'Rain' ? '🌧️' : 
                   day.weather[0].main === 'Clouds' ? '⛅' : '☀️'}
                </div>

                <div className="space-y-1">
                  <div className="text-xs text-slate-400 capitalize truncate max-w-[80px]">{day.weather[0].description}</div>
                  <div className="text-xs font-bold text-slate-200">
                    {Math.round(day.temp.max)}° / {Math.round(day.temp.min)}°
                  </div>
                </div>

                <div className="w-full border-t border-white/5 pt-2 text-[10px] text-slate-400 flex items-center justify-center space-x-1">
                  <Droplet size={10} className="text-blue-400" />
                  <span>Rain: {Math.round(day.pop * 100)}%</span>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Historical Weather Charts */}
      {history.length > 0 && (
        <div className="glass-panel rounded-2xl p-6 border border-white/5 space-y-4">
          <h2 className="text-lg font-bold text-white tracking-wide">Historical Temperature Logs</h2>
          <div className="h-64 w-full">
            <ReResponsiveContainer width="100%" height="100%">
              <ReLineChart data={history} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <ReCartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <ReXAxis 
                  dataKey="timestamp" 
                  tickFormatter={(t) => new Date(t).toLocaleDateString([], { day: 'numeric', month: 'short' })}
                  stroke="#94a3b8"
                  fontSize={11}
                />
                <ReYAxis stroke="#94a3b8" fontSize={11} />
                <ReTooltip 
                  contentStyle={{ backgroundColor: 'rgba(15, 23, 42, 0.95)', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }}
                  labelFormatter={(t) => new Date(t).toLocaleString()}
                />
                <Legend verticalAlign="top" height={36} iconType="circle" wrapperStyle={{ fontSize: '12px' }} />
                <Line name="Temperature" type="monotone" dataKey="temp" stroke="#ea580c" strokeWidth={2.5} dot={true} />
                <Line name="Humidity" type="monotone" dataKey="humidity" stroke="#3b82f6" strokeWidth={2} dot={true} />
              </ReLineChart>
            </ReResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
};

export default Weather;
