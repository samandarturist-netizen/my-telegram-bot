import asyncio
import aiohttp
import os
import importlib.util
import sys

BOT_TOKEN = "8626446284:AAF0KE1Zn0rYezsBEyx1c2-PvzqTD2spl0o"
STAT_BOT_TOKEN = "8787939843:AAGDbjr_0cm2b7mIlEeBG1C3-NdxDnXjTPU"
CHANNEL_USERNAME = "@TheStratos26"
PLUGINS = {}

def load_plugins():
    PLUGINS.clear()
    plugin_dir = os.path.join(os.getcwd(), "plugins")
    if not os.path.exists(plugin_dir): os.makedirs(plugin_dir)
    for filename in os.listdir(plugin_dir):
        if filename.endswith(".py"):
            name = filename[:-3]
            spec = importlib.util.spec_from_file_location(name, os.path.join(plugin_dir, filename))
            mod = importlib.util.module_from_spec(spec)
            sys.modules[name] = mod
            spec.loader.exec_module(mod)
            if hasattr(mod, "COMMAND") and hasattr(mod, "handler"):
                PLUGINS[mod.COMMAND] = mod.handler

async def main():
    load_plugins()
    print("🚀 Tizim to'liq ishga tushdi...")
    async with aiohttp.ClientSession() as session:
        offset = 0
        while True:
            try:
                url = f"https://api.telegram.org/bot{STAT_BOT_TOKEN}/getUpdates?offset={offset}&timeout=10"
                async with session.get(url) as resp:
                    data = await resp.json()
                    for u in data.get('result', []):
                        offset = u['update_id'] + 1
                        if 'message' in u:
                            msg = u['message']
                            # 1. Forward qilingan narsalarni kanalga uzatish
                            if 'forward_from_chat' in msg or 'forward_from' in msg:
                                await session.post(f"https://api.telegram.org/bot{BOT_TOKEN}/copyMessage", json={
                                    "chat_id": CHANNEL_USERNAME, "from_chat_id": msg['chat']['id'], "message_id": msg['message_id']
                                })
                                continue
                            
                            # 2. Menyular
                            text = msg.get('text', '')
                            if text == "/start":
                                load_plugins()
                                buttons = [[{"text": cmd}] for cmd in PLUGINS.keys()]
                                await session.post(f"https://api.telegram.org/bot{STAT_BOT_TOKEN}/sendMessage", json={
                                    "chat_id": msg['chat']['id'], "text": "Boshqaruv menyusi:",
                                    "reply_markup": {"keyboard": buttons, "resize_keyboard": True}
                                })
                            elif text in PLUGINS:
                                await PLUGINS[text](session, msg['chat']['id'], BOT_TOKEN, "news_base.db", CHANNEL_USERNAME)
            except Exception as e: print(f"Xatolik: {e}")
            await asyncio.sleep(0.5)

if __name__ == "__main__":
    asyncio.run(main())