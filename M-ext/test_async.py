import asyncio
from RD_async_client import RealityDefenderAsyncClient

async def main():
    client = RealityDefenderAsyncClient(api_key="YOUR_API_KEY")

    signed = await client.get_signed_url("image.png")
    print(signed)

    result = await client.poll_result(media_id="abc123")
    print(result)


asyncio.run(main())
