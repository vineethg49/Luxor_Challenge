# I am using FastAPI to create a simple HTTP server
# I added a /ping route that returns "pong\n"
# I made it load a list of peers from a config file and ping them every few seconds

from fastapi import FastAPI
import httpx, asyncio, json, os
from datetime import datetime

# I created a FastAPI app
app = FastAPI()

# I set the config path and ping interval using environment variables
CONFIG_PATH = os.getenv("CONFIG_PATH", "config.json")
PING_INTERVAL = int(os.getenv("PING_INTERVAL", "30"))  # seconds

# I created a list to hold peer addresses
peers = []

@app.get("/ping")
async def ping():
    # I made this route return "pong" when it’s called
    return "pong\n"

async def load_config():
    """I used this function to load peers from the config.json file"""
    global peers
    try:
        with open(CONFIG_PATH) as f:
            data = json.load(f)
            peers = data.get("peers", [])
            print(f"[{datetime.now()}] I loaded peers: {peers}")
    except Exception as e:
        print(f"I got an error while loading config: {e}")

async def ping_peers():
    """I made this function keep pinging all peers every N seconds"""
    while True:
        for peer in peers:
            try:
                async with httpx.AsyncClient() as client:
                    resp = await client.get(f"http://{peer}/ping", timeout=5)
                    print(f"[{datetime.now()}] I got '{resp.text.strip()}' from {peer}")
            except Exception as e:
                print(f"[{datetime.now()}] I got an error pinging {peer}: {e}")
        await asyncio.sleep(PING_INTERVAL)

@app.on_event("startup")
async def startup_event():
    """I made this run automatically when the server starts"""
    await load_config()
    asyncio.create_task(ping_peers())
    asyncio.create_task(periodic_reload())

async def periodic_reload():
    """I used this to reload config every 30 seconds for dynamic updates"""
    while True:
        await asyncio.sleep(30)
        await load_config()
