#!/usr/bin/env python3
"""
Script para verificar la conexión a MongoDB y la inicialización de datos
"""

import os
from dotenv import load_dotenv
from pymongo import MongoClient
from bson.objectid import ObjectId
from urllib.parse import urlparse

load_dotenv()

def check_mongodb():
    """Verificar conexión a MongoDB y datos iniciales"""
    
    print("=" * 60)
    print("🔍 VERIFICACIÓN DE MONGODB - VOZ COMUNAL")
    print("=" * 60)
    
    # Obtener configuración
    mongo_uri = os.getenv("MONGO_URI")
    if not mongo_uri:
        print("❌ ERROR: MONGO_URI no está configurado en .env")
        print("   Añade MONGO_URI a tu archivo .env")
        return False
    
    print(f"✅ MONGO_URI encontrado")
    print(f"   URI: {mongo_uri.replace(mongo_uri.split(':')[2].split('@')[0], '***')}")
    
    try:
        # Conectar a MongoDB
        client = MongoClient(mongo_uri)
        
        # Obtener nombre de la base de datos
        parsed = urlparse(mongo_uri)
        path = parsed.path
        dbname = path.lstrip('/') if path and path != '/' else os.getenv('MONGO_DBNAME', 'voz_comunal')
        
        db = client[dbname]
        
        # Verificar conexión
        client.admin.command('ping')
        print(f"✅ Conectado a MongoDB - Base de datos: {dbname}")
        
        # Verificar colecciones
        collections_needed = ['users', 'categories', 'proposals', 'votes', 'comments']
        
        print("\n📋 ESTADO DE COLECCIONES:")
        for col_name in collections_needed:
            col = db[col_name]
            count = col.count_documents({})
            print(f"   • {col_name}: {count} documentos")
        
        # Verificar categorías específicamente
        print("\n🏷️  CATEGORÍAS DISPONIBLES:")
        categories_col = db['categories']
        categories = list(categories_col.find())
        
        if len(categories) == 0:
            print("   ❌ NO hay categorías. Inicializando...")
            categories_data = [
                {'name': 'Desarrollo Urbano', 'description': 'Propuestas relacionadas con infraestructura y planificación urbana'},
                {'name': 'Cultura', 'description': 'Actividades culturales, eventos y espacios artísticos'},
                {'name': 'Seguridad', 'description': 'Medidas de seguridad ciudadana y prevención'},
                {'name': 'Medio Ambiente', 'description': 'Iniciativas ambientales y sostenibilidad'},
                {'name': 'Educación', 'description': 'Propuestas educativas y formativas'},
                {'name': 'Salud', 'description': 'Servicios de salud y bienestar comunitario'},
                {'name': 'Deportes', 'description': 'Actividades deportivas y recreativas'},
                {'name': 'Transporte', 'description': 'Movilidad y transporte público'}
            ]
            result = categories_col.insert_many(categories_data)
            print(f"   ✅ Se insertaron {len(result.inserted_ids)} categorías")
        else:
            for i, cat in enumerate(categories, 1):
                print(f"   {i}. {cat['name']}")
        
        # Verificar índices
        print("\n🔑 ÍNDICES:")
        print("   • users (índices):")
        for idx in db['users'].list_indexes():
            print(f"     - {idx['name']}")
        
        print("\n✅ BASE DE DATOS VERIFICADA CORRECTAMENTE")
        return True
        
    except Exception as e:
        print(f"❌ ERROR DE CONEXIÓN: {e}")
        print("\nSOLUCIONES POSIBLES:")
        print("1. Verifica que MongoDB está ejecutándose")
        print("2. Verifica que la URI es correcta en el archivo .env")
        print("3. Verifica que tienes acceso a MongoDB")
        return False

if __name__ == '__main__':
    success = check_mongodb()
    exit(0 if success else 1)
