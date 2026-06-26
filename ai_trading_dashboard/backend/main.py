import asyncio
import json
import logging
from datetime import datetime
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import websockets
import httpx
import pandas as pd
from pydantic import BaseModel
from ta.momentum import RSIIndicator
from ta.trend import MACD
from motor.motor_asyncio import AsyncIOMotorClient

# Cấu hình logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
logger = logging.getLogger(__name__)

# Thông số cấu hình
BINANCE_WS_URL = "wss://stream.binance.com:9443/ws/btcusdt@kline_1m"
MONGO_URI = "mongodb://localhost:27017" # Cần cài đặt MongoDB chạy local
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "gemma:7b" 

# Global Variables
db_client = None
db = None
candles_collection = None
connected_clients = set()
history_candles = [] # Lưu buffer 100 nến gần nhất để tính TA

# Vòng đời ứng dụng: Mở và đóng kết nối DB, Binance WS
@asynccontextmanager
async def lifespan(app: FastAPI):
    global db_client, db, candles_collection
    
    # 1. Kết nối MongoDB
    logger.info("Connecting to MongoDB...")
    db_client = AsyncIOMotorClient(MONGO_URI)
    db = db_client.ai_trading
    candles_collection = db.btc_candles_1m
    
    # Tạo Time-Series Collection nếu chưa tồn tại
    try:
        await db.create_collection("btc_candles_1m", timeseries={
            "timeField": "timestamp",
            "metaField": "symbol",
            "granularity": "minutes"
        })
        logger.info("Created Time-Series collection for btc_candles_1m")
    except Exception as e:
        logger.info("Collection btc_candles_1m already exists or error: " + str(e))

    # 1.1 Tải lịch sử nến từ MongoDB để khởi tạo Buffer TA
    logger.info("Loading candle history for TA...")
    cursor = candles_collection.find().sort("timestamp", -1).limit(100)
    history = await cursor.to_list(length=100)
    history.reverse() # Sắp xếp theo thời gian tăng dần
    history_candles.extend(history)
    logger.info(f"Loaded {len(history_candles)} candles for TA buffer.")

    # 2. Khởi chạy luồng chạy ngầm để kéo dữ liệu từ Binance
    task = asyncio.create_task(binance_ws_worker())
    
    # 2.1 Kiểm tra kết nối với Ollama
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get("http://localhost:11434/api/tags", timeout=2.0)
            if resp.status_code == 200:
                logger.info(f"Ollama detected! Model {OLLAMA_MODEL} is ready.")
            else:
                logger.warning("Ollama API is up but returned error. Is the service running?")
    except Exception:
        logger.warning("Could not connect to Ollama at startup. Please ensure 'ollama serve' is running.")
    
    yield
    
    # 3. Dọn dẹp khi tắt Server
    task.cancel()
    db_client.close()
    logger.info("Disconnected from MongoDB")

app = FastAPI(lifespan=lifespan)

# Cho phép Frontend nhận kết nối
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def binance_ws_worker():
    """Luồng worker chạy ngầm liên tục kết nối tới Binance WebSocket"""
    while True:
        try:
            logger.info("Connecting to Binance WebSocket...")
            async with websockets.connect(BINANCE_WS_URL) as ws:
                logger.info("Connected to Binance WebSocket!")
                while True:
                    msg = await ws.recv()
                    data = json.loads(msg)
                    
                    # Trích xuất dữ liệu nến (Kline)
                    # Theo tài liệu Binance: e: Event type, E: Event time, s: Symbol, k: Kline object
                    kline = data.get('k')
                    if kline:
                        candle_data = {
                            "timestamp": datetime.fromtimestamp(kline['t'] / 1000), # Thời gian mở nến
                            "symbol": "BTC/USDT",
                            "open": float(kline['o']),
                            "high": float(kline['h']),
                            "low": float(kline['l']),
                            "close": float(kline['c']),
                            "volume": float(kline['v']),
                            "is_closed": kline['x']
                        }
                        
                        # Cập nhật buffer nến và tính TA
                        ta_data = calculate_ta(candle_data)
                        
                        # Bắn dữ liệu Tick realtime tới toàn bộ màn hình Frontend đang kết nối
                        await broadcast_to_clients(candle_data, ta_data)
                        
        except Exception as e:
            logger.error(f"Binance WS Error: {e}. Reconnecting in 5s...")
            import traceback
            logger.error(traceback.format_exc())
            await asyncio.sleep(5)

def calculate_ta(current_candle: dict):
    """Tính toán RSI và MACD dựa trên history_candles + nến hiện tại"""
    global history_candles
    
    # Tạo dataframe từ history + current tick
    # Chỉ lấy các nến đã đóng hoặc nến hiện tại đang chạy
    temp_list = history_candles.copy()
    
    # Để tính TA real-time, ta coi nến hiện tại là nến gần nhất
    temp_list.append(current_candle)
    
    if len(temp_list) < 30: # Cần tối thiểu nến để tính MACD/RSI ổn định
        return {"rsi": 50.0, "macd": 0.0, "macd_signal": 0.0}

    df = pd.DataFrame(temp_list)
    
    # Tính RSI
    rsi_series = RSIIndicator(close=df["close"], window=14).rsi()
    current_rsi = rsi_series.iloc[-1]
    
    # Tính MACD
    macd_obj = MACD(close=df["close"])
    current_macd = macd_obj.macd().iloc[-1]
    current_macd_signal = macd_obj.macd_signal().iloc[-1]
    
    # Nếu nến hiện tại đóng, đẩy vào history_candles và giữ giới hạn 100 nến
    if current_candle["is_closed"]:
        history_candles.append(current_candle)
        if len(history_candles) > 100:
            history_candles.pop(0)
            
    return {
        "rsi": float(current_rsi) if not pd.isna(current_rsi) else 50.0,
        "macd": float(current_macd) if not pd.isna(current_macd) else 0.0,
        "macd_signal": float(current_macd_signal) if not pd.isna(current_macd_signal) else 0.0
    }

