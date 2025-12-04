from realitydefender import RealityDefender
import os
from dotenv import load_dotenv

load_dotenv()

RD_API = os.getenv("RD_API_KEY")


client = RealityDefender(api_key=RD_API)

# sync is made
# result = client.detect_file(r"C:\\Users\\Mizbain Fathima\\WORK\\M-Int\\images\\eg1.jpg")

# print(result)


import asyncio

async def detect_async(path):
    return await asyncio.to_thread(client.detect_file, path)

result = asyncio.run(detect_async(r"C:\\Users\\Mizbain Fathima\\WORK\\M-Int\\images\\eg1.jpg"))
print(result)
client.cleanup_sync() 

# For asyncio wrapper
# await client.cleanup()
