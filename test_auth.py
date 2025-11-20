from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

uri = os.getenv("MONGO_URI")

try:
    client = MongoClient(uri)
    print("Intentando conectar...")
    dbs = client.list_database_names()
    print("Conectado correctamente 🎉")
    print("Bases de datos disponibles:", dbs)

except Exception as e:
    print("❌ Error de autenticación o conexión")
    print(str(e))

