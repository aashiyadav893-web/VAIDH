
from modules.version_tracker import calculate_hash

original = "data/raw_pdfs/statute_contract_source_hi.pdf"
duplicate = "data/raw_pdfs/statute_contract_source_hi_duplicate.pdf"

original_hash = calculate_hash(original)
duplicate_hash = calculate_hash(duplicate)

print("Original hash:", original_hash)
print("Duplicate hash:", duplicate_hash)

if original_hash == duplicate_hash:
    print("PASS: Exact duplicate detected.")
else:
    print("FAIL: Files are different.")
