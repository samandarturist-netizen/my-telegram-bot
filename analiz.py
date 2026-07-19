import sqlite3
import datetime
import os
import matplotlib.pyplot as plt
import aiohttp

COMMAND = "📊 Jonli grafik hisobot"

def generate_chart(joined, left, total):
    plt.figure(figsize=(6, 3))
    plt.bar(['Qo\'shilgan', 'Chiqib ketgan'], [joined, left], color=['#2ecc71', '#e74c3c'])
    plt.title(f"Obunachilar dinamikasi (Jami postlar: {total} ta)")
    plt.tight_layout()
    path = "daily_report.png"
    plt.savefig(path); plt.close()
    return path

async def handler(session, chat_id, token, db_name, channel_username):
    conn = sqlite3.connect(db_name); cursor = conn.cursor()
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    cursor.execute("SELECT COUNT(*) FROM member_activity WHERE date = ? AND action = 'joined'", (today,))
    j = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM member_activity WHERE date = ? AND action = 'left'", (today,))
    l = cursor.fetchone()[0]
    cursor.execute("SELECT SUM(reactions_count), SUM(comments_count) FROM post_analytics")
    res = cursor.fetchone(); r = res[0] if res[0] else 0; c = res[1] if res[1] else 0
    try: cursor.execute("SELECT COUNT(*) FROM sent_news"); total = cursor.fetchone()[0]
    except: total = 0
    conn.close()
    
    msg = (f"📊 <b>{channel_username} UNIVERSAL ANALIZ</b>\n\n"
           f"👥 <b>Obunachilar (Bugun):</b>\n➕ Qo'shilgan: +{j} ta\n➖ Chiqib ketgan: -{l} ta\n\n"
           f"🔥 <b>Interaktivlik:</b>\n⚡️ Reaksiyalar: {r} ta\n💬 Sharhlar: {c} ta")
    chart = generate_chart(j, l, total)
    data = aiohttp.FormData()
    data.add_field('chat_id', str(chat_id))
    data.add_field('caption', msg)
    data.add_field('parse_mode', 'HTML')
    with open(chart, 'rb') as f: data.add_field('photo', f.read(), filename='chart.png')
    await session.post(f"https://api.telegram.org/bot{token}/sendPhoto", data=data)
    if os.path.exists(chart): os.remove(chart)