async def broadcast_to_clients(data: dict, ta_data: dict = None):
    """Gửi dữ liệu tới các Client React đang mở"""
    if not connected_clients:
        return
        
    # Chuyển đổi timestamp thành string ISO hoặc số unix
    payload = data.copy()
    payload["timestamp"] = payload["timestamp"].isoformat()
    if ta_data:
        payload["ta"] = ta_data
    
    # Clean up _id for json serialization
    if "_id" in payload:
        payload.pop("_id")
        
    message = json.dumps(payload)
    for client in list(connected_clients):
        try:
            await client.send_text(message)
        except Exception:
            connected_clients.remove(client)

@app.websocket("/ws/market")
async def websocket_market_endpoint(websocket: WebSocket):
    """Endpoint WebSocket cung cấp Live Tick cho Frontend"""
    await websocket.accept()
    connected_clients.add(websocket)
    logger.info("New Frontend Client connected")
    try:
        while True:
            # Chờ nhận lệnh từ client (nếu có)
            msg = await websocket.receive_text()
            logger.info(f"Received msg from client: {msg}")
    except WebSocketDisconnect:
        connected_clients.remove(websocket)
        logger.info("Frontend Client disconnected")

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Gemma AI Trading Backend is running"}

@app.get("/api/ai-status")
async def get_ai_status():
    """Kiểm tra xem Ollama có đang chạy không"""
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get("http://localhost:11434/api/tags", timeout=1.0)
            if resp.status_code == 200:
                return {"status": "online", "model": OLLAMA_MODEL}
    except Exception:
        pass
    return {"status": "offline", "model": OLLAMA_MODEL}

class AnalyzeRequest(BaseModel):
    symbol: str
    price: float
    rsi: float
    macd: float
    macd_signal: float

@app.post("/api/analyze")
async def analyze_market(data: AnalyzeRequest):
    """Gửi dữ liệu sang Ollama để lấy phân tích chuyên sâu"""
    prompt = f"""
    Bạn là một chuyên gia phân tích kỹ thuật trade coin.
    Dữ liệu hiện tại của {data.symbol}:
    - Giá: ${data.price:,.2f}
    - RSI (14): {data.rsi:.2f}
    - MACD: {data.macd:.4f}
    - MACD Signal: {data.macd_signal:.4f}

    Hãy đưa ra nhận định ngắn gọn (2-3 câu) về xu hướng và lời khuyên (Mua, Bán, hoặc Theo dõi) bằng tiếng Việt.
    """
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(OLLAMA_URL, json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False
            }, timeout=30.0)
            
            if response.status_code == 200:
                result = response.json()
                return {"analysis": result.get("response", "Không có phản hồi từ AI.")}
            else:
                return {"analysis": f"Lỗi kết nối Ollama (Status: {response.status_code}). Hãy chắc chắn máy bạn đang chạy Ollama."}
    except Exception as e:
        logger.error(f"Ollama Error: {e}")
        return {"analysis": "Cảnh báo: Không thể kết nối tới Ollama. Hãy đảm bảo lệnh 'ollama serve' đang chạy và model gemma đã được tải."}

class ChatRequest(BaseModel):
    message: str
    symbol: str
    price: float
    rsi: float
    macd: float
    macd_signal: float

@app.post("/api/chat")
async def chat_with_ai(data: ChatRequest):
    """Xử lý câu hỏi trực tiếp từ người dùng với ngữ cảnh thị trường"""
    prompt = f"""
    Bạn là một chuyên gia phân tích trade coin. 
    Dữ liệu thị trường hiện tại của {data.symbol}:
    - Giá: ${data.price:,.2f}
    - RSI: {data.rsi:.2f}
    - MACD: {data.macd:.4f}
    - MACD Signal: {data.macd_signal:.4f}

    Người dùng hỏi: "{data.message}"
    
    Hãy trả lời dựa trên dữ liệu thị trường thực tế này một cách chuyên sâu nhưng ngắn gọn bằng tiếng Việt.
    """
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(OLLAMA_URL, json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False
            }, timeout=60.0)
            
            if response.status_code == 200:
                result = response.json()
                return {"reply": result.get("response", "AI không thể trả lời lúc này.")}
            else:
                return {"reply": "Ollama gặp lỗi khi xử lý câu hỏi của bạn."}
    except Exception as e:
        logger.error(f"Chat Error: {e}")
        return {"reply": "Lỗi kết nối AI. Hãy chắc chắn Ollama đang chạy."}
