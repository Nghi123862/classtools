import { useEffect, useRef } from 'react';
import { createChart } from 'lightweight-charts';

// eslint-disable-next-line react/prop-types
export default function TradingChart({ lastTick }) {
  const chartContainerRef = useRef(null);
  const candlestickSeriesRef = useRef(null);
  const chartRef = useRef(null);

  // Khởi tạo biểu đồ (Chỉ chạy 1 lần khi mount)
  useEffect(() => {
    if (!chartContainerRef.current) return;

    const chart = createChart(chartContainerRef.current, {
      width: chartContainerRef.current.clientWidth || 800,
      height: chartContainerRef.current.clientHeight || 400,
      layout: {
        background: { type: 'solid', color: 'transparent' },
        textColor: '#8B94A6',
      },
      grid: {
        vertLines: { color: 'rgba(255, 255, 255, 0.05)' },
        horzLines: { color: 'rgba(255, 255, 255, 0.05)' },
      },
      crosshair: { mode: 0 },
      rightPriceScale: { borderColor: 'rgba(255, 255, 255, 0.1)' },
      timeScale: {
        borderColor: 'rgba(255, 255, 255, 0.1)',
        timeVisible: true,
        secondsVisible: true,
      },
    });

    const candlestickSeries = chart.addCandlestickSeries({
      upColor: '#14F195',
      downColor: '#FF3B30',
      borderVisible: false,
      wickUpColor: '#14F195',
      wickDownColor: '#FF3B30',
    });

    const resizeObserver = new ResizeObserver(entries => {
      if (entries.length === 0 || entries[0].target !== chartContainerRef.current) return;
      const newRect = entries[0].contentRect;
      chart.applyOptions({ width: newRect.width, height: newRect.height });
    });
    resizeObserver.observe(chartContainerRef.current);

    chartRef.current = chart;
    candlestickSeriesRef.current = candlestickSeries;

    return () => {
      resizeObserver.disconnect();
      chart.remove();
    };
  }, []);

  // Cập nhật dữ liệu từ Tick mới
  useEffect(() => {
    if (lastTick && candlestickSeriesRef.current) {
      const formattedTick = {
        time: new Date(lastTick.timestamp).getTime() / 1000,
        open: lastTick.open,
        high: lastTick.high,
        low: lastTick.low,
        close: lastTick.close,
      };
      candlestickSeriesRef.current.update(formattedTick);
    }
  }, [lastTick]);

  return <div ref={chartContainerRef} style={{ width: '100%', height: '100%', position: 'absolute', top: 0, left: 0 }} />;
}
