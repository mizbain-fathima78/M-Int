import asyncio
from providers.unified_detector import detect, detect_batch, detect_all

async def main():
    img = "C:/Users/Mizbain Fathima/WORK/M-Int/images/eg1.jpg"
    imgs = [
        "C:/Users/Mizbain Fathima/WORK/M-Int/images/eg1.jpg",
        "C:/Users/Mizbain Fathima/WORK/M-Int/images/eg2.jpg"
    ]

    print("\n--- SINGLE PROVIDER TEST (1 SCAN EACH) ---")
    print("From Reality Defender\n", await detect("rd", img))
    print("From HIVE\n", await detect("hive", img))
    print("From AI or Not\n", await detect("aiornot", img))
    print("From Sightengine\n", await detect("sightengine", img))
    print("From Sensity AI [dummy]\n", await detect("sensity", img))

    print("\n--- BATCH TEST (Best provider is selected)  ---")
    print(await detect_batch(imgs))

    print("\n--- ALL PROVIDERS COMPARISON (ONE TIME EACH) ---")
    all_results = await detect_all(img)

    for k, v in all_results.items():
        print(k, "=>", v)
        print()

asyncio.run(main())
