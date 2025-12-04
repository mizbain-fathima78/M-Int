import asyncio
import os
from dotenv import load_dotenv
from RD_async_client import RealityDefenderAsyncClient

load_dotenv()

async def main():
    RD_API=os.getenv("RD_API_KEY")
    print("API KEY:", RD_API)
    client = RealityDefenderAsyncClient(RD_API)
    # filepath = r"C:\\Users\\Mizbain Fathima\\WORK\\M-Int\\images\\eg1.jpg"

    await client.submit_social_link("https://example.com/image.jpg")

    # signed = await client.get_signed_url(
    #     os.path.basename(filepath)
    # )
    # print(signed)

    result = await client.poll_result(media_id="abc123")
    print(result)


asyncio.run(main())
