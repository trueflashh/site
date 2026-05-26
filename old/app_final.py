# -*- coding: utf-8 -*-
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from datetime import datetime, date
import json
import os
import uuid

app = FastAPI()

os.makedirs("data", exist_ok=True)

PURCHASES_FILE = "data/purchases.json"
SALES_FILE = "data/sales.json"
TRUCKS_FILE = "data/trucks.json"

def init_files():
    for file in [PURCHASES_FILE, SALES_FILE, TRUCKS_FILE]:
        if not os.path.exists(file):
            with open(file, 'w', encoding='utf-8') as f:
                json.dump([], f)
        else:
            # Migrate old data to add ids
            with open(file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            updated = False
            for item in data:
                if 'id' not in item:
                    item['id'] = str(uuid.uuid4())
                    updated = True
            if updated:
                with open(file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)

init_files()

def add_purchase(date_str, location, weight, price, comment):
    with open(PURCHASES_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    data.append({
        "id": str(uuid.uuid4()),
        "date": date_str,
        "location": location,
        "weight": float(weight),
        "price_per_kg": float(price),
        "total": float(weight) * float(price),
        "comment": comment,
        "created": datetime.now().strftime("%H:%M:%S")
    })
    with open(PURCHASES_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def add_sale(date_str, location, weight, price, comment):
    with open(SALES_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    data.append({
        "id": str(uuid.uuid4()),
        "date": date_str,
        "location": location,
        "weight": float(weight),
        "price_per_kg": float(price),
        "total": float(weight) * float(price),
        "comment": comment,
        "created": datetime.now().strftime("%H:%M:%S")
    })
    with open(SALES_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def add_truck(date_str, carrier, cost, comment):
    with open(TRUCKS_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    data.append({
        "id": str(uuid.uuid4()),
        "date": date_str,
        "carrier": carrier,
        "cost": float(cost),
        "comment": comment,
        "created": datetime.now().strftime("%H:%M:%S")
    })
    with open(TRUCKS_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def delete_purchase(record_id):
    with open(PURCHASES_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    data = [r for r in data if r["id"] != record_id]
    with open(PURCHASES_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def delete_sale(record_id):
    with open(SALES_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    data = [r for r in data if r["id"] != record_id]
    with open(SALES_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def delete_truck(record_id):
    with open(TRUCKS_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    data = [r for r in data if r["id"] != record_id]
    with open(TRUCKS_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_stats():
    with open(PURCHASES_FILE, 'r', encoding='utf-8') as f:
        purchases = json.load(f)
    with open(SALES_FILE, 'r', encoding='utf-8') as f:
        sales = json.load(f)
    with open(TRUCKS_FILE, 'r', encoding='utf-8') as f:
        trucks = json.load(f)
    
    total_buy = sum(p["total"] for p in purchases)
    total_sell = sum(s["total"] for s in sales)
    total_truck = sum(t["cost"] for t in trucks)
    
    return {
        "buy": total_buy,
        "sell": total_sell,
        "truck": total_truck,
        "profit": total_sell - total_buy - total_truck,
        "buy_weight": sum(p["weight"] for p in purchases),
        "sell_weight": sum(s["weight"] for s in sales),
        "buy_count": len(purchases),
        "sell_count": len(sales),
        "truck_count": len(trucks)
    }

def get_all_dates():
    dates = set()
    for file in [PURCHASES_FILE, SALES_FILE, TRUCKS_FILE]:
        with open(file, 'r', encoding='utf-8') as f:
            for item in json.load(f):
                dates.add(item["date"])
    return sorted(list(dates), reverse=True)

def get_day_report(target_date):
    with open(PURCHASES_FILE, 'r', encoding='utf-8') as f:
        purchases = [p for p in json.load(f) if p["date"] == target_date]
    with open(SALES_FILE, 'r', encoding='utf-8') as f:
        sales = [s for s in json.load(f) if s["date"] == target_date]
    with open(TRUCKS_FILE, 'r', encoding='utf-8') as f:
        trucks = [t for t in json.load(f) if t["date"] == target_date]
    
    return {
        "date": target_date,
        "purchases": purchases,
        "sales": sales,
        "trucks": trucks,
        "total_buy": sum(p["total"] for p in purchases),
        "total_sell": sum(s["total"] for s in sales),
        "total_truck": sum(t["cost"] for t in trucks),
        "profit": sum(s["total"] for s in sales) - sum(p["total"] for p in purchases) - sum(t["cost"] for t in trucks)
    }

@app.get("/")
async def home():
    stats = get_stats()
    today = date.today().isoformat()
    profit_class = "profit" if stats["profit"] >= 0 else "loss"
    
    html = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Учет картона</title>
        <style>
            * {{ margin:0; padding:0; box-sizing:border-box; }}
            body {{ font-family:Arial; background:#667eea; padding:20px; }}
            .container {{ max-width:600px; margin:0 auto; }}
            .card {{ background:white; border-radius:10px; padding:20px; margin-bottom:20px; }}
            h1 {{ color:#333; margin-bottom:10px; }}
            .nav {{ display:flex; gap:10px; margin-top:10px; }}
            .nav a, button {{ background:#667eea; color:white; padding:10px 15px; text-decoration:none; border-radius:5px; border:none; cursor:pointer; }}
            .stats {{ display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-bottom:20px; }}
            .stat {{ background:#f0f0f0; padding:10px; text-align:center; border-radius:5px; }}
            .stat-value {{ font-size:20px; font-weight:bold; color:#667eea; }}
            .profit {{ color:green; }}
            .loss {{ color:red; }}
            input, select {{ width:100%; padding:8px; margin:5px 0 10px 0; border:1px solid #ddd; border-radius:5px; }}
            .form-title {{ font-size:18px; margin-bottom:15px; color:#333; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="card">
                <h1>��� Учет логистики картона</h1>
                <div class="nav">
                    <a href="/">��� Главная</a>
                    <a href="/history">��� История</a>
                </div>
            </div>
            
            <div class="card">
                <div class="stats">
                    <div class="stat"><div>��� Покупки</div><div class="stat-value">{stats["buy"]:.2f} ₽</div><small>{stats["buy_weight"]:.1f} кг</small></div>
                    <div class="stat"><div>��� Продажи</div><div class="stat-value">{stats["sell"]:.2f} ₽</div><small>{stats["sell_weight"]:.1f} кг</small></div>
                    <div class="stat"><div>��� Транспорт</div><div class="stat-value">{stats["truck"]:.2f} ₽</div></div>
                    <div class="stat"><div>��� Прибыль</div><div class="stat-value {profit_class}">{stats["profit"]:.2f} ₽</div></div>
                </div>
            </div>
            
            <div class="card">
                <div class="form-title">��� Покупка картона</div>
                <form action="/add_purchase" method="post">
                    <input type="date" name="date" value="{today}" required>
                    <input type="text" name="location" placeholder="Место покупки" required>
                    <input type="number" step="0.1" name="weight" placeholder="Вес (кг)" required>
                    <input type="number" step="0.01" name="price" placeholder="Цена за кг (₽)" required>
                    <input type="text" name="comment" placeholder="Комментарий">
                    <button type="submit">✅ Добавить покупку</button>
                </form>
            </div>
            
            <div class="card">
                <div class="form-title">��� Продажа картона</div>
                <form action="/add_sale" method="post">
                    <input type="date" name="date" value="{today}" required>
                    <input type="text" name="location" placeholder="Место продажи" required>
                    <input type="number" step="0.1" name="weight" placeholder="Вес (кг)" required>
                    <input type="number" step="0.01" name="price" placeholder="Цена за кг (₽)" required>
                    <input type="text" name="comment" placeholder="Комментарий">
                    <button type="submit">��� Добавить продажу</button>
                </form>
            </div>
            
            <div class="card">
                <div class="form-title">��� Аренда машины</div>
                <form action="/add_truck" method="post">
                    <input type="date" name="date" value="{today}" required>
                    <input type="text" name="carrier" placeholder="Перевозчик" required>
                    <input type="number" step="0.01" name="cost" placeholder="Стоимость (₽)" required>
                    <input type="text" name="comment" placeholder="Комментарий">
                    <button type="submit">��� Добавить расходы</button>
                </form>
            </div>
        </div>
    </body>
    </html>
    '''
    return HTMLResponse(html)

@app.get("/history")
async def history(selected_date: str = None):
    dates = get_all_dates()
    if not dates:
        return HTMLResponse("<html><body><h2>Нет данных</h2><a href='/'>На главную</a></body></html>")
    
    if not selected_date:
        selected_date = dates[0]
    
    report = get_day_report(selected_date)
    profit_class = "profit" if report["profit"] >= 0 else "loss"
    
    date_buttons = ""
    for d in dates:
        active = "active" if d == selected_date else ""
        date_buttons += f'<a href="/history?selected_date={d}" style="margin:5px; padding:5px 12px; background:{"#667eea" if active else "#ddd"}; color:{"white" if active else "black"}; text-decoration:none; border-radius:5px; display:inline-block;">{d}</a>'
    
    purchases_html = "<p>Нет покупок</p>"
    if report["purchases"]:
        purchases_html = '<table style="width:100%; border-collapse:collapse;">'
        purchases_html += '<tr style="background:#f0f0f0;"><th>Время</th><th>Место</th><th>Вес</th><th>Цена/кг</th><th>Сумма</th><th></th></tr>'
        for p in report["purchases"]:
            purchases_html += f'<tr><td>{p["created"]}</td><td>{p["location"]}</td><td>{p["weight"]:.1f} кг</td><td>{p["price_per_kg"]:.2f} ₽</td><td>{p["total"]:.2f} ₽</td><td><a href="/delete/purchase/{p["id"]}?date={selected_date}" style="color:red;" onclick="return confirm(\'Удалить запись?\')">���️</a></td></tr>'
        purchases_html += '</table>'
    
    sales_html = "<p>Нет продаж</p>"
    if report["sales"]:
        sales_html = '<table style="width:100%; border-collapse:collapse;">'
        sales_html += '<tr style="background:#f0f0f0;"><th>Время</th><th>Место</th><th>Вес</th><th>Цена/кг</th><th>Сумма</th><th></th></tr>'
        for s in report["sales"]:
            sales_html += f'<tr><td>{s["created"]}</td><td>{s["location"]}</td><td>{s["weight"]:.1f} кг</td><td>{s["price_per_kg"]:.2f} ₽</td><td>{s["total"]:.2f} ₽</td><td><a href="/delete/sale/{s["id"]}?date={selected_date}" style="color:red;" onclick="return confirm(\'Удалить запись?\')">���️</a></td></tr>'
        sales_html += '</table>'
    
    trucks_html = "<p>Нет транспорта</p>"
    if report["trucks"]:
        trucks_html = '<table style="width:100%; border-collapse:collapse;">'
        trucks_html += '<tr style="background:#f0f0f0;"><th>Время</th><th>Перевозчик</th><th>Стоимость</th><th></th></tr>'
        for t in report["trucks"]:
            trucks_html += f'<tr><td>{t["created"]}</td><td>{t["carrier"]}</td><td>{t["cost"]:.2f} ₽</td><td><a href="/delete/truck/{t["id"]}?date={selected_date}" style="color:red;" onclick="return confirm(\'Удалить запись?\')">���️</a></td></tr>'
        trucks_html += '</table>'
    
    html = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>История</title>
        <style>
            body {{ font-family:Arial; background:#667eea; padding:20px; }}
            .container {{ max-width:1200px; margin:0 auto; }}
            .card {{ background:white; border-radius:10px; padding:20px; margin-bottom:20px; }}
            .nav a {{ background:#667eea; color:white; padding:10px 15px; text-decoration:none; border-radius:5px; }}
            table {{ width:100%; border-collapse:collapse; }}
            th, td {{ padding:10px; text-align:left; border-bottom:1px solid #ddd; }}
            .profit {{ color:green; }}
            .loss {{ color:red; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="card">
                <h1>��� История операций</h1>
                <div class="nav">
                    <a href="/">��� Главная</a>
                    <a href="/history">��� История</a>
                </div>
            </div>
            
            <div class="card">
                <h3>��� Выберите дату:</h3>
                <div>{date_buttons}</div>
            </div>
            
            <div class="card">
                <h2>��� {selected_date}</h2>
                <div style="display:grid; grid-template-columns:1fr 1fr 1fr 1fr; gap:15px;">
                    <div><strong>��� Покупки:</strong><br>{report["total_buy"]:.2f} ₽</div>
                    <div><strong>��� Продажи:</strong><br>{report["total_sell"]:.2f} ₽</div>
                    <div><strong>��� Транспорт:</strong><br>{report["total_truck"]:.2f} ₽</div>
                    <div><strong>��� Прибыль:</strong><br><span class="{profit_class}">{report["profit"]:.2f} ₽</span></div>
                </div>
            </div>
            
            <div class="card">
                <h3>��� Покупки</h3>
                {purchases_html}
            </div>
            
            <div class="card">
                <h3>��� Продажи</h3>
                {sales_html}
            </div>
            
            <div class="card">
                <h3>��� Транспорт</h3>
                {trucks_html}
            </div>
        </div>
    </body>
    </html>
    '''
    return HTMLResponse(html)

@app.post("/add_purchase")
async def add_purchase_route(date: str = Form(...), location: str = Form(...), weight: float = Form(...), price: float = Form(...), comment: str = Form("")):
    add_purchase(date, location, weight, price, comment)
    return HTMLResponse('<script>alert("✅ Покупка добавлена!"); window.location.href="/";</script>')

@app.post("/add_sale")
async def add_sale_route(date: str = Form(...), location: str = Form(...), weight: float = Form(...), price: float = Form(...), comment: str = Form("")):
    add_sale(date, location, weight, price, comment)
    return HTMLResponse('<script>alert("✅ Продажа добавлена!"); window.location.href="/";</script>')

@app.post("/add_truck")
async def add_truck_route(date: str = Form(...), carrier: str = Form(...), cost: float = Form(...), comment: str = Form("")):
    add_truck(date, carrier, cost, comment)
    return HTMLResponse('<script>alert("✅ Транспорт добавлен!"); window.location.href="/";</script>')

@app.get("/delete/purchase/{record_id}")
async def delete_purchase_route(record_id: str, date: str = None):
    delete_purchase(record_id)
    return RedirectResponse(url=f"/history?selected_date={date}")

@app.get("/delete/sale/{record_id}")
async def delete_sale_route(record_id: str, date: str = None):
    delete_sale(record_id)
    return RedirectResponse(url=f"/history?selected_date={date}")

@app.get("/delete/truck/{record_id}")
async def delete_truck_route(record_id: str, date: str = None):
    delete_truck(record_id)
    return RedirectResponse(url=f"/history?selected_date={date}")

if __name__ == "__main__":
    import uvicorn
    print("=" * 50)
    print("✅ ПРИЛОЖЕНИЕ ЗАПУЩЕНО!")
    print("��� Откройте в браузере: http://127.0.0.1:8000")
    print("=" * 50)
    uvicorn.run(app, host="127.0.0.1", port=8000)
