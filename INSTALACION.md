# Guía de Instalación - Voz Comunal

## 📋 Requisitos Previos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Git (opcional, para clonar el repositorio)

## 🚀 Instalación Rápida

### 1. Descargar el Proyecto

```bash
# Si tienes Git
git clone https://github.com/tu-usuario/voz-comunal.git
cd voz-comunal

# O descarga y extrae el archivo ZIP
```

### 2. Crear Entorno Virtual

```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# En Windows:
venv\Scripts\activate

# En Linux/Mac:
source venv/bin/activate
```

### 3. Instalar Dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar Variables de Entorno

```bash
# Copiar archivo de ejemplo
cp env.example .env

# Editar .env con tus configuraciones (opcional para desarrollo)
```

### 5. Inicializar Base de Datos

```bash
# Crear usuario administrador y datos de ejemplo
python create_admin.py
```

### 6. Ejecutar la Aplicación

```bash
# Opción 1: Script de inicio
python run.py

# Opción 2: Directamente
python app.py
```

### 7. Acceder a la Aplicación

Abre tu navegador y visita: `http://localhost:5000`

**Credenciales de administrador:**
- Usuario: `admin`
- Contraseña: `admin123`

## 🔧 Configuración Avanzada

### Variables de Entorno

Crea un archivo `.env` con las siguientes variables:

```env
# Configuración de Flask
SECRET_KEY=tu-clave-secreta-muy-segura
FLASK_ENV=development
FLASK_DEBUG=True

# Base de datos
DATABASE_URL=sqlite:///voz_comunal.db

# Email (opcional)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=tu-email@gmail.com
MAIL_PASSWORD=tu-contraseña-de-aplicacion

# Administrador
ADMIN_EMAIL=admin@vozcomunal.gov.co
ADMIN_PASSWORD=admin123
```

### Base de Datos

#### SQLite (por defecto)
```env
DATABASE_URL=sqlite:///voz_comunal.db
```

#### PostgreSQL
```env
DATABASE_URL=postgresql://usuario:contraseña@localhost/voz_comunal
```

#### MySQL
```env
DATABASE_URL=mysql://usuario:contraseña@localhost/voz_comunal
```

## 🐳 Instalación con Docker (Opcional)

### 1. Crear Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
```

### 2. Crear docker-compose.yml

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - DATABASE_URL=sqlite:///voz_comunal.db
    volumes:
      - ./data:/app/data
```

### 3. Ejecutar con Docker

```bash
docker-compose up -d
```

## 🚀 Despliegue en Producción

### 1. Configuración de Producción

```bash
# Configurar variables de entorno
export FLASK_ENV=production
export SECRET_KEY=tu-clave-secreta-muy-segura
export DATABASE_URL=postgresql://usuario:contraseña@localhost/voz_comunal
```

### 2. Instalar Gunicorn

```bash
pip install gunicorn
```

### 3. Ejecutar con Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

### 4. Configurar Nginx (Opcional)

```nginx
server {
    listen 80;
    server_name tu-dominio.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 🔍 Verificación de la Instalación

### 1. Verificar Dependencias

```bash
pip list
```

### 2. Verificar Base de Datos

```bash
python -c "from app import app, db; app.app_context().push(); print('Tablas:', db.engine.table_names())"
```

### 3. Verificar Usuario Admin

```bash
python -c "from app import app, db, User; app.app_context().push(); admin = User.query.filter_by(is_admin=True).first(); print('Admin:', admin.username if admin else 'No encontrado')"
```

## 🛠️ Solución de Problemas

### Error: "Module not found"

```bash
# Verificar que el entorno virtual esté activado
which python
# Debe mostrar la ruta del entorno virtual

# Reinstalar dependencias
pip install -r requirements.txt --force-reinstall
```

### Error: "Database is locked"

```bash
# Eliminar archivo de base de datos y recrear
rm voz_comunal.db
python create_admin.py
```

### Error: "Port already in use"

```bash
# Cambiar puerto en app.py
app.run(port=5001)

# O matar proceso en puerto 5000
# En Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# En Linux/Mac:
lsof -ti:5000 | xargs kill -9
```

### Error: "Permission denied"

```bash
# Dar permisos de ejecución
chmod +x run.py
chmod +x create_admin.py
```

## 📞 Soporte

Si encuentras problemas durante la instalación:

1. Verifica que Python 3.8+ esté instalado
2. Asegúrate de que el entorno virtual esté activado
3. Revisa los logs de error
4. Consulta la documentación de Flask
5. Contacta al equipo de desarrollo

## 🎯 Próximos Pasos

Después de la instalación exitosa:

1. **Cambiar contraseña de administrador**
2. **Configurar categorías de propuestas**
3. **Personalizar la interfaz**
4. **Configurar backup de base de datos**
5. **Implementar sistema de notificaciones por email**

---

¡Felicitaciones! 🎉 Voz Comunal está listo para usar.



