# Voz Comunal - Plataforma de Participación Ciudadana

Voz Comunal es una plataforma web que busca empoderar a los ciudadanos de la comuna El Poblado mediante la participación activa en la toma de decisiones locales. A través de una interfaz web simple, los habitantes podrán conocer, debatir y votar propuestas relacionadas con el desarrollo urbano, actividades culturales, seguridad, medio ambiente y más.

## 🎯 Objetivos

### Objetivo General
Desarrollar una plataforma web funcional que permita a los ciudadanos de El Poblado participar activamente en la toma de decisiones comunitarias.

### Objetivos Específicos
- Facilitar la votación digital sobre temas de interés local
- Permitir a los ciudadanos proponer y debatir iniciativas comunitarias
- Fomentar la transparencia y la rendición de cuentas por parte de las autoridades locales
- Reforzar el sentido de pertenencia y responsabilidad cívica

## 🚀 Características

- **Sistema de Usuarios**: Registro y autenticación segura
- **Creación de Propuestas**: Los ciudadanos pueden crear propuestas en diferentes categorías
- **Sistema de Votación**: Votación digital con opciones de "A Favor", "En Contra" y "Abstención"
- **Comentarios y Debates**: Sistema de comentarios para fomentar el diálogo
- **Categorías**: Organización por temas (Desarrollo Urbano, Cultura, Seguridad, etc.)
- **Panel de Usuario**: Dashboard personalizado para cada usuario
- **Interfaz Responsiva**: Diseño moderno y adaptable a diferentes dispositivos

## 🛠️ Tecnologías Utilizadas

- **Backend**: Python 3.8+, Flask 2.3.3
- **Base de Datos**: SQLite (desarrollo), PostgreSQL/MySQL (producción)
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5.3
- **Autenticación**: Flask-Login
- **Formularios**: Flask-WTF, WTForms
- **ORM**: SQLAlchemy

## 📋 Requisitos del Sistema

- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Navegador web moderno

## 🔧 Instalación

### Instalación Rápida (Windows)
```bash
# Ejecutar el script de instalación automática
install.bat

# Iniciar la aplicación
start.bat
```

### Instalación Manual

#### 1. Clonar el Repositorio
```bash
git clone https://github.com/tu-usuario/voz-comunal.git
cd voz-comunal
```

#### 2. Crear Entorno Virtual (Recomendado)
```bash
python -m venv venv

# En Windows
venv\Scripts\activate

# En Linux/Mac
source venv/bin/activate
```

#### 3. Instalar Dependencias
```bash
pip install -r requirements.txt
```

#### 4. Configurar la Base de Datos
```bash
# Script de configuración automática
python setup.py
```

#### 5. Ejecutar la Aplicación
```bash
python app.py
```

La aplicación estará disponible en `http://localhost:5000`

### Credenciales de Acceso
- **Usuario administrador**: `admin`
- **Contraseña**: `admin123`
- **URL**: `http://localhost:5000`

## 📁 Estructura del Proyecto

```
voz-comunal/
├── app.py                 # Aplicación principal Flask
├── setup.py              # Script de configuración inicial
├── install.bat           # Script de instalación para Windows
├── start.bat             # Script de inicio para Windows
├── requirements.txt      # Dependencias de Python
├── env.example           # Variables de entorno de ejemplo
├── README.md             # Este archivo
├── INSTALACION.md        # Guía detallada de instalación
├── templates/            # Templates HTML
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── proposals.html
│   ├── proposal_detail.html
│   ├── create_proposal.html
│   └── admin/
│       ├── dashboard.html
│       ├── proposals.html
│       └── users.html
└── static/               # Archivos estáticos
    ├── css/
    │   └── style.css
    └── js/
        └── main.js
```

## 🗄️ Modelos de Base de Datos

### User (Usuario)
- Información personal del ciudadano
- Autenticación y autorización
- Relación con propuestas, votos y comentarios

### Category (Categoría)
- Categorías de propuestas (Desarrollo Urbano, Cultura, etc.)
- Descripción de cada categoría

### Proposal (Propuesta)
- Título y descripción de la propuesta
- Categoría y autor
- Estado (activa, cerrada, aprobada, rechazada)
- Fechas de creación y actualización

### Vote (Voto)
- Voto de un usuario en una propuesta
- Tipo de voto (a favor, en contra, abstención)
- Prevención de votos duplicados

### Comment (Comentario)
- Comentarios en las propuestas
- Autor y fecha del comentario

## 🎨 Características de la Interfaz

- **Diseño Responsivo**: Adaptable a móviles, tablets y escritorio
- **Bootstrap 5**: Framework CSS moderno y accesible
- **Iconos**: Bootstrap Icons para una mejor experiencia visual
- **Animaciones**: Transiciones suaves y efectos hover
- **Accesibilidad**: Cumple con estándares de accesibilidad web

## 🔐 Seguridad

- Autenticación segura con hash de contraseñas
- Protección CSRF en formularios
- Validación de datos en frontend y backend
- Sanitización de entrada de usuario
- Sesiones seguras con Flask-Login

## 📱 Funcionalidades por Página

### Página Principal (`/`)
- Presentación de la plataforma
- Propuestas recientes
- Categorías disponibles
- Llamadas a la acción

### Registro (`/register`)
- Formulario de registro de usuarios
- Validación de datos
- Verificación de unicidad de usuario/email

### Inicio de Sesión (`/login`)
- Autenticación de usuarios
- Redirección post-login
- Manejo de errores

### Panel de Usuario (`/dashboard`)
- Estadísticas personales
- Propuestas del usuario
- Votos realizados
- Acciones rápidas

### Lista de Propuestas (`/proposals`)
- Listado paginado de propuestas
- Filtros por categoría y estado
- Resultados de votación
- Búsqueda y ordenamiento

### Detalle de Propuesta (`/proposal/<id>`)
- Información completa de la propuesta
- Sistema de votación
- Comentarios y debates
- Resultados en tiempo real

### Crear Propuesta (`/create_proposal`)
- Formulario de creación
- Validación de datos
- Guías y consejos
- Categorización

## 🚀 Despliegue

### Desarrollo
```bash
python app.py
```

### Producción
Para producción, se recomienda usar:
- **Servidor WSGI**: Gunicorn
- **Proxy Reverso**: Nginx
- **Base de Datos**: PostgreSQL
- **Variables de Entorno**: Configuración segura

Ejemplo con Gunicorn:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 📞 Contacto

- **Email**: contacto@vozcomunal.gov.co
- **Ubicación**: Comuna El Poblado, Medellín
- **Proyecto**: [Voz Comunal](https://github.com/tu-usuario/voz-comunal)

## 🙏 Agradecimientos

- Comunidad de El Poblado
- Equipo de desarrollo
- Contribuidores y testers
- Tecnologías open source utilizadas

---

**Voz Comunal** - Construyendo una comunidad más participativa y democrática. 🏘️✨

