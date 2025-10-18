#!/usr/bin/env python3
"""
Script mejorado para inicializar la base de datos de Voz Comunal
"""

import os
import sys
import sqlite3
from werkzeug.security import generate_password_hash

def init_database():
    """Inicializar la base de datos SQLite directamente"""
    
    print("🚀 Inicializando Voz Comunal...")
    print("=" * 50)
    
    # Crear base de datos SQLite
    db_path = 'voz_comunal.db'
    
    try:
        # Conectar a la base de datos
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("📊 Creando tablas de la base de datos...")
        
        # Crear tabla de usuarios
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username VARCHAR(80) UNIQUE NOT NULL,
                email VARCHAR(120) UNIQUE NOT NULL,
                password_hash VARCHAR(120) NOT NULL,
                full_name VARCHAR(100) NOT NULL,
                address VARCHAR(200) NOT NULL,
                phone VARCHAR(20),
                is_admin BOOLEAN DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Crear tabla de categorías
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS category (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(50) UNIQUE NOT NULL,
                description TEXT
            )
        ''')
        
        # Crear tabla de propuestas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS proposal (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title VARCHAR(200) NOT NULL,
                description TEXT NOT NULL,
                category_id INTEGER NOT NULL,
                author_id INTEGER NOT NULL,
                status VARCHAR(20) DEFAULT 'active',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                vote_deadline DATETIME,
                FOREIGN KEY (category_id) REFERENCES category (id),
                FOREIGN KEY (author_id) REFERENCES user (id)
            )
        ''')
        
        # Crear tabla de votos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vote (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                proposal_id INTEGER NOT NULL,
                vote_type VARCHAR(10) NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES user (id),
                FOREIGN KEY (proposal_id) REFERENCES proposal (id),
                UNIQUE(user_id, proposal_id)
            )
        ''')
        
        # Crear tabla de comentarios
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS comment (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                user_id INTEGER NOT NULL,
                proposal_id INTEGER NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES user (id),
                FOREIGN KEY (proposal_id) REFERENCES proposal (id)
            )
        ''')
        
        print("✅ Tablas creadas exitosamente")
        
        # Verificar si ya existe un administrador
        cursor.execute('SELECT COUNT(*) FROM user WHERE is_admin = 1')
        admin_count = cursor.fetchone()[0]
        
        if admin_count == 0:
            print("👤 Creando usuario administrador...")
            
            # Crear usuario administrador
            admin_password_hash = generate_password_hash('admin123')
            cursor.execute('''
                INSERT INTO user (username, email, password_hash, full_name, address, phone, is_admin)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                'admin',
                'admin@vozcomunal.gov.co',
                admin_password_hash,
                'Administrador del Sistema',
                'Comuna El Poblado, Medellín',
                '300-000-0000',
                1
            ))
            
            print("✅ Usuario administrador creado exitosamente!")
            print("   Usuario: admin")
            print("   Email: admin@vozcomunal.gov.co")
            print("   Contraseña: admin123")
            print("\n⚠️  IMPORTANTE: Cambia la contraseña después del primer inicio de sesión")
        else:
            print("ℹ️  Ya existe un usuario administrador")
        
        # Crear categorías
        print("📂 Creando categorías...")
        cursor.execute('SELECT COUNT(*) FROM category')
        category_count = cursor.fetchone()[0]
        
        if category_count == 0:
            categories = [
                ('Desarrollo Urbano', 'Propuestas relacionadas con infraestructura y planificación urbana'),
                ('Cultura', 'Actividades culturales, eventos y espacios artísticos'),
                ('Seguridad', 'Medidas de seguridad ciudadana y prevención'),
                ('Medio Ambiente', 'Iniciativas ambientales y sostenibilidad'),
                ('Educación', 'Propuestas educativas y formativas'),
                ('Salud', 'Servicios de salud y bienestar comunitario'),
                ('Deportes', 'Actividades deportivas y recreativas'),
                ('Transporte', 'Movilidad y transporte público')
            ]
            
            cursor.executemany('''
                INSERT INTO category (name, description)
                VALUES (?, ?)
            ''', categories)
            
            print("✅ Categorías creadas exitosamente")
        else:
            print("ℹ️  Las categorías ya existen")
        
        # Crear propuestas de ejemplo
        print("📝 Creando propuestas de ejemplo...")
        cursor.execute('SELECT COUNT(*) FROM proposal')
        proposal_count = cursor.fetchone()[0]
        
        if proposal_count == 0:
            # Obtener ID del administrador
            cursor.execute('SELECT id FROM user WHERE is_admin = 1 LIMIT 1')
            admin_id = cursor.fetchone()[0]
            
            sample_proposals = [
                (
                    'Construcción de Ciclo Vía en Avenida El Poblado',
                    'Propuesta para construir una ciclo vía segura en la Avenida El Poblado que conecte con el centro de la ciudad. Esto mejoraría la movilidad sostenible y reduciría el tráfico vehicular.',
                    1,  # Desarrollo Urbano
                    admin_id
                ),
                (
                    'Festival de Música Local en el Parque Lleras',
                    'Organizar un festival mensual de música local en el Parque Lleras para promover artistas de la comuna y crear espacios de entretenimiento familiar.',
                    2,  # Cultura
                    admin_id
                ),
                (
                    'Instalación de Cámaras de Seguridad en Zonas Residenciales',
                    'Implementar un sistema de videovigilancia en las zonas residenciales de El Poblado para mejorar la seguridad ciudadana y disuadir actividades delictivas.',
                    3,  # Seguridad
                    admin_id
                )
            ]
            
            cursor.executemany('''
                INSERT INTO proposal (title, description, category_id, author_id)
                VALUES (?, ?, ?, ?)
            ''', sample_proposals)
            
            print("✅ Propuestas de ejemplo creadas exitosamente")
        else:
            print("ℹ️  Las propuestas de ejemplo ya existen")
        
        # Confirmar cambios
        conn.commit()
        conn.close()
        
        print("\n" + "=" * 50)
        print("✅ Inicialización completada!")
        print("\nPara iniciar la aplicación, ejecuta:")
        print("   python app.py")
        print("\nLuego visita: http://localhost:5000")
        print("   Usuario admin: admin")
        print("   Contraseña: admin123")
        
    except Exception as e:
        print(f"❌ Error durante la inicialización: {e}")
        return False
    
    return True

if __name__ == '__main__':
    success = init_database()
    if not success:
        sys.exit(1)


