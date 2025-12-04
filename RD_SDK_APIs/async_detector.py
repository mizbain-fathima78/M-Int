import asyncio
from realitydefender import RealityDefender
import os
from dotenv import load_dotenv

load_dotenv()

RD_API = os.getenv("RD_API_KEY")

client = RealityDefender(api_key=RD_API)

# Wrap blocking function into async
async def detect_file_async(file_path):
    return await asyncio.to_thread(client.detect_file, file_path)

# async def main():
#     file_path = r"C:\\Users\\Mizbain Fathima\\WORK\\M-Int\\images\\eg5.jpg"

#     result = await detect_file_async(file_path)
#     print("RESULT:", result)

#     # Cleanup SDK connection (important)
#     await asyncio.to_thread(client.cleanup_sync)

# asyncio.run(main())

# One global lock for SDK calls
sdk_lock = asyncio.Lock()

async def detect_file_async(file):
    async with sdk_lock:
        return await asyncio.to_thread(client.detect_file, file)

async def main():
    files = [
        r"C:\\Users\\Mizbain Fathima\\WORK\\M-Int\\images\\eg5.jpg",
        r"C:\\Users\\Mizbain Fathima\\WORK\\M-Int\\images\\eg6.jpg",
        r"C:\\Users\\Mizbain Fathima\\WORK\\M-Int\\images\\eg9.jpg",
    ]

    for f in files:
        result = await detect_file_async(f)
        print(f"\n{f} => {result}")

    await asyncio.to_thread(client.cleanup_sync)

asyncio.run(main())