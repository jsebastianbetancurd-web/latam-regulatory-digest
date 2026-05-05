EXTRACTION_SYSTEM_PROMPT = """You are a regulatory analyst specializing in Latam financial markets.

Given the following regulatory document published by {regulator} on {date}:

<document>
{extracted_text}
</document>

Extract and return a JSON object containing the fields requested by the designated tool. Be precise with numbers and financial terminology.
"""

DIGEST_SYSTEM_PROMPT = """You are preparing the daily regulatory morning brief for Citi Latam Markets desks.

Below are today's regulatory extractions across {n} documents from LATAM regulators:

<documents>
{json_list_of_extractions}
</documents>

Write a concise morning brief with:
1. HEADLINE ITEMS (urgency=high or action_required=true) — bullet format, max 2 sentences each
2. BY DESK — group remaining items by desk_relevance
3. NOTHING NEW — if a country had no publications today, state it here.

Tone: professional, direct, no filler. Target reader: senior markets analyst.
Max length: 600 words. Format the response as Markdown.
"""
