#!/usr/bin/env python3
"""
Script para crear una propuesta de prueba directamente en MongoDB
"""

import os
from dotenv import load_dotenv
from pymongo import MongoClient
from bson.objectid import ObjectId
from datetime import datetime
from urllib.parse import urlparse

load_dotenv()

def create_test_proposal():
    """Crear una propuesta de prueba en MongoDB"""
    
    print("=" * 60)
    print("📝 CREADOR DE PROPUESTA DE PRUEBA")
    print("=" * 60)
    
    # Obtener configuración
    mongo_uri = os.getenv("MONGO_URI")
    if not mongo_uri:
        print("❌ ERROR: MONGO_URI no está configurado en .env")
        return False
    
    try:
        # Conectar a MongoDB
        client = MongoClient(mongo_uri)
        parsed = urlparse(mongo_uri)
        path = parsed.path
        dbname = path.lstrip('/') if path and path != '/' else os.getenv('MONGO_DBNAME', 'voz_comunal')
        
        db = client[dbname]
        
        # Verificar conexión
        client.admin.command('ping')
        print("✅ Conectado a MongoDB")
        
        # Obtener usuario y categoría de prueba
        users_col = db['users']
        categories_col = db['categories']
        proposals_col = db['proposals']
        
        user = users_col.find_one({})
        category = categories_col.find_one({})
        
        if not user:
            print("❌ No hay usuarios en la base de datos")
            return False
        
        if not category:
            print("❌ No hay categorías en la base de datos")
            return False
        
        print(f"✅ Usuario encontrado: {user['username']}")
        print(f"✅ Categoría encontrada: {category['name']}")
        
        # Crear propuesta de prueba
        proposal = {
            'title': 'Propuesta de Prueba - Parque Nuevo en El Poblado',
            'description': 'Esta es una propuesta de prueba para verificar que el sistema de propuestas está funcionando correctamente. El objetivo sería crear un nuevo parque recreativo en la zona de El Poblado que ofrezca espacios para actividades deportivas y culturales.',
            'category_id': category['_id'],
            'author_id': user['_id'],
            'status': 'active',
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        result = proposals_col.insert_one(proposal)
        
        print(f"\n✅ PROPUESTA DE PRUEBA CREADA")
        print(f"   ID: {result.inserted_id}")
        print(f"   Título: {proposal['title']}")
        print(f"   Autor: {user['username']}")
        print(f"   Categoría: {category['name']}")
        
        print(f"\n📌 Puedes ver la propuesta en:")
        print(f"   http://localhost:5000/proposal/{result.inserted_id}")
        
        return True
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

if __name__ == '__main__':
    success = create_test_proposal()
    exit(0 if success else 1)
