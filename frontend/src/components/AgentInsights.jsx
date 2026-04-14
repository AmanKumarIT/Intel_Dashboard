import { useEffect, useState, useContext } from 'react';
import { Sparkles, TrendingUp, AlertTriangle, Info } from 'lucide-react';
import { RefreshContext } from '../App';

const API_BASE = 'http://127.0.0.1:8000/api';

export default function AgentInsights() {
  const [insights, setInsights] = useState([]);
  const [loading, setLoading] = useState(true);
  const { refreshTrigger, setLastUpdated } = useContext(RefreshContext) || {};

  useEffect(() => {
    fetch(`${API_BASE}/insights/`)
      .then(res => res.json())
      .then(data => {
        setInsights(data);
        setLoading(false);
        if(setLastUpdated) setLastUpdated(new Date());
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, [refreshTrigger, setLastUpdated]);

  if (loading && insights.length === 0) return <div>Loading insights...</div>;

  const getIcon = (type) => {
    switch(type) {
      case 'positive': return <TrendingUp className="t-success" size={24} style={{ color: 'var(--success)' }}/>;
      case 'negative': return <AlertTriangle className="t-danger" size={24} style={{ color: 'var(--danger)' }}/>;
      case 'warning': return <AlertTriangle className="t-warning" size={24} style={{ color: 'var(--warning)' }}/>;
      default: return <Info className="t-info" size={24} style={{ color: 'var(--accent)' }}/>;
    }
  };

  return (
    <div className="glass-card">
      <div className="flex-between" style={{ marginBottom: '1.5rem' }}>
        <h3 className="card-title flex-between gap-2" style={{ margin: 0, color: 'var(--text-main)', fontSize: '1.25rem' }}>
          <Sparkles size={20} color="var(--accent)" /> AI Agent Insights
        </h3>
      </div>
      
      <div className="insights-list flex-col gap-2">
        {insights.map((insight, idx) => (
          <div key={idx} className={`insight-alert ${insight.type}`}>
            {getIcon(insight.type)}
            <div className="insight-content">
              <h4>{insight.title}</h4>
              <p dangerouslySetInnerHTML={{ __html: insight.description.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>') }} />
            </div>
          </div>
        ))}
        {insights.length === 0 && <p>No significant insights found at this time.</p>}
      </div>
    </div>
  );
}
