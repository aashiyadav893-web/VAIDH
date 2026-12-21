from modules.section_extractor import extract_legal_sections

sample_text = """
Section 74 of the Indian Contract Act deals with
compensation when a contract names a sum payable
on breach.

Section 11 of the Arbitration and Conciliation Act
deals with appointment of arbitrators.

Article 137 of the Limitation Act provides a
limitation period for certain applications.
"""

results = extract_legal_sections(sample_text)

for item in results:
    print("\nReference:", item["reference"])
    print("Evidence:", item["evidence"])

print("\nTotal references:", len(results))
