import { useEffect, useState, useContext } from 'react';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend } from 'chart.js';
import { Line } from 'react-chartjs-2';
import { RefreshContext } from '../App';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

const API_BASE = 'http://127.0.0.1:8000/api';

export default function BrandComparison() {
  const [brands, setBrands] = useState([]);
  const [loading, setLoading] = useState(true);
  const { refreshTrigger, setLastUpdated } = useContext(RefreshContext);

  useEffect(() => {
    fetch(`${API_BASE}/brands/`)
      .then(res => res.json())
      .then(data => {
        setBrands(data);
        setLoading(false);
        setLastUpdated(new Date());
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, [refreshTrigger, setLastUpdated]);

  if (loading && brands.length === 0) return <div className="loader-container"><div className="spinner"></div></div>;

  const chartData = {
    labels: brands.map(b => b.brand),
    datasets: [
      {
        label: 'Average Price (₹)',
        data: brands.map(b => b.avg_price),
        borderColor: '#3b82f6',
        backgroundColor: '#3b82f6',
        yAxisID: 'y',
        tension: 0.4
      },
      {
        label: 'Average Discount (%)',
        data: brands.map(b => b.avg_discount),
        borderColor: '#10b981',
        backgroundColor: '#10b981',
        yAxisID: 'y1',
        tension: 0.4
      }
    ]
  };

  const chartOptions = {
    responsive: true,
    interaction: { mode: 'index', intersect: false },
    scales: {
      y: { type: 'linear', display: true, position: 'left', ticks: { color: '#cbd5e1' }, grid: { color: 'rgba(255,255,255,0.05)' } },
      y1: { type: 'linear', display: true, position: 'right', grid: { drawOnChartArea: false }, ticks: { color: '#cbd5e1' } },
      x: { ticks: { color: '#cbd5e1' }, grid: { display: false } }
    },
    plugins: {
      legend: { labels: { color: '#cbd5e1' } }
    }
  };

  return (
    <div>
      <h1 className="page-title">Brand Comparison</h1>
      
      <div className="glass-card" style={{ marginBottom: '2rem' }}>
        <Line options={chartOptions} data={chartData} />
      </div>

      <div className="glass-card">
        <h3 className="card-title" style={{ marginBottom: '1rem', color: '#fff' }}>Detailed Metrics</h3>
        <table className="glass-table">
          <thead>
            <tr>
              <th>Brand</th>
              <th>Avg Pricing</th>
              <th>Avg Discount</th>
              <th>Avg Rating</th>
              <th>Sentiment Score</th>
            </tr>
          </thead>
          <tbody>
            {brands.map(brand => (
              <tr key={brand.brand}>
                <td style={{ fontWeight: 600 }}>{brand.brand}</td>
                <td>₹{brand.avg_price}</td>
                <td>{brand.avg_discount}%</td>
                <td>{brand.avg_rating} / 5</td>
                <td>
                  <span className={`badge ${brand.avg_sentiment > 0.2 ? 'positive' : brand.avg_sentiment < 0 ? 'negative' : 'neutral'}`}>
                    {brand.avg_sentiment}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
