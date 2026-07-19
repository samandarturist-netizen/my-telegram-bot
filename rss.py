import feedparser
import sqlite3

COMMAND = "🔄 RSS Yangilash"

async def handler(session, chat_id, token, db_name, channel_username):
    rss_url = "https://kun.uz/uz/news/feed" 
    feed = feedparser.parse(rss_url)
    conn = sqlite3.connect(db_name)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS news (link TEXT PRIMARY KEY)")
    
    count = 0
    for entry in feed.entries[:3]:
        c.execute("SELECT * FROM news WHERE link=?", (entry.link,))
        if not c.fetchone():
            await session.post(f"https://api.telegram.org/bot{token}/sendMessage", json={
                "chat_id": channel_username, "text": f"<b>{entry.title}</b>\n{entry.link}", "parse_mode": "HTML"
            })
            c.execute("INSERT INTO news VALUES (?)", (entry.link,))
            conn.commit()
            count += 1
    conn.close()
    
    status = f"✅ {count} ta yangi yangilik kanalga yuborildi!" if count > 0 else "♻️ Yangi yangiliklar yo'q."
    await session.post(f"https://api.telegram.org/bot{token}/sendMessage", json={"chat_id": chat_id, "text": status})