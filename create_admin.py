#!/usr/bin/env python3
"""
Script para crear un usuario administrador en Voz Comunal
"""

import os
import sys
from werkzeug.security import generate_password_hash

# Agregar el directorio actual al path para importar app
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db, User

def create_admin_user():
    """Crear un usuario administrador"""
    
    with app.app_context():
        # Crear tablas si no existen
        db.create_all()
        
        # Verificar si ya existe un admin
        existing_admin = User.query.filter_by(is_admin=True).first()
        if existing_admin:
            print(f"Ya existe un usuario administrador: {existing_admin.username}")
            return
        
        # Datos del administrador
        admin_data = {
            'username': 'admin',
            'email': 'admin@vozcomunal.gov.co',
            'full_name': 'Administrador del Sistema',
            'address': 'Comuna El Poblado, Medellín',
            'phone': '300-000-0000',
            'password': 'admin123',
            'is_admin': True
        }
        
        # Crear usuario administrador
        admin_user = User(
            username=admin_data['username'],
            email=admin_data['email'],
            full_name=admin_data['full_name'],
            address=admin_data['address'],
            phone=admin_data['phone'],
            password_hash=generate_password_hash(admin_data['password']),
            is_admin=admin_data['is_admin']
        )
        
        try:
            db.session.add(admin_user)
            db.session.commit()
            
            print("✅ Usuario administrador creado exitosamente!")
            print(f"   Usuario: {admin_data['username']}")
            print(f"   Email: {admin_data['email']}")
            print(f"   Contraseña: {admin_data['password']}")
            print("\n⚠️  IMPORTANTE: Cambia la contraseña después del primer inicio de sesión")
            
        except Exception as e:
            print(f"❌ Error al crear el usuario administrador: {e}")
            db.session.rollback()

def create_sample_data():
    """Crear datos de ejemplo para testing"""
    
    with app.app_context():
        from app import Category, Proposal
        
        # Crear categorías si no existen
        if Category.query.count() == 0:
            categories = [
                Category(name='Desarrollo Urbano', description='Propuestas relacionadas con infraestructura y planificación urbana'),
                Category(name='Cultura', description='Actividades culturales, eventos y espacios artísticos'),
                Category(name='Seguridad', description='Medidas de seguridad ciudadana y prevención'),
                Category(name='Medio Ambiente', description='Iniciativas ambientales y sostenibilidad'),
                Category(name='Educación', description='Propuestas educativas y formativas'),
                Category(name='Salud', description='Servicios de salud y bienestar comunitario'),
                Category(name='Deportes', description='Actividades deportivas y recreativas'),
                Category(name='Transporte', description='Movilidad y transporte público')
            ]
            
            for category in categories:
                db.session.add(category)
            
            db.session.commit()
            print("✅ Categorías creadas exitosamente")
        
        # Crear propuestas de ejemplo si no existen
        if Proposal.query.count() == 0:
            admin_user = User.query.filter_by(is_admin=True).first()
            if admin_user:
                sample_proposals = [
                    {
                        'title': 'Construcción de Ciclo Vía en Avenida El Poblado',
                        'description': 'Propuesta para construir una ciclo vía segura en la Avenida El Poblado que conecte con el centro de la ciudad. Esto mejoraría la movilidad sostenible y reduciría el tráfico vehicular.',
                        'category_id': 1,  # Desarrollo Urbano
                        'author_id': admin_user.id
                    },
                    {
                        'title': 'Festival de Música Local en el Parque Lleras',
                        'description': 'Organizar un festival mensual de música local en el Parque Lleras para promover artistas de la comuna y crear espacios de entretenimiento familiar.',
                        'category_id': 2,  # Cultura
                        'author_id': admin_user.id
                    },
                    {
                        'title': 'Instalación de Cámaras de Seguridad en Zonas Residenciales',
                        'description': 'Implementar un sistema de videovigilancia en las zonas residenciales de El Poblado para mejorar la seguridad ciudadana y disuadir actividades delictivas.',
                        'category_id': 3,  # Seguridad
                        'author_id': admin_user.id
                    }
                ]
                
                for proposal_data in sample_proposals:
                    proposal = Proposal(**proposal_data)
                    db.session.add(proposal)
                
                db.session.commit()
                print("✅ Propuestas de ejemplo creadas exitosamente")

if __name__ == '__main__':
    print("🚀 Inicializando Voz Comunal...")
    print("=" * 50)
    
    # Crear usuario administrador
    create_admin_user()
    
    print("\n" + "=" * 50)
    
    # Crear datos de ejemplo
    create_sample_data()
    
    print("\n" + "=" * 50)
    print("✅ Inicialización completada!")
    print("\nPara iniciar la aplicación, ejecuta:")
    print("   python app.py")
    print("\nLuego visita: http://localhost:5000")
    print("   Usuario admin: admin")
    print("   Contraseña: admin123")



