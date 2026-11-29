import os
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

# Load environment variables
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def generate_response(prompt: str) -> str:

    if not API_KEY:
        raise ValueError("Gemini API key is missing.")

    with genai.Client(api_key=API_KEY) as client:

        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=MODEL,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        automatic_function_calling=
                            types.AutomaticFunctionCallingConfig(
                                disable=True
                            )
                    )
                )

                if not response.text:
                    raise ValueError("No response from Gemini.")

                return response.text

            except errors.ServerError as error:

                if error.code != 503 or attempt == 2:
                    raise

                wait_time = 2 ** (attempt + 1)

                print(
                    f"Gemini server unavailable. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)
