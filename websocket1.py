import asyncio
import websockets
import json
import requests
from bs4 import BeautifulSoup

# Konfigurasi Scraping
URL_TARGET = "https://www.umsida.ac.id/"
HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
TARGET_CLASS = "gdlr-core-title-item-caption gdlr-core-info-font gdlr-core-skin-caption"

async def scrape_and_send(websocket):
    try:
        response = requests.get(URL_TARGET, headers=HEADERS)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, "html.parser")
            captions = soup.find_all("span", class_=TARGET_CLASS)

            if captions:
                await websocket.send(json.dumps({"type": "info", "message": f"Ditemukan {len(captions)} data."}))
                for i, cap in enumerate(captions):
                    await asyncio.sleep(0.5) # Delay biar kelihatan real-time
                    data = {"id": i+1, "text": cap.text.strip()}
                    await websocket.send(json.dumps({"type": "data", "payload": data}))
                await websocket.send(json.dumps({"type": "info", "message": "Scraping selesai!"}))
            else:
                await websocket.send(json.dumps({"type": "error", "message": "Elemen tidak ditemukan."}))
        else:
            await websocket.send(json.dumps({"type": "error", "message": f"Gagal akses. Status: {response.status_code}"}))
    except Exception as e:
        await websocket.send(json.dumps({"type": "error", "message": str(e)}))

async def handler(websocket):
    print(f"Client terhubung dari: {websocket.remote_address}")
    async for message in websocket:
        if message == "start_scraping":
            print("Memulai scraping atas permintaan client...")
            await scrape_and_send(websocket)

async def main():
    print("==========================================")
    print("🚀 WebSocket Scraper Server Aktif!")
    print("📍 URL: ws://localhost:8765")
    print("==========================================")
    async with websockets.serve(handler, "localhost", 8765):
        # Menunggu selamanya agar server tidak mati
        await asyncio.get_running_loop().create_future()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Server dihentikan oleh user.")