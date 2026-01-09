import os
from flask_pymongo import PyMongo
from dotenv import load_dotenv

load_dotenv()  # Carga variables del .env

mongo = PyMongo()

def init_mongo(app):
    mongo_uri = os.getenv("MONGO_URI")
    print(f"🔍 MONGO_URI en init_mongo: {mongo_uri}")
    
    if not mongo_uri:
        raise ValueError("❌ MONGO_URI no está configurado en el archivo .env")
    
    app.config["MONGO_URI"] = mongo_uri
    mongo.init_app(app)
    
    print("✅ MongoDB inicializado correctamente")
    return mongo

print("✅ mongo.py cargado correctamente")