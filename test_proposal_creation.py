#!/usr/bin/env python3
"""
Script para diagnosticar problemas con el formulario de propuestas
"""

import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from app import app, proposals_col, categories_col, users_col
from bson.objectid import ObjectId
from datetime import datetime

def test_form_creation():
    """Test de creación de propuesta a través del formulario"""
    
    print("=" * 60)
    print("🧪 TEST DE CREACIÓN DE PROPUESTA")
    print("=" * 60)
    
    with app.app_context():
        # Obtener datos de prueba
        user = users_col.find_one({'username': 'David'})
        category = categories_col.find_one({})
        
        if not user:
            print("❌ Usuario no encontrado")
            return False
        
        if not category:
            print("❌ Categoría no encontrada")
            return False
        
        print(f"✅ Usuario: {user['username']} (ID: {user['_id']})")
        print(f"✅ Categoría: {category['name']} (ID: {category['_id']})")
        
        # Simular creación de propuesta como lo hace la función
        proposal_data = {
            'title': 'Test Propuesta desde Script',
            'description': 'Esta es una propuesta de prueba para verificar que todo funciona correctamente. Se trata de una propuesta de prueba que debería guardarse sin problemas en la base de datos MongoDB.',
            'category_id': category['_id'],  # Ya es ObjectId
            'author_id': user['_id'],  # Ya es ObjectId
            'status': 'active',
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        print("\n📝 Datos a insertar:")
        for key, value in proposal_data.items():
            print(f"   - {key}: {value} ({type(value).__name__})")
        
        try:
            result = proposals_col.insert_one(proposal_data)
            print(f"\n✅ PROPUESTA CREADA EXITOSAMENTE")
            print(f"   ID: {result.inserted_id}")
            
            # Verificar que se creó
            found = proposals_col.find_one({'_id': result.inserted_id})
            if found:
                print(f"✅ Propuesta verificada en la base de datos")
                return True
            else:
                print(f"❌ No se pudo verificar la propuesta")
                return False
                
        except Exception as e:
            print(f"❌ ERROR al insertar: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == '__main__':
    success = test_form_creation()
    exit(0 if success else 1)
