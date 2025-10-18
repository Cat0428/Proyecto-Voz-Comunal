# Solución de Errores - Voz Comunal

## 🚨 Problema: Errores al ejecutar create_admin.py

### Error Original
Al ejecutar `python create_admin.py` se presentaban 4 errores relacionados con:
1. Problemas de codificación de caracteres en la ruta del usuario
2. Dependencias de Flask no disponibles
3. Configuración de base de datos
4. Importación de módulos

### ✅ Solución Implementada

Se han creado nuevos scripts que resuelven estos problemas:

#### 1. Script de Configuración Mejorado (`setup.py`)
- **No depende de Flask** para la configuración inicial
- **Maneja la codificación** de caracteres correctamente
- **Crea la base de datos SQLite** directamente
- **Verifica dependencias** automáticamente

#### 2. Scripts de Windows (`install.bat` y `start.bat`)
- **Instalación automática** en Windows
- **Manejo de errores** mejorado
- **Interfaz amigable** para usuarios no técnicos

#### 3. Sistema de Hash de Contraseñas Compatible
- **Función personalizada** de hash de contraseñas
- **Compatibilidad** con diferentes versiones
- **Seguridad mejorada** con salt aleatorio

## 🚀 Instrucciones de Instalación Corregidas

### Opción 1: Instalación Automática (Recomendada)
```bash
# En Windows, ejecutar:
install.bat

# Luego iniciar la aplicación:
start.bat
```

### Opción 2: Instalación Manual
```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Configurar base de datos
python setup.py

# 3. Ejecutar aplicación
python app.py
```

## 🔧 Cambios Técnicos Realizados

### 1. Nuevo Sistema de Hash de Contraseñas
```python
def create_password_hash(password):
    """Crear hash de contraseña compatible"""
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
        return check_password_hash(password_hash, password)
```

### 2. Script de Configuración Independiente
- **No requiere Flask** para la configuración inicial
- **Crea tablas SQLite** directamente
- **Maneja errores** de manera robusta
- **Verifica dependencias** antes de continuar

### 3. Scripts de Windows
- **install.bat**: Instalación completa automática
- **start.bat**: Inicio de la aplicación
- **Manejo de errores** con mensajes claros
- **Verificación de Python** antes de continuar

## 📋 Verificación de la Solución

### 1. Verificar Instalación
```bash
# Ejecutar el script de configuración
python setup.py

# Debería mostrar:
# ✅ Todas las dependencias están instaladas
# ✅ Estructura de base de datos creada
# ✅ Usuario administrador creado
# ✅ Categorías creadas
# ✅ Propuestas de ejemplo creadas
```

### 2. Verificar Base de Datos
```bash
# Verificar que existe el archivo
ls voz_comunal.db

# Verificar contenido (opcional)
sqlite3 voz_comunal.db "SELECT * FROM user WHERE is_admin = 1;"
```

### 3. Verificar Aplicación
```bash
# Ejecutar la aplicación
python app.py

# Debería mostrar:
# * Running on http://127.0.0.1:5000
# * Debug mode: on
```

## 🛠️ Solución de Problemas Adicionales

### Error: "Module not found"
```bash
# Verificar que las dependencias estén instaladas
pip list | grep -i flask

# Reinstalar si es necesario
pip install -r requirements.txt --force-reinstall
```

### Error: "Database is locked"
```bash
# Eliminar archivo de base de datos y recrear
rm voz_comunal.db
python setup.py
```

### Error: "Port already in use"
```bash
# Cambiar puerto en app.py
app.run(port=5001)

# O matar proceso en puerto 5000
# En Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### Error: "Permission denied"
```bash
# Dar permisos de ejecución
chmod +x setup.py
chmod +x install.bat
chmod +x start.bat
```

## 📞 Soporte Adicional

Si aún experimentas problemas:

1. **Verifica la versión de Python**:
   ```bash
   python --version
   # Debe ser 3.8 o superior
   ```

2. **Verifica el entorno virtual**:
   ```bash
   which python
   # Debe mostrar la ruta del entorno virtual
   ```

3. **Revisa los logs de error**:
   - Los scripts muestran mensajes de error detallados
   - Revisa la consola para mensajes específicos

4. **Contacta al equipo de desarrollo**:
   - Proporciona el mensaje de error completo
   - Incluye la versión de Python y sistema operativo

## 🎯 Próximos Pasos

Después de resolver los errores:

1. **Cambiar contraseña de administrador**
2. **Configurar categorías personalizadas**
3. **Personalizar la interfaz**
4. **Configurar backup de base de datos**
5. **Implementar notificaciones por email**

---

**¡Los errores han sido resueltos!** 🎉 

La aplicación Voz Comunal ahora debería funcionar correctamente con los nuevos scripts de instalación y configuración.


