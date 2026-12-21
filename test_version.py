
from modules.version_tracker import register_document

file_path = input("Enter PDF path: ")
client_id = input("Enter client ID: ")

result = register_document(file_path, client_id)

print(result)
