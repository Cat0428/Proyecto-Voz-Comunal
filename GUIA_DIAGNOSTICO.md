# Guía de Solución de Problemas - Registro de Propuestas

## ¿Qué se ha corregido?

### 1. **Botones de votación (CORREGIDO ✅)**
   - **Problema**: Los botones usaban `proposal.id` que no existe en MongoDB
   - **Solución**: Cambiado a `proposal['_id']|string` en todos los templates
   - **Archivos afectados**:
     - `templates/proposal_detail.html` - Botones de votación y comentarios
     - `templates/admin/proposals.html` - Formularios de administración

### 2. **Registro de propuestas (EN INVESTIGACIÓN 🔍)**
   - **Síntoma**: Las propuestas no se registran cuando se envía el formulario
   - **Verificaciones realizadas**:
     - ✅ MongoDB está conectado y funcionando
     - ✅ Las categorías están inicializadas correctamente
     - ✅ Las inserciones en MongoDB funcionan correctamente
     - ⚠️ Validación del formulario HTML/Flask-WTF en investigación

## Pasos para diagnosticar problemas

### 1. Verificar que MongoDB está correctamente configurado

```bash
python check_db.py
```

Esto mostrará:
- Estado de la conexión a MongoDB
- Número de documentos en cada colección
- Lista de categorías disponibles

### 2. Probar creación directa de propuesta

```bash
python create_test_proposal.py
```

Esto:
- Crea una propuesta de prueba directamente en MongoDB
- Verifica que la inserción funciona correctamente
- Te da la URL para ver la propuesta creada

### 3. Monitorear logs de la aplicación

Cuando inicies la aplicación:

```bash
python run.py
```

O si usas el script start.bat, abre una terminal PowerShell y ejecuta:

```bash
python run.py
```

**Busca estos mensajes en la consola**:
- ✅ `✅ FORMULARIO VALIDADO CORRECTAMENTE` - El formulario pasó validación
- ❌ `❌ ERRORES DE VALIDACIÓN DEL FORMULARIO:` - Hay errores de validación
- ✅ `✅ PROPUESTA GUARDADA CON ID:` - La propuesta se insertó exitosamente

### 4. Verificar errores en el navegador

Al intentar crear una propuesta, busca:
- Mensajes de error rojos en el formulario
- Panel de herramientas de desarrollador (F12) > Consola para errores JavaScript
- Panel de herramientas de desarrollador > Network para ver la respuesta del servidor

## Qué hacer si aún no funciona

1. **Verifica que estés logueado** - Necesitas estar autenticado para crear propuestas
2. **Verifica que hay categorías** - Ejecuta `python check_db.py` para confirmar
3. **Revisa los logs** - Ejecuta la app con `python run.py` y busca los mensajes de diagnóstico
4. **Limpia la caché del navegador** - A veces hay problemas de caché (Ctrl+Shift+Delete)
5. **Verifica el archivo .env** - Asegúrate de que `MONGO_URI` está configurado correctamente

## Próximas acciones

Si el problema persiste después de seguir estos pasos, necesitamos:
1. Revisar los logs exactos que muestra la consola
2. Verificar si el formulario está enviando los datos correctamente
3. Revisar si hay errores de validación específicos

Ejecuta la app y copia los mensajes de la consola cuando intentes crear una propuesta.
