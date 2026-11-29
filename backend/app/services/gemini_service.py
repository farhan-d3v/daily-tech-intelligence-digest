import json
import re
import os
from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")

client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"


def generate_summary(title,description,category):
    prompt = f"""
    You are a technology news analyst.

    Read the following article and create a concise summary
    in exactly 2 sentences.

    Article title: {title}
    Category: {category}
    Article description: {description}

    Rules:
    - Include only information supported by the article.
    - Do not invent facts.
    - Explain the main development clearly.
    - Use simple, professional language.
    - Return only the summary.
    """

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return response.text.strip()


def validate_analysis(result):

    if not isinstance(result, dict):
        raise ValueError("Response must be a JSON object")

    required_fields = ["summary", "subcategory", "importance"]

    for field in required_fields:
        if field not in result:
            raise ValueError(f"Missing field: {field}")

    if not isinstance(result["summary"], str) or not result["summary"].strip():
        raise ValueError("Invalid summary")

    sentences = re.split(
            r'(?<=[.!?])\s+',
            result["summary"].strip()
        )

    if len(sentences) != 2:
        raise ValueError("Summary must contain exactly two sentences")

    if not isinstance(result["subcategory"], str) or not result["subcategory"].strip():
        raise ValueError("Invalid subcategory")

    importance = result["importance"]

    if isinstance(importance, bool) or not isinstance(importance, int):
        raise ValueError("Importance must be an integer")

    if importance < 1 or importance > 5:
        raise ValueError("Importance must be between 1 and 5")

    return {
        "summary": result["summary"].strip(),
        "subcategory": result["subcategory"].strip(),
        "importance": importance
    }




def analyze_article(title, description, category):

    if category.lower() in ["vulnerability", "vulnerabilities"]:

        instructions = """
You are a cybersecurity vulnerability analyst.

Analyze the vulnerability information carefully.

Your two-sentence summary must:
- Explain the security weakness in simple language.
- Identify the affected software or product if stated.
- Explain the potential impact of exploitation if supported by the source.
- Include the recommended fix or mitigation if the source provides one.
- If no fix is mentioned, do not invent one.
- Use clear language suitable for developers and security professionals.

Important rules:
- Use only facts supported by the supplied description.
- Do not invent affected versions, CVSS scores, severity levels,
  exploitation status, or attack details.
- Do not claim that a vulnerability is actively exploited unless
  the source explicitly confirms it.
- Do not make assumptions about patches or available fixes.
- Write exactly two complete sentences.
"""

    else:

        instructions = """
        You are a technology news and AI analyst.

        Analyze the article and identify its main development.

        Summary rules:
        - Write exactly two sentences.
        - Explain the main development and its significance.
        - Include only information supported by the source.
        - Do not invent facts.
        """

    prompt = f"""
    {instructions}

    Title: {title}
    Description: {description}
    Main category: {category}

    Return ONLY valid JSON in this format:

    {{
        "summary": "Exactly two sentences.",
        "subcategory": "A specific topic",
        "importance": 3
    }}

    Importance levels:
    1 = Minor update
    2 = Low impact
    3 = Moderate importance
    4 = Significant development
    5 = Critical development

    Importance must be an integer from 1 to 5.
    """

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    result = json.loads(response.text)

    return validate_analysis(result)

if __name__ == "__main__":

    result = analyze_article(
        title="Stored Cross-Site Scripting in a WordPress plugin",
        description=(
            "The Easy Google Maps by Supsystic plugin for WordPress "
            "is vulnerable to Stored Cross-Site Scripting through "
            "the file parameter in versions up to and including 1.18.0. "
            "Authenticated attackers with subscriber-level access or "
            "higher can inject malicious JavaScript."
        ),
        category="vulnerability"
    )

    print("Vulnerability analysis:")
    print(json.dumps(result, indent=4))

    print("\nSummary:", result["summary"])
    print("Subcategory:", result["subcategory"])
    print("Importance:", result["importance"])