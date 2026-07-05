import React, { useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { 
  LayoutDashboard, 
  Sprout, 
  Flame, 
  CloudSun, 
  Bot, 
  ShieldAlert, 
  LogOut, 
  Menu, 
  X,
  LineChart
} from 'lucide-react';

interface SidebarProps {
  isOpen: boolean;
  setIsOpen: (open: boolean) => void;
}

const Sidebar: React.FC<SidebarProps> = ({ isOpen, setIsOpen }) => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const navItems = [
    { to: '/', label: 'Dashboard', icon: LayoutDashboard, role: 'farmer' },
    { to: '/predictions', label: 'Predictions & Advisories', icon: Sprout, role: 'farmer' },
    { to: '/disease', label: 'Disease Detection', icon: Flame, role: 'farmer' },
    { to: '/weather', label: 'Weather Forecast', icon: CloudSun, role: 'farmer' },
    { to: '/assistant', label: 'AI Farming Assistant', icon: Bot, role: 'farmer' },
    { to: '/admin', label: 'Admin Control', icon: ShieldAlert, role: 'admin' },
  ];

  // Filter based on user role. Admin can see farmer routes, but Farmer cannot see Admin routes.
  const filteredItems = navItems.filter(item => {
    if (item.role === 'admin' && user?.role !== 'admin') {
      return false;
    }
    return true;
  });

  return (
    <>
      {/* Mobile Top Bar */}
      <div className="lg:hidden w-full h-16 glass-panel fixed top-0 left-0 flex items-center justify-between px-4 z-40">
        <div className="flex items-center space-x-2">
          <span className="text-xl">🌱</span>
          <span className="font-bold text-white tracking-wide">SmartAgri</span>
        </div>
        <button 
          onClick={() => setIsOpen(!isOpen)} 
          className="text-white hover:text-agri-green p-1 transition"
        >
          {isOpen ? <X size={24} /> : <Menu size={24} />}
        </button>
      </div>

      {/* Sidebar Overlay for Mobile */}
      {isOpen && (
        <div 
          className="fixed inset-0 bg-slate-950/70 backdrop-blur-sm lg:hidden z-40" 
          onClick={() => setIsOpen(false)}
        />
      )}

      {/* Sidebar Panel */}
      <aside className={`
        fixed top-0 bottom-0 left-0 z-50 w-64 glass-panel flex flex-col justify-between px-4 py-6 
        transition-all duration-300 ease-in-out lg:translate-x-0
        ${isOpen ? 'translate-x-0' : '-translate-x-full'}
        ${isOpen ? 'top-0' : 'top-16 lg:top-0'}
      `}>
        <div>
          {/* Logo */}
          <div className="hidden lg:flex items-center space-x-3 px-3 py-2 mb-8">
            <span className="text-3xl">🌱</span>
            <div className="flex flex-col">
              <span className="font-bold text-lg text-white leading-tight">SmartAgri</span>
              <span className="text-[10px] text-agri-green font-semibold tracking-wider uppercase">Precision Platform</span>
            </div>
          </div>

          {/* Navigation Links */}
          <nav className="space-y-1.5">
            {filteredItems.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  onClick={() => setIsOpen(false)}
                  className={({ isActive }) => `
                    flex items-center space-x-3 px-4 py-3 rounded-xl font-medium text-sm transition-all duration-300
                    ${isActive 
                      ? 'bg-gradient-to-r from-agri-green/25 to-agri-accent/15 text-white border-l-2 border-agri-green shadow-[0_0_15px_-3px_rgba(0,245,212,0.2)]' 
                      : 'text-slate-400 hover:text-white hover:bg-white/5'}
                  `}
                >
                  <Icon size={18} />
                  <span>{item.label}</span>
                </NavLink>
              );
            })}
          </nav>
        </div>

        {/* User Card & Logout */}
        <div className="space-y-4">
          <div className="flex items-center space-x-3 px-3 py-2 rounded-xl bg-white/5 border border-white/5">
            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-agri-green to-agri-accent flex items-center justify-center font-bold text-white shadow-md">
              {user?.username.slice(0, 2).toUpperCase() || 'US'}
            </div>
            <div className="flex flex-col truncate">
              <span className="text-sm font-semibold text-white leading-tight">{user?.username || 'Farmer'}</span>
              <span className="text-[10px] text-slate-400 capitalize">{user?.role || 'Farmer'} Node</span>
            </div>
          </div>

          <button
            onClick={handleLogout}
            className="w-full flex items-center justify-center space-x-2 px-4 py-3 rounded-xl border border-rose-500/20 text-rose-400 hover:text-white hover:bg-rose-500/10 transition duration-300 font-medium text-sm"
          >
            <LogOut size={16} />
            <span>Sign Out</span>
          </button>
        </div>
      </aside>
    </>
  );
};

export default Sidebar;
