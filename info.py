import aiohttp
import asyncio

COMMAND = "🌤 Bozor va Ob-havo"

async def handler(session, chat_id, token, db_name, channel_username):
    # 1. Valyuta va Kripto
    usd, eur, btc = "Aniqlanmoqda...", "Aniqlanmoqda...", "Aniqlanmoqda..."
    try:
        async with session.get("https://cbu.uz/uz/arkhiv-kursov-valyut/json/", timeout=5) as r:
            data = await r.json()
            for val in data:
                if val['Ccy'] == 'USD': usd = f"{val['Rate']} so'm"
                if val['Ccy'] == 'EUR': eur = f"{val['Rate']} so'm"
        async with session.get("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd", timeout=5) as r:
            data = await r.json()
            btc = f"{data['bitcoin']['usd']:,} USD"
    except: pass

    # 2. Ob-havo
    weather = "Toshkent: Ma'lumot yo'q"
    try:
        async with session.get("https://wttr.in/Tashkent?format=3", timeout=5) as r:
            if r.status == 200: weather = await r.text()
    except: pass

    text = (f"📊 <b>KUNNING MUHIM STATISTIKASI</b>\n\n"
            f"💵 <b>Valyuta:</b> 1 USD = {usd} | 1 EUR = {eur}\n"
            f"🪙 <b>Kripto:</b> Bitcoin = {btc}\n"
            f"🌤 <b>Ob-havo:</b> {weather.strip()}\n\n"
            f"🔥 <b>Faollik:</b> Reaksiyalar va sharhlar hisoblanmoqda...")
            
    await session.post(f"https://api.telegram.org/bot{token}/sendMessage", json={
        "chat_id": chat_id, "text": text, "parse_mode": "HTML"
    })