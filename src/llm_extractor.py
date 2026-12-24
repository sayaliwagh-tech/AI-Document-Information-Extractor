

import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from src.prompts import load_invoice_prompt


load_dotenv()

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)


def extract_invoice_information(invoice_text: str) -> dict:
    """Extract structured invoice information using an LLM."""

    prompt = load_invoice_prompt(invoice_text)

    response = client.chat.completions.create(
        model="llama3.2:3b",
        messages=[
            {
                "role": "system",
                "content": (
                    "Extract invoice information accurately. "
                    "Return only valid JSON. "
                    "Use null for missing values."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        response_format={"type": "json_object"},
        temperature=0,
    )

    result = response.choices[0].message.content
    return json.loads(result)
