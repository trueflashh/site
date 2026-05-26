# -*- coding: utf-8 -*-
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
import pandas as pd
from datetime import datetime
import json
import os

app = FastAPI()

os.makedirs("data", exist_ok=True)
CARDBOARD_FILE = "data/cardboard.json"
TRUCKS_FILE = "data/trucks.json"

def init_data():
    if not os.path.exists(CARDBOARD_FILE):
        with open(CARDBOARD_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f)
    if not os.path.exists(TRUCKS_FILE):
        with open(TRUCKS_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f)

init_data()

def add_cardboard(operation, weight, price_per_kg, comment=""):
    with open(CARDBOARD_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    record = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "operation": operation,
        "weight": float(weight),
        "price_per_kg": float(price_per_kg),
        "total_price": float(weight) * float(price_per_kg),
        "comment": comment
    }
    data.append(record)
    with open(CARDBOARD_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def add_truck(carrier, cost, comment=""):
    with open(TRUCKS_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    record = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "carrier": carrier,
        "cost": float(cost),
        "comment": comment
    }
    data.append(record)
    with open(TRUCKS_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_stats():
    with open(CARDBOARD_FILE, 'r', encoding='utf-8') as f:
        cardboard = json.load(f)
    with open(TRUCKS_FILE, 'r', encoding='utf-8') as f:
        trucks = json.load(f)
    
    total_bought = sum(r["total_price"] for r in cardboard if r["operation"] == "buy")
    total_sold = sum(r["total_price"] for r in cardboard if r["operation"] == "sell")
    total_trucks = sum(t["cost"] for t in trucks)
    
    return {
        "bought": total_bought,
        "sold": total_sold,
        "trucks": total_trucks,
        "profit": total_sold - total_bought - total_trucks
    }

def get_html(stats):
    profit_class = "profit" if stats["profit"] >= 0 else "loss"
    return f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Учет логистики картона</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }}
        .container {{ max-width: 600px; margin: 0 auto; }}
        .card {{
            background: white;
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }}
        h1 {{ color: #333; font-size: 24px; margin-bottom: 5px; }}
        h2 {{ color: #555; font-size: 18px; margin-bottom: 15px; }}
        .stats-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
        }}
        .stat-card {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
        }}
        .stat-label {{ font-size: 14px; color: #666; margin-bottom: 5px; }}
        .stat-value {{ font-size: 24px; font-weight: bold; color: #667eea; }}
        .profit {{ color: #10b981; }}
        .loss {{ color: #ef4444; }}
        input, select {{
            width: 100%;
            padding: 12px;
            margin: 8px 0;
            border: 2px solid #e5e7eb;
            border-radius: 8px;
            font-size: 14px;
        }}
        button {{
            width: 100%;
            padding: 12px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            cursor: pointer;
            margin-top: 10px;
        }}
        button:hover {{ background: #5a67d8; transform: translateY(-2px); }}
        .export-btn {{ background: #10b981; }}
        .export-btn:hover {{ background: #059669; }}
        hr {{ margin: 20px 0; border: none; border-top: 1px solid #e5e7eb; }}
        @media (max-width: 500px) {{
            .stats-grid {{ grid-template-columns: 1fr; }}
            .container {{ padding: 0; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="card">
            <h1>Logistics Management</h1>
            <p style="color: #666; font-size: 14px;">Cardboard & Trucks</p>
        </div>

        <div class="card">
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-label">Покупки</div>
                    <div class="stat-value">{stats["bought"]:.2f} ₽</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">Продажи</div>
                    <div class="stat-value">{stats["sold"]:.2f} ₽</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">Транспорт</div>
                    <div class="stat-value">{stats["trucks"]:.2f} ₽</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">Прибыль</div>
                    <div class="stat-value {profit_class}">{stats["profit"]:.2f} ₽</div>
                </div>
            </div>
        </div>

        <div class="card">
            <h2>Cardboard Operation</h2>
            <form action="/add_cardboard" method="post">
                <select name="operation" required>
                    <option value="buy">Buy</option>
                    <option value="sell">Sell</option>
                </select>
                <input type="number" step="0.1" name="weight" placeholder="Вес (кг)" required>
                <input type="number" step="0.01" name="price_per_kg" placeholder="Цена за кг (₽)" required>
                <input type="text" name="comment" placeholder="Комментарий (optional)">
                <button type="submit">Add Operation</button>
            </form>
        </div>

        <div class="card">
            <h2>Truck Order</h2>
            <form action="/add_truck" method="post">
                <input type="text" name="carrier" placeholder="Перевозчик name" required>
                <input type="number" step="0.01" name="cost" placeholder="Стоимость (₽)" required>
                <input type="text" name="comment" placeholder="Комментарий (optional)">
                <button type="submit">Добавить машину</button>
            </form>
        </div>

        <div class="card">
            <h2>Export Data</h2>
            <a href="/export" style="text-decoration: none;">
                <button class="export-btn">Export to Excel</button>
            </a>
            <p style="margin-top: 10px; color: #666; font-size: 12px; text-align: center;">
                File will be saved in program folder
            </p>
        </div>
    </div>
</body>
</html>
    """

@app.get("/", response_class=HTMLResponse)
async def home():
    return get_html(get_stats())

@app.post("/add_cardboard")
async def add_cardboard_route(
    operation: str = Form(...),
    weight: float = Form(...),
    price_per_kg: float = Form(...),
    comment: str = Form("")
):
    add_cardboard(operation, weight, price_per_kg, comment)
    return HTMLResponse("""
    <html>
        <head>
            <script>
                alert("Operation added!");
                window.location.href = "/";
            </script>
        </head>
    </html>
    """)

@app.post("/add_truck")
async def add_truck_route(
    carrier: str = Form(...),
    cost: float = Form(...),
    comment: str = Form("")
):
    add_truck(carrier, cost, comment)
    return HTMLResponse("""
    <html>
        <head>
            <script>
                alert("Truck added!");
                window.location.href = "/";
            </script>
        </head>
    </html>
    """)

@app.get("/export")
async def export_to_excel():
    with open(CARDBOARD_FILE, 'r', encoding='utf-8') as f:
        cardboard = json.load(f)
    with open(TRUCKS_FILE, 'r', encoding='utf-8') as f:
        trucks = json.load(f)
    
    filename = f"logistics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    
    try:
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            if cardboard:
                pd.DataFrame(cardboard).to_excel(writer, sheet_name="Cardboard", index=False)
            if trucks:
                pd.DataFrame(trucks).to_excel(writer, sheet_name="Trucks", index=False)
            
            stats = get_stats()
            summary = pd.DataFrame([stats])
            summary.to_excel(writer, sheet_name="Summary", index=False)
        
        return HTMLResponse(f"""
        <html>
            <head>
                <script>
                    alert("File {filename} created!\\nPath: {os.getcwd()}");
                    window.location.href = "/";
                </script>
            </head>
        </html>
        """)
    except Exception as e:
        return HTMLResponse(f"""
        <html>
            <head>
                <script>
                    alert("Error: {str(e)}");
                    window.location.href = "/";
                </script>
            </head>
        </html>
        """)

if __name__ == "__main__":
    import uvicorn
    print("=" * 50)
    print("Application started!")
    print("Open in browser: http://127.0.0.1:8000")
    print("=" * 50)
    uvicorn.run(app, host="127.0.0.1", port=8000)
