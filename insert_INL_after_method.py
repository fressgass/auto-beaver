import os

# Directory containing your .sql files
directory = r"C:\Users\KELLTM2\OneDrive - Idaho National Laboratory\Documents\Negotiated Rates\DEV1"

# Load method call text from external file
with open("method_call.sql", "r", encoding="utf-8") as f:
    method_call = f.read()

# Load INL block text from external file
with open("insert_block.sql", "r", encoding="utf-8") as f:
    insert_block = f.read()

# Process each SQL file
for filename in os.listdir(directory):
    if filename.lower().endswith(".sql"):
        full_path = os.path.join(directory, filename)

        # Read content
        with open(full_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Insert INL block after method call
        if method_call in content:
            updated = content.replace(method_call, method_call + "\n" + insert_block)

            # Write updated content
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(updated)

            print(f"Updated: {filename}")
        else:
            print(f"Method call not found in: {filename}")