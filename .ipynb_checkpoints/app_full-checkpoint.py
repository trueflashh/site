# -*- coding: utf-8 -*-
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from datetime import datetime, date
import pandas as pd
import json
import os

app = FastAPI(title="Логистика картона")

# Создаем папки
os.makedirs("templates", exist_ok=True)
os.makedirs("data", exist_ok=True)

# Подключаем шаблоны
templates = Jinja2Templates(directory="templates")

# Файлы для хранения данных
PURCHASES_FILE = "data/purchases.json"  # Покупки
SALES_FILE = "data/sales.json"          # Продажи
TRUCKS_FILE = "data/trucks.json"        # Машины

def init_data():
    for file in [PURCHASES_FILE, SALES_FILE, TRUCKS_FILE]:
        if not os.path.exists(file):
            with open(file, 'w', encoding='utf-8') as f:
                json.dump([], f)

init_data()

def add_purchase(date_str, location, weight, price_per_kg, comment=""):
    """Добавить покупку картона"""
    with open(PURCHASES_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    record = {
        "date": date_str,
        "location": location,
        "weight": float(weight),
        "price_per_kg": float(price_per_kg),
        "total_price": float(weight) * float(price_per_kg),
        "comment": comment,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    data.append(record)
    
    with open(PURCHASES_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def add_sale(date_str, location, weight, price_per_kg, comment=""):
    """Добавить продажу картона"""
    with open(SALES_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    record = {
        "date": date_str,
        "location": location,
        "weight": float(weight),
        "price_per_kg": float(price_per_kg),
        "total_price": float(weight) * float(price_per_kg),
        "comment": comment,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    data.append(record)
    
    with open(SALES_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def add_truck(date_str, carrier, cost, comment=""):
    """Добавить транспортные расходы"""
    with open(TRUCKS_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    record = {
        "date": date_str,
        "carrier": carrier,
        "cost": float(cost),
        "comment": comment,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    data.append(record)
    
    with open(TRUCKS_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_daily_report(target_date):
    """Получить отчет за конкретный день"""
    with open(PURCHASES_FILE, 'r', encoding='utf-8') as f:
        all_purchases = json.load(f)
    with open(SALES_FILE, 'r', encoding='utf-8') as f:
        all_sales = json.load(f)
    with open(TRUCKS_FILE, 'r', encoding='utf-8') as f:
        all_trucks = json.load(f)
    
    # Фильтруем по дате
    purchases = [p for p in all_purchases if p["date"] == target_date]
    sales = [s for s in all_sales if s["date"] == target_date]
    trucks = [t for t in all_trucks if t["date"] == target_date]
    
    total_purchases = sum(p["total_price"] for p in purchases)
    total_sales = sum(s["total_price"] for s in sales)
    total_trucks = sum(t["cost"] for t in trucks)
    profit = total_sales - total_purchases - total_trucks
    
    return {
        "date": target_date,
        "purchases": purchases,
        "sales": sales,
        "trucks": trucks,
        "total_purchases": total_purchases,
        "total_sales": total_sales,
        "total_trucks": total_trucks,
        "profit": profit
    }

def get_all_dates():
    """Получить все даты, за которые есть данные"""
    dates = set()
    
    for file in [PURCHASES_FILE, SALES_FILE, TRUCKS_FILE]:
        with open(file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            for record in data:
                dates.add(record["date"])
    
    return sorted(list(dates), reverse=True)

def get_total_stats():
    """Получить общую статистику за все время"""
    with open(PURCHASES_FILE, 'r', encoding='utf-8') as f:
        all_purchases = json.load(f)
    with open(SALES_FILE, 'r', encoding='utf-8') as f:
        all_sales = json.load(f)
    with open(TRUCKS_FILE, 'r', encoding='utf-8') as f:
        all_trucks = json.load(f)
    
    total_purchases = sum(p["total_price"] for p in all_purchases)
    total_sales = sum(s["total_price"] for s in all_sales)
    total_trucks = sum(t["cost"] for t in all_trucks)
    total_profit = total_sales - total_purchases - total_trucks
    
    total_weight_bought = sum(p["weight"] for p in all_purchases)
    total_weight_sold = sum(s["weight"] for s in all_sales)
    
    return {
        "total_purchases": total_purchases,
        "total_sales": total_sales,
        "total_trucks": total_trucks,
        "total_profit": total_profit,
        "total_weight_bought": total_weight_bought,
        "total_weight_sold": total_weight_sold,
        "purchases_count": len(all_purchases),
        "sales_count": len(all_sales),
        "trucks_count": len(all_trucks)
    }

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    today = date.today().isoformat()
    stats = get_total_stats()
    return templates.TemplateResponse("index.html", {
        "request": request,
        "today": today,
        "stats": stats
    })

@app.post("/add_purchase")
async def add_purchase_route(
    date: str = Form(...),
    location: str = Form(...),
    weight: float = Form(...),
    price_per_kg: float = Form(...),
    comment: str = Form("")
):
    add_purchase(date, location, weight, price_per_kg, comment)
    return HTMLResponse("""
    <script>
        alert("Покупка добавлена!");
        window.location.href = "/";
    </script>
    """)

@app.post("/add_sale")
async def add_sale_route(
    date: str = Form(...),
    location: str = Form(...),
    weight: float = Form(...),
    price_per_kg: float = Form(...),
    comment: str = Form("")
):
    add_sale(date, location, weight, price_per_kg, comment)
    return HTMLResponse("""
    <script>
        alert("Продажа добавлена!");
        window.location.href = "/";
    </script>
    """)

@app.post("/add_truck")
async def add_truck_route(
    date: str = Form(...),
    carrier: str = Form(...),
    cost: float = Form(...),
    comment: str = Form("")
):
    add_truck(date, carrier, cost, comment)
    return HTMLResponse("""
    <script>
        alert("Транспортные расходы добавлены!");
        window.location.href = "/";
    </script>
    """)

@app.get("/history", response_class=HTMLResponse)
async def history(request: Request, selected_date: str = None):
    if not selected_date:
        dates = get_all_dates()
        if dates:
            selected_date = dates[0]
        else:
            selected_date = date.today().isoformat()
    
    report = get_daily_report(selected_date)
    all_dates = get_all_dates()
    
    return templates.TemplateResponse("history.html", {
        "request": request,
        "report": report,
        "all_dates": all_dates,
        "selected_date": selected_date
    })

@app.get("/export")
async def export_to_excel():
    """Экспорт всех данных в Excel"""
    with open(PURCHASES_FILE, 'r', encoding='utf-8') as f:
        purchases = json.load(f)
    with open(SALES_FILE, 'r', encoding='utf-8') as f:
        sales = json.load(f)
    with open(TRUCKS_FILE, 'r', encoding='utf-8') as f:
        trucks = json.load(f)
    
    filename = f"logistics_full_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        if purchases:
            pd.DataFrame(purchases).to_excel(writer, sheet_name="Покупки", index=False)
        if sales:
            pd.DataFrame(sales).to_excel(writer, sheet_name="Продажи", index=False)
        if trucks:
            pd.DataFrame(trucks).to_excel(writer, sheet_name="Транспорт", index=False)
        
        stats = get_total_stats()
        pd.DataFrame([stats]).to_excel(writer, sheet_name="Общая статистика", index=False)
    
    return HTMLResponse(f"""
    <script>
        alert("Файл {filename} создан!");
        window.location.href = "/";
    </script>
    """)

if __name__ == "__main__":
    import uvicorn
    print("=" * 50)
    print("Приложение запущено!")
    print("Откройте в браузере: http://127.0.0.1:8000")
    print("=" * 50)
    uvicorn.run(app, host="127.0.0.1", port=8000)
