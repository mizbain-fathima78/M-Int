import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
# Models – tweak as needed
VISION_MODEL = os.getenv("MYMMIC_VISION_MODEL", "gpt-5.1")
REASONER_MODEL = os.getenv("MYMMIC_REASONER_MODEL", "gpt-5.1")
