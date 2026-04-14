import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom';
import { LayoutDashboard, BarChart3, PackageSearch, RefreshCcw, Power } from 'lucide-react';
import { useState, useEffect, createContext, useContext } from 'react';
import Dashboard from './pages/Dashboard';
import BrandComparison from './pages/BrandComparison';
import ProductDrilldown from './pages/ProductDrilldown';

export const RefreshContext = createContext();

function Sidebar({ autoRefresh, setAutoRefresh, lastUpdated, pipelineStatus }) {
  const isOnline = pipelineStatus?.status === 'online';
  const lastPipelineUpdate = pipelineStatus?.last_pipeline_update 
    ? new Date(pipelineStatus.last_pipeline_update * 1000).toLocaleTimeString() 
    : 'Pending';

  return (
    <div className="sidebar flex-col justify-between" style={{ display: 'flex', height: '100%' }}>
      <div>
        <div className="sidebar-title">Luggage Intel.</div>
        <nav className="flex-col gap-2">
          <NavLink to="/" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
            <LayoutDashboard size={20} /> Overview
          </NavLink>
          <NavLink to="/brands" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
            <BarChart3 size={20} /> Brand Comparison
          </NavLink>
          <NavLink to="/products" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
            <PackageSearch size={20} /> Product Drilldown
          </NavLink>
        </nav>
      </div>
      
      <div className="sidebar-footer" style={{ padding: '1rem', borderTop: '1px solid rgba(255,255,255,0.1)', marginTop: 'auto' }}>
        <div className="flex-between" style={{ marginBottom: '0.8rem', fontSize: '0.85rem' }}>
          <span style={{ color: isOnline ? 'var(--success)' : '#ef4444', display: 'flex', alignItems: 'center', gap: '6px' }}>
            <span style={{ width: '8px', height: '8px', borderRadius: '50%', background: 'currentColor' }}></span>
            Pipeline: {isOnline ? 'Online' : 'Offline'}
          </span>
        </div>

        <div className="flex-between" style={{ marginBottom: '0.5rem', fontSize: '0.85rem', color: '#94a3b8' }}>
          <span>Auto-Refresh</span>
          <button 
            onClick={() => setAutoRefresh(!autoRefresh)}
            style={{ 
              background: 'none', border: 'none', cursor: 'pointer', 
              color: autoRefresh ? 'var(--success)' : '#64748b',
              display: 'flex', alignItems: 'center'
            }}
          >
            <Power size={18} />
          </button>
        </div>
        <div style={{ fontSize: '0.75rem', color: '#64748b', display: 'flex', flexDirection: 'column', gap: '4px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
             <RefreshCcw size={12} className={autoRefresh ? 'spin' : ''} />
             UI sync: {lastUpdated ? lastUpdated.toLocaleTimeString() : 'Never'}
          </div>
          <div style={{ opacity: 0.7 }}>
             Data fresh: {lastPipelineUpdate}
          </div>
        </div>
      </div>
    </div>
  );
}


function App() {
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [refreshTrigger, setRefreshTrigger] = useState(0);
  const [lastUpdated, setLastUpdated] = useState(null);
  const [pipelineStatus, setPipelineStatus] = useState({ status: 'connecting', last_pipeline_update: 0 });

  const fetchStatus = async () => {
    try {
      const res = await fetch('http://127.0.0.1:8000/api/status/');
      const data = await res.json();
      setPipelineStatus(data);
    } catch (err) {
      console.error("Status fetch failed:", err);
      setPipelineStatus(prev => ({ ...prev, status: 'offline' }));
    }
  };

  useEffect(() => {
    fetchStatus();
    let interval;
    if (autoRefresh) {
      interval = setInterval(() => {
        setRefreshTrigger(prev => prev + 1);
        fetchStatus();
        setLastUpdated(new Date());
      }, 30000);
    }
    return () => clearInterval(interval);
  }, [autoRefresh]);

  return (
    <RefreshContext.Provider value={{ refreshTrigger, setLastUpdated, pipelineStatus }}>
      <BrowserRouter>
        <div className="app-container">
          <Sidebar 
            autoRefresh={autoRefresh} 
            setAutoRefresh={setAutoRefresh} 
            lastUpdated={lastUpdated} 
            pipelineStatus={pipelineStatus}
          />
          <main className="main-content">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/brands" element={<BrandComparison />} />
              <Route path="/products" element={<ProductDrilldown />} />
            </Routes>
          </main>
        </div>
      </BrowserRouter>
    </RefreshContext.Provider>
  );
}


export default App;
