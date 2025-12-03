import aiohttp
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("RD_API_KEY")
FILE_PATH = r"D:/M-INT/images/eg1.jpg"
BASE_URL = "https://api.prd.realitydefender.xyz"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Accept": "application/json",
}

async def get_signed_url(session):
    url = BASE_URL + "/api/files/aws-presigned"
    payload = {"fileName": os.path.basename(FILE_PATH)}

    async with session.post(url, data=payload) as resp:
        text = await resp.text()
        print("Signed URL status:", resp.status)
        print("Signed URL raw response:", text)

        if resp.status != 200:
            raise Exception(f"Signed URL request failed: {resp.status} {text}")
        return await resp.json()

async def upload_to_s3(session, signed_url):
    with open(FILE_PATH, "rb") as f:
        content = f.read()

    headers = {"Content-Type": "image/jpeg"}
    async with session.put(signed_url, data=content, headers=headers) as resp:
        if resp.status not in [200, 204]:
            raise Exception(f"S3 upload failed: {resp.status}")

async def poll_result(session, request_id):
    url = BASE_URL + f"/api/media/users/{request_id}"

    for _ in range(30):
        await asyncio.sleep(2)
        async with session.get(url) as resp:
            data = await resp.json()
            status = data.get("resultsSummary", {}).get("status")

            print("Status:", status)

            if status not in ["ANALYZING", None]:
                return data

    raise TimeoutError("Result polling timeout")

async def main():
    async with aiohttp.ClientSession(headers=HEADERS) as session:
        # Step 1: Get signed URL
        resp = await get_signed_url(session)
        request_id = resp["requestId"]
        signed_url = resp["response"]["signedUrl"]

        print("Request ID:", request_id)

        # Step 2: Upload file
        await upload_to_s3(session, signed_url)

        # Step 3: Poll results
        result = await poll_result(session, request_id)
        print("Final Result:", result)

asyncio.run(main())
