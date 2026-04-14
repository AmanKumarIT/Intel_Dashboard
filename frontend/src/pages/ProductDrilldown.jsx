import { useEffect, useState, useContext } from 'react';
import { Search } from 'lucide-react';
import { RefreshContext } from '../App';

const API_BASE = 'http://127.0.0.1:8000/api';

export default function ProductDrilldown() {
  const [brands, setBrands] = useState([]);
  const [selectedBrand, setSelectedBrand] = useState('Safari');
  const [products, setProducts] = useState([]);
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const { refreshTrigger } = useContext(RefreshContext) || {};

  useEffect(() => {
    fetch(`${API_BASE}/brands/`)
      .then(res => res.json())
      .then(data => {
        setBrands(data.map(b => b.brand));
      });
  }, [refreshTrigger]);

  useEffect(() => {
    if (!selectedBrand) return;
    setLoading(true);
    fetch(`${API_BASE}/brand/${selectedBrand}`)
      .then(res => res.json())
      .then(data => {
        setProducts(data.products || []);
        if (data.products?.length > 0) {
          fetchProductDetails(data.products[0].id);
        } else {
          setLoading(false);
          setSelectedProduct(null);
        }
      });
  }, [selectedBrand, refreshTrigger]);

  const fetchProductDetails = (id) => {
    setLoading(true);
    fetch(`${API_BASE}/product/${id}`)
      .then(res => res.json())
      .then(data => {
        setSelectedProduct(data);
        setLoading(false);
      });
  };

  return (
    <div style={{ display: 'flex', gap: '2rem', height: 'calc(100vh - 4rem)' }}>
      {/* Sidebar for Product Selection */}
      <div className="glass-card" style={{ width: '300px', overflowY: 'auto' }}>
        <h3 className="card-title">Filter by Brand</h3>
        <select 
          style={{ width: '100%', padding: '0.5rem', marginBottom: '1.5rem', background: 'rgba(0,0,0,0.5)', color: 'white', border: '1px solid var(--border)', borderRadius: '4px' }}
          value={selectedBrand} onChange={e => setSelectedBrand(e.target.value)}
        >
          {brands.map(b => <option key={b} value={b}>{b}</option>)}
        </select>
        
        <h3 className="card-title flex-between">Products <span className="badge neutral">{products.length}</span></h3>
        <div className="flex-col gap-2" style={{ marginTop: '1rem' }}>
          {products.map(p => (
            <div 
              key={p.id} 
              onClick={() => fetchProductDetails(p.id)}
              style={{
                padding: '0.75rem', 
                background: selectedProduct?.id === p.id ? 'rgba(59, 130, 246, 0.2)' : 'rgba(255,255,255,0.02)',
                borderLeft: selectedProduct?.id === p.id ? '3px solid var(--accent)' : '3px solid transparent',
                cursor: 'pointer', borderRadius: '4px'
              }}
            >
              <div style={{ fontSize: '0.85rem', fontWeight: 500, color: 'var(--text-main)' }}>{p.title.length > 40 ? p.title.substring(0, 40) + '...' : p.title}</div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>₹{p.price} | {p.rating} ★</div>
            </div>
          ))}
        </div>
      </div>

      {/* Main Details Area */}
      <div className="glass-card" style={{ flex: 1, overflowY: 'auto' }}>
        {loading ? (
          <div className="loader-container"><div className="spinner"></div></div>
        ) : selectedProduct ? (
          <div>
            <div className="flex-between">
              <div>
                <h2 style={{ fontSize: '1.5rem', marginBottom: '0.5rem' }}>{selectedProduct.title}</h2>
                <div style={{ display: 'flex', gap: '1rem', color: 'var(--text-muted)' }}>
                  <span>Price: ₹{selectedProduct.price} <strike>₹{selectedProduct.original_price}</strike> ({selectedProduct.discount_percent}% off)</span>
                  <span>Rating: {selectedProduct.rating} ★ ({selectedProduct.review_count} reviews)</span>
                </div>
              </div>
              <a href={selectedProduct.url} target="_blank" rel="noreferrer" style={{ padding: '0.5rem 1rem', background: 'var(--accent)', color: 'white', textDecoration: 'none', borderRadius: '6px' }}>View on Amazon</a>
            </div>

            <hr style={{ borderColor: 'var(--border)', margin: '1.5rem 0' }} />

            <h3 className="card-title">Theme Sentiment Analysis</h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem', margin: '1rem 0' }}>
              {Object.entries(selectedProduct.themes_summary || {}).map(([theme, counts]) => (
                <div key={theme} style={{ background: 'rgba(255,255,255,0.05)', padding: '1rem', borderRadius: '8px' }}>
                  <h4 style={{ textTransform: 'capitalize', marginBottom: '0.5rem' }}>{theme}</h4>
                  <div style={{ display: 'flex', gap: '0.5rem' }}>
                    <span style={{ color: 'var(--success)', fontSize: '0.85rem' }}>+{counts.positive} Positive</span>
                    <span style={{ color: 'var(--danger)', fontSize: '0.85rem' }}>-{counts.negative} Negative</span>
                  </div>
                </div>
              ))}
              {Object.keys(selectedProduct.themes_summary || {}).length === 0 && (
                <p style={{ color: 'var(--text-muted)' }}>No specific themes detected for this product.</p>
              )}
            </div>

            <h3 className="card-title" style={{ marginTop: '2rem' }}>Sample Reviews <span className="badge neutral">{selectedProduct.reviews_sample?.length}</span></h3>
            <div className="flex-col gap-4" style={{ marginTop: '1rem' }}>
              {selectedProduct.reviews_sample?.map((review, i) => (
                <div key={i} style={{ padding: '1rem', background: 'rgba(0,0,0,0.2)', borderLeft: `3px solid var(--${review.sentiment_label === 'positive' ? 'success' : review.sentiment_label === 'negative' ? 'danger' : 'warning'})`, borderRadius: '4px' }}>
                 <p style={{ marginBottom: '0.5rem', lineHeight: 1.5 }}>"{review.text}"</p>
                 <div style={{ display: 'flex', gap: '1rem', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                   <span>Rating: {review.rating} ★</span>
                   <span>Themes: {review.themes.join(', ') || 'none'}</span>
                 </div>
                </div>
              ))}
            </div>

          </div>
        ) : (
          <div style={{ display: 'flex', height: '100%', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)' }}>
            Select a product to view details
          </div>
        )}
      </div>
    </div>
  );
}
