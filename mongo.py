import os
from pymongo import MongoClient
from dotenv import load_dotenv
from urllib.parse import urlparse

load_dotenv()  # Carga variables del .env


class SimpleMongo:
    def __init__(self, client, db):
        self.client = client
        self.db = db


def init_mongo(app):
    mongo_uri = os.getenv("MONGO_URI")
    print(f"🔍 MONGO_URI en init_mongo: {mongo_uri}")

    if not mongo_uri:
        raise ValueError("❌ MONGO_URI no está configurado en el archivo .env")

    client = MongoClient(mongo_uri)
    parsed = urlparse(mongo_uri)
    path = parsed.path
    dbname = path.lstrip('/') if path and path != '/' else os.getenv('MONGO_DBNAME', 'voz_comunal')
    db = client[dbname]

    mongo = SimpleMongo(client, db)
    app.mongo = mongo

    print("✅ MongoDB inicializado correctamente")
    return mongo


print("✅ mongo.py cargado correctamente")