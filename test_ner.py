from modules.ner import extract_entities

sample_text = """
Rahul Sharma filed a petition in the Supreme Court on 28 March 2026.
The amount involved was INR 80,000.
The case refers to Section 10 of the Indian Contract Act.
"""

entities = extract_entities(sample_text)

for entity in entities:
    print(entity)
