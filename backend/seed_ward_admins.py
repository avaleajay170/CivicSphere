from mongo_config import users_collection
from werkzeug.security import generate_password_hash
from datetime import datetime

ward_admins = [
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

# Clear existing ward admins
users_collection.delete_many({"role": "ward_admin"})

for name, slug in ward_admins:
    email = f"{slug}.admin@pmc.gov.in"

    users_collection.insert_one({
        "name": f"Ward Officer – {name}",
        "email": email,
        "password": generate_password_hash(f"{slug.capitalize()}@123"),
        "role": "ward_admin",
        "constituency": slug,
        "status": "active",
        "created_at": datetime.utcnow()
    })

print("✅ ALL Pune Ward Administrators added successfully")
