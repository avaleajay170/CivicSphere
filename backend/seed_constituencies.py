from mongo_config import constituencies_collection

# Format: (Full Name, Short Slug)
# Slug MUST match ward_admin.constituency field
constituencies = [
    ("Ambegaon Assembly Constituency", "ambegaon"),
    ("Baramati Assembly Constituency", "baramati"),
    ("Bhosari Assembly Constituency", "bhosari"),
    ("Bhor Assembly Constituency", "bhor"),
    ("Chinchwad Assembly Constituency", "chinchwad"),
    ("Daund Assembly Constituency", "daund"),
    ("Hadapsar Assembly Constituency", "hadapsar"),
    ("Indapur Assembly Constituency", "indapur"),
    ("Junnar Assembly Constituency", "junnar"),
    ("Kasba Peth Assembly Constituency", "kasba_peth"),
    ("Khadakwasala Assembly Constituency", "khadakwasala"),
    ("Khed Alandi Assembly Constituency", "khed_alandi"),
    ("Kothrud Assembly Constituency", "kothrud"),
    ("Maval Assembly Constituency", "maval"),
    ("Parvati Assembly Constituency", "parvati"),
    ("Pimpri Assembly Constituency", "pimpri"),
    ("Pune Cantonment Assembly Constituency", "pune_cantonment"),
    ("Purandar Assembly Constituency", "purandar"),
    ("Shirur Assembly Constituency", "shirur"),
    ("Shivajinagar Assembly Constituency", "shivajinagar"),
    ("Vadgaon Sheri Assembly Constituency", "vadgaon_sheri"),
]

# Clear existing constituencies
constituencies_collection.delete_many({})

for name, slug in constituencies:
    constituencies_collection.insert_one({
        "constituency_id": slug,  # Use short slug to match ward_admin.constituency
        "name": name,
        "city": "Pune",
        "admin_role": "ward_admin",
        "active": True
    })

print("✅ Pune Assembly Constituencies added successfully")
print(f"✅ {len(constituencies)} constituencies with matching slugs")
