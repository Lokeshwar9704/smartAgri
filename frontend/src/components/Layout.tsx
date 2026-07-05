import React, { useState } from 'react';
import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';

const Layout: React.FC = () => {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="min-h-screen flex flex-col lg:flex-row bg-slate-950">
      <Sidebar isOpen={sidebarOpen} setIsOpen={setSidebarOpen} />
      <main className="flex-grow min-h-screen px-4 pb-12 pt-20 lg:pt-8 lg:pl-72 lg:pr-8 overflow-x-hidden transition-all duration-300">
        <Outlet />
      </main>
    </div>
  );
};

export default Layout;
