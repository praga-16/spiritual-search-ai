from app.services.vector_db import VectorDB

db = VectorDB()
db.create_collection()

print("✅ Qdrant Connected Successfully")