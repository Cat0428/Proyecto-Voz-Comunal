from flask import Flask
from mongo import init_mongo

app = Flask(__name__)
mongo = init_mongo(app)

with app.app_context():
    db = mongo.db
    colecciones = db.list_collection_names()
    print("✅ Conectado a MongoDB Atlas")
    print("Colecciones:", colecciones)
    print(e)
