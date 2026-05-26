from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from starlette.templating import Jinja2Templates
import pandas as pd
from datetime import datetime
import json
import os

app = FastAPI(title="Логистика картона")

# Создаем папки
os.makedirs("templates", exist_ok=True)
os.makedirs("data", exist_ok=True)

# Настройка шаблонов
templates = Jinja2Templates(directory="templates")

# Файлы данных
CARDBOARD_FILE = "data/cardboard.json"
TRUCKS_FILE = "data/trucks.json"

# Инициализация данных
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

def get_statistics():
    with open(CARDBOARD_FILE, 'r', encoding='utf-8') as f:
        cardboard = json.load(f)
    with open(TRUCKS_FILE, 'r', encoding='utf-8') as f:
        trucks = json.load(f)
    
    total_bought = sum(r["total_price"] for r in cardboard if r["operation"] == "buy")
    total_sold = sum(r["total_price"] for r in cardboard if r["operation"] == "sell")
    total_weight_bought = sum(r["weight"] for r in cardboard if r["operation"] == "buy")
    total_weight_sold = sum(r["weight"] for r in cardboard if r["operation"] == "sell")
    total_trucks = sum(t["cost"] for t in trucks)
    
    profit = total_sold - total_bought - total_trucks
    
    return {
        "total_bought": total_bought,
        "total_sold": total_sold,
        "profit": profit,
        "total_weight_bought": total_weight_bought,
        "total_weight_sold": total_weight_sold,
        "total_trucks": total_trucks,
        "transactions_count": len(cardboard),
        "trucks_count": len(trucks)
    }

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    stats = get_statistics()
    return templates.TemplateResponse("index.html", {"request": request, "stats": stats})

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
                alert("Операция добавлена!");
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
                alert("Машина добавлена!");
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
    
    df_cardboard = pd.DataFrame(cardboard)
    df_trucks = pd.DataFrame(trucks)
    
    filename = f"logistics_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        if not df_cardboard.empty:
            df_cardboard.to_excel(writer, sheet_name="Картон", index=False)
        if not df_trucks.empty:
            df_trucks.to_excel(writer, sheet_name="Машины", index=False)
        
        stats = get_statistics()
        summary_df = pd.DataFrame([stats])
        summary_df.to_excel(writer, sheet_name="Сводка", index=False)
    
    return HTMLResponse(f"""
    <html>
        <head>
            <script>
                alert("Файл {filename} создан в папке с программой!");
                window.location.href = "/";
            </script>
        </head>
    </html>
    """)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
