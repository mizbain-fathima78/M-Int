import asyncio
from realitydefender import RealityDefender
import os
from dotenv import load_dotenv

load_dotenv()
client = RealityDefender(api_key=os.getenv("RD_API_KEY"))

queue = asyncio.Queue()

async def worker():
    while True:
        file = await queue.get()
        try:
            result = await asyncio.to_thread(client.detect_file, file)
            print(file, "=>", result)
        except Exception as e:
            print("ERROR:", e)
        queue.task_done()

async def main():
    files = [
        r"C:\\Users\\Mizbain Fathima\\WORK\\M-Int\\images\\eg5.jpg",
        r"C:\\Users\\Mizbain Fathima\\WORK\\M-Int\\images\\eg6.jpg",
        r"C:\\Users\\Mizbain Fathima\\WORK\\M-Int\\images\\eg9.jpg",
    ]

    for f in files:
        await queue.put(f)

    worker_task = asyncio.create_task(worker())
    await queue.join()

    worker_task.cancel()
    await asyncio.to_thread(client.cleanup_sync)

asyncio.run(main())
