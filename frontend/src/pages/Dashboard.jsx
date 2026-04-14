import { useEffect, useState, useContext } from 'react';
import AgentInsights from '../components/AgentInsights';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, BarElement, Title, Tooltip, Legend } from 'chart.js';
import { Bar } from 'react-chartjs-2';
import { RefreshContext } from '../App';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, Title, Tooltip, Legend);

const API_BASE = 'http://127.0.0.1:8000/api';

export default function Dashboard() {
  const [overview, setOverview] = useState(null);
  const [brands, setBrands] = useState([]);
  const [loading, setLoading] = useState(true);
  const { refreshTrigger, setLastUpdated } = useContext(RefreshContext) || {};

  useEffect(() => {
    Promise.all([
      fetch(`${API_BASE}/overview/`).then(res => res.json()),
      fetch(`${API_BASE}/brands/`).then(res => res.json())
    ]).then(([overviewData, brandsData]) => {
      setOverview(overviewData);
      setBrands(brandsData);
      setLoading(false);
      if(setLastUpdated) setLastUpdated(new Date());
    }).catch(err => {
      console.error(err);
      setLoading(false);
    });
  }, [refreshTrigger, setLastUpdated]);

  if (loading && !overview) return <div className="loader-container"><div className="spinner"></div></div>;

  const chartData = {
    labels: brands.map(b => b.brand),
    datasets: [
      {
        label: 'Average Sentiment (-1.0 to 1.0)',
        data: brands.map(b => b.avg_sentiment),
        backgroundColor: 'rgba(59, 130, 246, 0.8)',
        borderRadius: 4
      }
    ]
  };

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: { position: 'top', labels: { color: '#cbd5e1' } },
      title: { display: false }
    },
    scales: {
      y: { ticks: { color: '#cbd5e1' }, grid: { color: 'rgba(255,255,255,0.05)' } },
      x: { ticks: { color: '#cbd5e1' }, grid: { display: false } }
    }
  };

  return (
    <div>
      <h1 className="page-title">Executive Overview</h1>
      
      <div className="kpi-grid">
        <div className="glass-card">
          <div className="card-title">Analyzed Brands</div>
          <div className="kpi-value">{overview?.total_brands ?? 0}</div>
        </div>
        <div className="glass-card">
          <div className="card-title">Products Tracked</div>
          <div className="kpi-value">{overview?.total_products ?? 0}</div>
        </div>
        <div className="glass-card">
          <div className="card-title">Total Reviews Analyzed</div>
          <div className="kpi-value">{overview?.total_reviews ?? 0}</div>
        </div>
        <div className="glass-card">
          <div className="card-title">Market Avg Price</div>
          <div className="kpi-value">₹{overview?.avg_price ?? 0}</div>
        </div>
      </div>

      <div className="chart-grid">
        <AgentInsights />
        
        <div className="glass-card">
          <h3 className="card-title" style={{ marginBottom: '1.5rem', color: 'var(--text-main)', fontSize: '1.25rem' }}>Sentiment Comparison</h3>
          <Bar options={chartOptions} data={chartData} />
        </div>
      </div>
    </div>
  );
}
