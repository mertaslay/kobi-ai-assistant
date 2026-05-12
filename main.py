from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
import google.generativeai as genai
import json
import os

load_dotenv()

app = FastAPI(title="KOBİ AI Asistanı")
templates = Jinja2Templates(directory = "templates")


api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)

model = genai.GenerativeModel("gemini-2.0-flash")


def load_data(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


orders = load_data("data/orders.json")
stock = load_data("data/stock.json")
cargo = load_data("data/cargo.json")

def save_data(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def get_dashboard_stats():
    critical_stock = [item for item in stock if item["stock"] < item["critical_level"]]
    waiting_orders = [order for order in orders if order["status"].lower() != "teslim edildi"]

    return {
        "total_orders": len(orders),
        "total_products": len(stock),
        "critical_stock_count": len(critical_stock),
        "waiting_orders_count": len(waiting_orders),
        "critical_products": critical_stock
    }


def create_new_order(product_name):
    new_id = max([order["order_id"] for order in orders]) + 1

    new_order = {
        "order_id": new_id,
        "customer": "Demo Müşteri",
        "product": product_name.title(),
        "quantity": 1,
        "status": "Hazırlanıyor"
    }

    new_cargo = {
        "order_id": new_id,
        "cargo_company": "Henüz atanmadı",
        "cargo_status": "Kargoya verilmedi",
        "estimated_delivery": "Hazırlık sonrası kargoya verilecek"
    }

    orders.append(new_order)
    cargo.append(new_cargo)

    save_data("data/orders.json", orders)
    save_data("data/cargo.json", cargo)

    return f"{new_id} numaralı yeni sipariş oluşturuldu. Ürün: {product_name.title()}. Depo ekibine hazırlık bildirimi gönderildi."


def find_business_data(query):
    query_lower = query.lower()

    result = {
        "orders": [],
        "stock": [],
        "cargo": []
    }

    for order in orders:
        if str(order["order_id"]) in query_lower or order["product"].lower() in query_lower:
            result["orders"].append(order)

    for item in stock:
        if item["product"].lower() in query_lower:
            result["stock"].append(item)

    for cargo_item in cargo:
        if str(cargo_item["order_id"]) in query_lower:
            result["cargo"].append(cargo_item)

    if "özet" in query_lower or "rapor" in query_lower or "dashboard" in query_lower:
        result["orders"] = orders
        result["stock"] = stock
        result["cargo"] = cargo

    return result


def generate_ai_response(query):
    business_data = find_business_data(query)
    query_lower = query.lower()

    # 1. Aksiyon: sipariş oluşturma
    if "sipariş oluştur" in query_lower:
        product_name = "Demo Ürün"

        for item in stock:
            if item["product"].lower() in query_lower:
                product_name = item["product"]
                break

        return create_new_order(product_name)

    # 2. Yönetici özeti
    if "özet" in query_lower or "rapor" in query_lower or "dashboard" in query_lower:
        critical_stock = [s for s in stock if s["stock"] < s["critical_level"]]
        critical_names = ", ".join([s["product"] for s in critical_stock])

        return (
            f"Yönetici özeti:\n"
            f"- Toplam sipariş sayısı: {len(orders)}\n"
            f"- Toplam ürün sayısı: {len(stock)}\n"
            f"- Kritik stoktaki ürünler: {critical_names}\n"
            f"- Bekleyen siparişler kontrol edilmelidir."
        )

    prompt = f"""
Sen KOBİ'ler için geliştirilmiş bir yapay zeka asistanısın.

Kullanıcı sorusu:
{query}

İşletme verileri:
{json.dumps(business_data, ensure_ascii=False, indent=2)}

Türkçe, kısa ve anlaşılır cevap ver.
"""

    try:
        response = model.generate_content(prompt)
        return response.text

    except Exception as e:
        print("AI servisi geçici olarak kullanılamıyor, yerel cevap mekanizması çalıştı.")

        # 3. Stok sorgusu + kritik stok uyarısı
        if business_data["stock"]:
            item = business_data["stock"][0]
            critical = [s for s in stock if s["stock"] < s["critical_level"]]
            critical_names = ", ".join([c["product"] for c in critical])

            if item["stock"] < item["critical_level"]:
                return f"{item['product']} stok miktarı: {item['stock']}. ⚠️ Bu ürün kritik stok seviyesinin altında."

            return f"{item['product']} stok miktarı: {item['stock']}. Kritik stoktaki ürünler: {critical_names}."

        # 4. Sipariş sorgusu
        if business_data["orders"]:
            order = business_data["orders"][0]

            cargo_info = None
            for c in cargo:
                if c["order_id"] == order["order_id"]:
                    cargo_info = c
                    break

            if cargo_info:
                return (
                    f"{order['order_id']} numaralı siparişin durumu: {order['status']}.\n"
                    f"Kargo durumu: {cargo_info['cargo_status']}.\n"
                    f"Tahmini teslimat: {cargo_info['estimated_delivery']}."
                )

            return f"{order['order_id']} numaralı siparişin durumu: {order['status']}."
        
        if "sipariş" in query_lower and ("durum" in query_lower or "liste" in query_lower):
            order_lines = []

            for order in orders:
                order_lines.append(
                    f"- {order['order_id']} numaralı sipariş: {order['product']} / Durum: {order['status']}"
                )

            return "Sipariş durumları:\n" + "\n".join(order_lines)
        
        if "stok" in query_lower and ("durum" in query_lower or "liste" in query_lower):
            stock_lines = []

            for item in stock:
                stock_lines.append(
                    f"- {item['product']}: {item['stock']} stok / Kritik seviye: {item['critical_level']}"
                )

            return "Stok durumları:\n" + "\n".join(stock_lines)
        
        return "Bu bilgi sistemde bulunamadı."


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


@app.get("/ask")
def ask(query: str):
    answer = generate_ai_response(query)
    return {"response": answer}

@app.get("/stats")
def stats():
    return get_dashboard_stats()