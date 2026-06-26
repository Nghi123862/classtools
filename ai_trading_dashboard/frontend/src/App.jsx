import { useState, useEffect } from 'react';
import { Activity } from 'lucide-react';
import './App.css';
import TradingChart from './components/TradingChart';
import AIAssistant from './components/AIAssistant';

function App() {
  const [currentPrice, setCurrentPrice] = useState(65000);
  const [lastTick, setLastTick] = useState(null);
  const [taData, setTaData] = useState({ rsi: 50, macd: 0, macd_signal: 0 });
  const [activeMarket, setActiveMarket] = useState('BTC/USDT');
  const [aiStatus, setAiStatus] = useState({ status: 'checking', model: '' });

  useEffect(() => {
    const ws = new WebSocket('ws://localhost:8000/ws/market');

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setCurrentPrice(data.close);
      setLastTick(data);
      if (data.ta) {
        setTaData(data.ta);
      }
    };

    ws.onclose = () => {
      console.log('WS Disconnected. Reconnecting...');
      // Reconnect logic could be added here
    };

    // Kiểm tra trạng thái AI định kỳ
    const checkAI = async () => {
      try {
        const resp = await fetch('http://localhost:8000/api/ai-status');
        const data = await resp.json();
        setAiStatus(data);
      } catch (e) {
        setAiStatus({ status: 'offline', model: '' });
      }
    };
    checkAI();
    const aiInterval = setInterval(checkAI, 10000);

    return () => {
      ws.close();
      clearInterval(aiInterval);
    };
  }, []);

  const markets = [
    { id: 'BTC/USDT', name: 'Bitcoin', price: 65000.00, change: '+2.4%' },
    { id: 'ETH/USDT', name: 'Ethereum', price: 3450.25, change: '+1.2%' },
    { id: 'SOL/USDT', name: 'Solana', price: 145.80, change: '-0.5%' },
    { id: 'BNB/USDT', name: 'Binance Coin', price: 590.10, change: '+3.1%' },
  ];

  return (
    <div className="app-container">
      {/* Header */}
      <header className="top-nav glass-panel">
        <div className="logo-area">
          <Activity size={28} className="logo-icon" />
          <span>Gemma<span className="text-muted">TradeAI</span></span>
        </div>
        
        <div className="nav-stats">
          <div className="stat-item">
            <span className="stat-label">24H Volume</span>
            <span className="stat-value">$14.2B</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Market Status</span>
            <span className="stat-value text-up">BULLISH</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">AI Status</span>
            <span className="stat-value" style={{ color: aiStatus.status === 'online' ? '#00C2FF' : '#FF3B30' }}>
              {aiStatus.status === 'online' ? `ONLINE (${aiStatus.model})` : 'OFFLINE'}
            </span>
          </div>
        </div>
      </header>

      {/* Left Sidebar */}
      <aside className="market-sidebar">
        <div className="section-title">Danh mục Crypto</div>
        {markets.map(m => (
          <div 
            key={m.id} 
            className={`market-card ${activeMarket === m.id ? 'active' : ''}`}
            onClick={() => setActiveMarket(m.id)}
          >
            <div className="flex-row justify-between items-center">
              <span className="symbol-name">{m.name}</span>
              <span className={m.change.startsWith('+') ? 'text-up' : 'text-down'}>{m.change}</span>
            </div>
            <div className="symbol-price">
              ${m.id === 'BTC/USDT' ? currentPrice.toLocaleString('en-US', {minimumFractionDigits: 2}) : m.price.toLocaleString('en-US', {minimumFractionDigits: 2})}
            </div>
          </div>
        ))}
        
        <div className="section-title" style={{ marginTop: '20px' }}>Chỉ báo kỹ thuật (TA)</div>
        <div className="market-card">
          <div className="flex-row justify-between items-center" style={{ marginBottom: 8}}>
            <span>RSI (14)</span>
            <span className={taData.rsi > 70 ? 'text-down' : taData.rsi < 30 ? 'text-up' : 'text-muted'}>
              {taData.rsi.toFixed(2)} 
              <span style={{ marginLeft: 4 }}>
                ({taData.rsi > 70 ? 'Overbought' : taData.rsi < 30 ? 'Oversold' : 'Neutral'})
              </span>
            </span>
          </div>
          <div className="flex-row justify-between items-center">
            <span>MACD</span>
            <span className={taData.macd > taData.macd_signal ? 'text-up' : 'text-down'}>
              {taData.macd > taData.macd_signal ? 'BULLISH' : 'BEARISH'}
            </span>
          </div>
        </div>
      </aside>

      {/* Main Chart Area */}
      <main className="main-chart-area glass-panel">
        <div className="chart-header">
          <div className="main-price-display">
            <h2>{activeMarket}</h2>
            <span className="huge-price">${currentPrice.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2})}</span>
            <span className="price-change text-up"><Activity size={20} /> ĐANG GIAO DỊCH</span>
          </div>
          <div className="flex-row gap-4">
             <button className="market-card active" style={{ padding: '8px 16px', margin: '0 4px', width: 'auto' }}>1m</button>
             <button className="market-card" style={{ padding: '8px 16px', margin: '0 4px', width: 'auto' }}>5m</button>
             <button className="market-card" style={{ padding: '8px 16px', margin: '0 4px', width: 'auto' }}>1h</button>
          </div>
        </div>
        
        <div className="chart-container-wrapper">
           <TradingChart lastTick={lastTick} />
        </div>
      </main>

      {/* Right Sidebar - AI Assistant */}
      <AIAssistant currentPrice={currentPrice} taData={taData} />

    </div>
  );
}

export default App;
