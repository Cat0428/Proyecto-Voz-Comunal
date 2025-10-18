#!/usr/bin/env python3
"""
Script de configuración inicial para Voz Comunal
"""

import os
import sys
import sqlite3
import hashlib
import secrets

def create_password_hash(password):
    """Crear hash de contraseña simple"""
    salt = secrets.token_hex(16)
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
    return f"{salt}${pwd_hash.hex()}"

def verify_password_hash(password, password_hash):
    """Verificar hash de contraseña"""
    try:
        salt, hash_part = password_hash.split('$')
        pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
        return pwd_hash.hex() == hash_part
    except:
        return False

def setup_database():
    """Configurar la base de datos"""
    
    print("🚀 Configurando Voz Comunal...")
    print("=" * 50)
    
    db_path = 'voz_comunal.db'
    
    try:
        # Conectar a la base de datos
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("📊 Creando estructura de la base de datos...")
        
        # Crear tabla de usuarios
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username VARCHAR(80) UNIQUE NOT NULL,
                email VARCHAR(120) UNIQUE NOT NULL,
                password_hash VARCHAR(200) NOT NULL,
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
        
        print("✅ Estructura de base de datos creada")
        
        # Verificar si ya existe un administrador
        cursor.execute('SELECT COUNT(*) FROM user WHERE is_admin = 1')
        admin_count = cursor.fetchone()[0]
        
        if admin_count == 0:
            print("👤 Creando usuario administrador...")
            
            admin_password = 'admin123'
            admin_password_hash = create_password_hash(admin_password)
            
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
            
            print("✅ Usuario administrador creado")
            print(f"   Usuario: admin")
            print(f"   Contraseña: {admin_password}")
        else:
            print("ℹ️  Usuario administrador ya existe")
        
        # Crear categorías
        cursor.execute('SELECT COUNT(*) FROM category')
        category_count = cursor.fetchone()[0]
        
        if category_count == 0:
            print("📂 Creando categorías...")
            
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
            
            print("✅ Categorías creadas")
        else:
            print("ℹ️  Categorías ya existen")
        
        # Crear propuestas de ejemplo
        cursor.execute('SELECT COUNT(*) FROM proposal')
        proposal_count = cursor.fetchone()[0]
        
        if proposal_count == 0:
            print("📝 Creando propuestas de ejemplo...")
            
            # Obtener ID del administrador
            cursor.execute('SELECT id FROM user WHERE is_admin = 1 LIMIT 1')
            admin_result = cursor.fetchone()
            
            if admin_result:
                admin_id = admin_result[0]
                
                sample_proposals = [
                    (
                        'Construcción de Ciclo Vía en Avenida El Poblado',
                        'Propuesta para construir una ciclo vía segura en la Avenida El Poblado que conecte con el centro de la ciudad. Esto mejoraría la movilidad sostenible y reduciría el tráfico vehicular.',
                        1, admin_id
                    ),
                    (
                        'Festival de Música Local en el Parque Lleras',
                        'Organizar un festival mensual de música local en el Parque Lleras para promover artistas de la comuna y crear espacios de entretenimiento familiar.',
                        2, admin_id
                    ),
                    (
                        'Instalación de Cámaras de Seguridad en Zonas Residenciales',
                        'Implementar un sistema de videovigilancia en las zonas residenciales de El Poblado para mejorar la seguridad ciudadana y disuadir actividades delictivas.',
                        3, admin_id
                    )
                ]
                
                cursor.executemany('''
                    INSERT INTO proposal (title, description, category_id, author_id)
                    VALUES (?, ?, ?, ?)
                ''', sample_proposals)
                
                print("✅ Propuestas de ejemplo creadas")
            else:
                print("⚠️  No se pudo crear propuestas de ejemplo (admin no encontrado)")
        else:
            print("ℹ️  Propuestas de ejemplo ya existen")
        
        # Confirmar cambios
        conn.commit()
        conn.close()
        
        print("\n" + "=" * 50)
        print("✅ Configuración completada!")
        print("\n📋 Próximos pasos:")
        print("1. Instalar dependencias: pip install -r requirements.txt")
        print("2. Ejecutar aplicación: python app.py")
        print("3. Visitar: http://localhost:5000")
        print("4. Iniciar sesión con:")
        print("   Usuario: admin")
        print("   Contraseña: admin123")
        
        return True
        
    except Exception as e:
        print(f"❌ Error durante la configuración: {e}")
        return False

def check_dependencies():
    """Verificar dependencias"""
    
    print("🔍 Verificando dependencias...")
    
    required_packages = [
        'flask',
        'flask-sqlalchemy',
        'flask-login',
        'flask-wtf',
        'wtforms',
        'werkzeug',
        'python-dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - No instalado")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  Faltan {len(missing_packages)} dependencias:")
        print("Ejecuta: pip install -r requirements.txt")
        return False
    
    print("✅ Todas las dependencias están instaladas")
    return True

if __name__ == '__main__':
    print("🏘️  Voz Comunal - Configuración Inicial")
    print("=" * 60)
    
    # Verificar dependencias
    deps_ok = check_dependencies()
    
    if not deps_ok:
        print("\n❌ Instala las dependencias antes de continuar")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    
    # Configurar base de datos
    setup_ok = setup_database()
    
    if setup_ok:
        print("\n🎉 ¡Voz Comunal está listo para usar!")
    else:
        print("\n❌ Error en la configuración")
        sys.exit(1)


