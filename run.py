#!/usr/bin/env python3
"""
Script principal para ejecutar Voz Comunal
"""

import os
import sys
from app import app, init_db

def main():
    """Función principal"""
    
    print("🏘️  Voz Comunal - Plataforma de Participación Ciudadana")
    print("=" * 60)
    print("Comuna El Poblado, Medellín")
    print("=" * 60)
    
    # Verificar si existe la base de datos
    db_path = 'voz_comunal.db'
    if not os.path.exists(db_path):
        print("📊 Inicializando base de datos...")
        init_db()
        print("✅ Base de datos inicializada")
        
        print("\n⚠️  IMPORTANTE: Ejecuta 'python create_admin.py' para crear un usuario administrador")
        print("   Luego podrás acceder al panel de administración")
    
    print(f"\n🚀 Iniciando servidor en modo {'desarrollo' if app.debug else 'producción'}...")
    print("📍 URL: http://localhost:5000")
    print("🛑 Presiona Ctrl+C para detener el servidor")
    print("=" * 60)
    
    try:
        # Ejecutar la aplicación
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True
        )
    except KeyboardInterrupt:
        print("\n\n👋 Servidor detenido. ¡Hasta luego!")
    except Exception as e:
        print(f"\n❌ Error al iniciar el servidor: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()



