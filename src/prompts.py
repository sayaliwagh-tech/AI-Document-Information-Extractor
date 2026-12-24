
from pathlib import Path


def load_invoice_prompt(invoice_text: str) -> str:
    """Load the invoice prompt and insert extracted document text."""
    prompt_path = (
        Path(__file__).parent.parent
        / "prompts"
        / "invoice_prompt.txt"
    )

    prompt_template = prompt_path.read_text(encoding="utf-8")

    return prompt_template.replace(
        "{invoice_text}", invoice_text
    )