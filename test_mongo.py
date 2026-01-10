from flask import Flask
from mongo import init_mongo
from flask import Flask
from mongo import init_mongo
import os

# Primero verifica que la variable de entorno esté cargada
print("MONGO_URI =", os.getenv("MONGO_URI"))

app = Flask(__name__)

try:
    mongo = init_mongo(app)
    with app.app_context():
        db = mongo.db
        colecciones = db.list_collection_names()
        print("✅ Conectado a MongoDB Atlas")
        print("Colecciones:", colecciones)
except Exception as e:
    print("❌ Error al conectar a MongoDB:")
    print(e)