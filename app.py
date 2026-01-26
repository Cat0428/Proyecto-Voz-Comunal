from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import markupsafe
import flask as _flask_mod
# Compat: algunas versiones de Flask-WTF importan `Markup` desde `flask`.
# Flask 2.3 lo movió a `markupsafe`. Aquí hacemos un pequeño shim.
setattr(_flask_mod, 'Markup', markupsafe.Markup)

# Compat shim para `werkzeug.urls.url_encode` que algunas dependencias esperan
import urllib.parse
import werkzeug.urls as _werkzeug_urls
def _compat_url_encode(params):
    try:
        return urllib.parse.urlencode(params)
    except Exception:
        return ''
setattr(_werkzeug_urls, 'url_encode', _compat_url_encode)
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo
from werkzeug.security import generate_password_hash, check_password_hash
import hashlib
import secrets
from datetime import datetime
import os
from dotenv import load_dotenv
from mongo import init_mongo # Asegúrate de tener un archivo mongo.py que maneje la conexión a MongoDB
from bson.objectid import ObjectId
from pymongo import DESCENDING

app = Flask(__name__)
load_dotenv()
# Inicializar conexión a MongoDB (devuelve wrapper con .db)
mongo = init_mongo(app)

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Por favor, inicia sesión para acceder a esta página.'

# Referencias a colecciones
users_col = mongo.db.users
categories_col = mongo.db.categories
proposals_col = mongo.db.proposals
votes_col = mongo.db.votes
comments_col = mongo.db.comments


class User(UserMixin):
    def __init__(self, data):
        self._data = data
        self.id = str(data.get('_id'))
        self.username = data.get('username')
        self.email = data.get('email')
        self.password_hash = data.get('password_hash')
        self.full_name = data.get('full_name')
        self.address = data.get('address')
        self.phone = data.get('phone')
        self.is_admin = data.get('is_admin', False)
        self.created_at = data.get('created_at')

    def get_id(self):
        return self.id

    @staticmethod
    def find_by_username(username):
        doc = users_col.find_one({'username': username})
        return User(doc) if doc else None

    @staticmethod
    def find_by_email(email):
        doc = users_col.find_one({'email': email})
        return User(doc) if doc else None

    @staticmethod
    def find_by_id(user_id):
        try:
            oid = ObjectId(user_id)
        except:
            return None
        doc = users_col.find_one({'_id': oid})
        return User(doc) if doc else None

# Formularios
class LoginForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired()])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    submit = SubmitField('Iniciar Sesión')

class RegisterForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired(), Length(min=4, max=20)])
    email = StringField('Email', validators=[DataRequired()])
    full_name = StringField('Nombre Completo', validators=[DataRequired(), Length(min=2, max=100)])
    address = StringField('Dirección', validators=[DataRequired(), Length(min=10, max=200)])
    phone = StringField('Teléfono', validators=[Length(max=20)])
    password = PasswordField('Contraseña', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Confirmar Contraseña', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Registrarse')

class ProposalForm(FlaskForm):
    title = StringField('Título', validators=[DataRequired(), Length(min=5, max=200)])
    description = TextAreaField('Descripción', validators=[DataRequired(), Length(min=20)])
    category_id = SelectField('Categoría', coerce=str, validators=[DataRequired()])
    submit = SubmitField('Crear Propuesta')

class CommentForm(FlaskForm):
    content = TextAreaField('Comentario', validators=[DataRequired(), Length(min=5, max=500)])
    submit = SubmitField('Comentar')

def create_password_hash(password):
    """Crear hash de contraseña compatible con setup.py"""
    salt = secrets.token_hex(16)
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
    return f"{salt}${pwd_hash.hex()}"

def verify_password_hash(password, password_hash):
    """Verificar hash de contraseña compatible con setup.py"""
    try:
        salt, hash_part = password_hash.split('$')
        pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
        return pwd_hash.hex() == hash_part
    except:
        # Fallback a werkzeug para compatibilidad
        return check_password_hash(password_hash, password)

@login_manager.user_loader
def load_user(user_id):
    return User.find_by_id(user_id)

# Rutas principales
@app.route('/')
def index():
    # Usar aggregation para hacer join con category y author
    proposals = list(proposals_col.aggregate([
        {'$match': {'status': 'active'}},
        {'$sort': {'created_at': DESCENDING}},
        {'$limit': 6},
        {'$lookup': {
            'from': 'categories',
            'localField': 'category_id',
            'foreignField': '_id',
            'as': 'category'
        }},
        {'$lookup': {
            'from': 'users',
            'localField': 'author_id',
            'foreignField': '_id',
            'as': 'author'
        }},
        {'$unwind': {
            'path': '$category',
            'preserveNullAndEmptyArrays': True
        }},
        {'$unwind': {
            'path': '$author',
            'preserveNullAndEmptyArrays': True
        }}
    ]))
    categories = list(categories_col.find())
    return render_template('index.html', proposals=proposals, categories=categories)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user_doc = users_col.find_one({'username': form.username.data})
        if user_doc and verify_password_hash(form.password.data, user_doc.get('password_hash', '')):
            user = User(user_doc)
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        flash('Usuario o contraseña incorrectos', 'error')
    
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        # Validar formato de email
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, form.email.data):
            flash('Por favor ingresa un email válido (ejemplo: usuario@ejemplo.com)', 'error')
            return render_template('register.html', form=form)
        
        # Verificar si el usuario ya existe
        if users_col.find_one({'username': form.username.data}):
            flash('El nombre de usuario ya está en uso', 'error')
            return render_template('register.html', form=form)
        
        if users_col.find_one({'email': form.email.data.lower()}):
            flash('El email ya está registrado', 'error')
            return render_template('register.html', form=form)
        
        # Crear nuevo usuario
        user_doc = {
            'username': form.username.data,
            'email': form.email.data.lower(),
            'full_name': form.full_name.data,
            'address': form.address.data,
            'phone': form.phone.data,
            'password_hash': create_password_hash(form.password.data),
            'is_admin': False,
            'created_at': datetime.utcnow()
        }
        
        try:
            result = users_col.insert_one(user_doc)
            print(f"✅ Usuario registrado exitosamente: {form.username.data} ({form.email.data})")
            flash('Registro exitoso. Ahora puedes iniciar sesión.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            print(f"❌ Error al registrar usuario: {e}")
            flash(f'Error al registrar: {str(e)}', 'error')
    else:
        if request.method == 'POST' and form.errors:
            print(f"❌ Errores en el formulario de registro: {form.errors}")
    
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_oid = ObjectId(current_user.id)
    # Propuestas del usuario con lookup
    user_proposals = list(proposals_col.aggregate([
        {'$match': {'author_id': user_oid}},
        {'$sort': {'created_at': DESCENDING}},
        {'$lookup': {
            'from': 'categories',
            'localField': 'category_id',
            'foreignField': '_id',
            'as': 'category'
        }},
        {'$lookup': {
            'from': 'users',
            'localField': 'author_id',
            'foreignField': '_id',
            'as': 'author'
        }},
        {'$unwind': {
            'path': '$category',
            'preserveNullAndEmptyArrays': True
        }},
        {'$unwind': {
            'path': '$author',
            'preserveNullAndEmptyArrays': True
        }}
    ]))
    user_votes = list(votes_col.find({'user_id': user_oid}))
    # Propuestas recientes con lookup
    recent_proposals = list(proposals_col.aggregate([
        {'$match': {'status': 'active'}},
        {'$sort': {'created_at': DESCENDING}},
        {'$limit': 5},
        {'$lookup': {
            'from': 'categories',
            'localField': 'category_id',
            'foreignField': '_id',
            'as': 'category'
        }},
        {'$lookup': {
            'from': 'users',
            'localField': 'author_id',
            'foreignField': '_id',
            'as': 'author'
        }},
        {'$unwind': {
            'path': '$category',
            'preserveNullAndEmptyArrays': True
        }},
        {'$unwind': {
            'path': '$author',
            'preserveNullAndEmptyArrays': True
        }}
    ]))

    return render_template('dashboard.html', 
                         user_proposals=user_proposals, 
                         user_votes=user_votes,
                         recent_proposals=recent_proposals)

@app.route('/proposals')
def proposals():
    page = request.args.get('page', 1, type=int)
    category_id = request.args.get('category', '')
    status = request.args.get('status', 'active')
    
    # Construir query dinámicamente
    query = {}
    if status:
        query['status'] = status
    
    if category_id:
        try:
            query['category_id'] = ObjectId(category_id)
        except:
            pass

    per_page = 10
    skip = (page - 1) * per_page
    
    # Obtener número total de documentos para paginación
    total_docs = proposals_col.count_documents(query)
    total_pages = (total_docs + per_page - 1) // per_page
    
    print(f"📊 Propuestas - Filtros: status={status}, category={category_id}, page={page}")
    print(f"   Total de propuestas que coinciden: {total_docs}")
    
    # Usar aggregation para hacer joins
    proposals_list = list(proposals_col.aggregate([
        {'$match': query},
        {'$sort': {'created_at': DESCENDING}},
        {'$skip': skip},
        {'$limit': per_page},
        {'$lookup': {
            'from': 'categories',
            'localField': 'category_id',
            'foreignField': '_id',
            'as': 'category'
        }},
        {'$lookup': {
            'from': 'users',
            'localField': 'author_id',
            'foreignField': '_id',
            'as': 'author'
        }},
        {'$lookup': {
            'from': 'votes',
            'localField': '_id',
            'foreignField': 'proposal_id',
            'as': 'votes'
        }},
        {'$lookup': {
            'from': 'comments',
            'localField': '_id',
            'foreignField': 'proposal_id',
            'as': 'comments'
        }},
        {'$unwind': {
            'path': '$category',
            'preserveNullAndEmptyArrays': True
        }},
        {'$unwind': {
            'path': '$author',
            'preserveNullAndEmptyArrays': True
        }}
    ]))

    categories = list(categories_col.find())
    
    # Crear objeto de paginación compatible con template
    class PaginationObj:
        def __init__(self, items, page, total_pages, total):
            self.items = items
            self.page = page
            self.pages = total_pages
            self.total = total
            self.has_prev = page > 1
            self.prev_num = page - 1
            self.has_next = page < total_pages
            self.next_num = page + 1
        
        def iter_pages(self):
            if self.pages <= 7:
                for x in range(1, self.pages + 1):
                    yield x
            else:
                if self.page <= 3:
                    for x in range(1, 5):
                        yield x
                    yield None
                    yield self.pages
                elif self.page > self.pages - 3:
                    yield 1
                    yield None
                    for x in range(self.pages - 3, self.pages + 1):
                        yield x
                else:
                    yield 1
                    yield None
                    for x in range(self.page - 1, self.page + 2):
                        yield x
                    yield None
                    yield self.pages
    
    pagination = PaginationObj(proposals_list, page, total_pages, total_docs)
    
    return render_template('proposals.html', 
                         proposals=pagination, 
                         categories=categories,
                         current_category=category_id,
                         current_status=status)

@app.route('/proposal/<proposal_id>')
def proposal_detail(proposal_id):
    try:
        pid = ObjectId(proposal_id)
    except:
        return redirect(url_for('proposals'))

    # Usar aggregation para hacer join con category y author
    proposal_list = list(proposals_col.aggregate([
        {'$match': {'_id': pid}},
        {'$lookup': {
            'from': 'categories',
            'localField': 'category_id',
            'foreignField': '_id',
            'as': 'category'
        }},
        {'$lookup': {
            'from': 'users',
            'localField': 'author_id',
            'foreignField': '_id',
            'as': 'author'
        }},
        {'$unwind': {
            'path': '$category',
            'preserveNullAndEmptyArrays': True
        }},
        {'$unwind': {
            'path': '$author',
            'preserveNullAndEmptyArrays': True
        }}
    ]))
    
    if not proposal_list:
        return redirect(url_for('proposals'))
    
    proposal = proposal_list[0]

    # Obtener comentarios con información del autor
    comments = list(comments_col.aggregate([
        {'$match': {'proposal_id': pid}},
        {'$sort': {'created_at': DESCENDING}},
        {'$lookup': {
            'from': 'users',
            'localField': 'user_id',
            'foreignField': '_id',
            'as': 'author'
        }},
        {'$unwind': {
            'path': '$author',
            'preserveNullAndEmptyArrays': True
        }}
    ]))
    
    print(f"📝 Comentarios obtenidos: {len(list(comments))}")
    # Volver a ejecutar la agregación porque la consumimos arriba
    comments = list(comments_col.aggregate([
        {'$match': {'proposal_id': pid}},
        {'$sort': {'created_at': DESCENDING}},
        {'$lookup': {
            'from': 'users',
            'localField': 'user_id',
            'foreignField': '_id',
            'as': 'author'
        }},
        {'$unwind': {
            'path': '$author',
            'preserveNullAndEmptyArrays': True
        }}
    ]))

    # Obtener estadísticas de votos
    total_votes = votes_col.count_documents({'proposal_id': pid})
    yes_votes = votes_col.count_documents({'proposal_id': pid, 'vote_type': 'yes'})
    no_votes = votes_col.count_documents({'proposal_id': pid, 'vote_type': 'no'})
    abstain_votes = votes_col.count_documents({'proposal_id': pid, 'vote_type': 'abstain'})

    # Verificar si el usuario actual ya votó
    user_vote = None
    if current_user.is_authenticated:
        try:
            user_oid = ObjectId(current_user.id)
            v = votes_col.find_one({'user_id': user_oid, 'proposal_id': pid})
            user_vote = v
        except:
            user_vote = None

    comment_form = CommentForm()

    return render_template('proposal_detail.html', 
                         proposal=proposal, 
                         comments=comments,
                         total_votes=total_votes,
                         yes_votes=yes_votes,
                         no_votes=no_votes,
                         abstain_votes=abstain_votes,
                         user_vote=user_vote,
                         comment_form=comment_form)

@app.route('/create_proposal', methods=['GET', 'POST'])
@login_required
def create_proposal():
    form = ProposalForm()
    
    # Cargar opciones de categorías SIEMPRE (GET y POST)
    categories_list = list(categories_col.find())
    form.category_id.choices = [(str(c.get('_id')), c.get('name')) for c in categories_list]
    
    # Inicializar categorías si no existen
    if len(form.category_id.choices) == 0:
        print("⚠️  No hay categorías, inicializando...")
        init_db()
        categories_list = list(categories_col.find())
        form.category_id.choices = [(str(c.get('_id')), c.get('name')) for c in categories_list]
    
    print(f"\n📋 Opciones de categoría disponibles: {len(form.category_id.choices)}")
    for value, label in form.category_id.choices:
        print(f"   - {label} (ID: {value})")
    
    if request.method == 'POST':
        print(f"\n📝 POST RECIBIDO - Datos del formulario:")
        print(f"   - Title: {request.form.get('title', 'VACÍO')[:50]}...")
        print(f"   - Description: {request.form.get('description', 'VACÍO')[:50]}...")
        print(f"   - Category ID: {request.form.get('category_id', 'VACÍO')}")
        print(f"   - CSRF Token: {'PRESENTE' if request.form.get('csrf_token') else 'AUSENTE'}")
    
    if form.validate_on_submit():
        print("✅ FORMULARIO VALIDADO CORRECTAMENTE")
        
        category_data = form.category_id.data
        print(f"   - Datos de categoría recibidos: {category_data} (tipo: {type(category_data).__name__})")
        
        try:
            category_oid = ObjectId(category_data)
            print(f"   - Convertido a ObjectId: {category_oid}")
        except Exception as e:
            category_oid = None
            print(f"   - ERROR al convertir: {e}")
            flash('Error: Categoría inválida', 'error')
            return render_template('create_proposal.html', form=form)

        proposal_doc = {
            'title': form.title.data.strip(),
            'description': form.description.data.strip(),
            'category_id': category_oid,
            'author_id': ObjectId(current_user.id),
            'status': 'active',
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        try:
            res = proposals_col.insert_one(proposal_doc)
            print(f"   ✅ Propuesta guardada con ID: {res.inserted_id}")
            flash('¡Propuesta creada exitosamente! Gracias por tu contribución.', 'success')
            return redirect(url_for('proposal_detail', proposal_id=str(res.inserted_id)))
        except Exception as e:
            error_msg = f'Error al crear la propuesta: {str(e)}'
            flash(error_msg, 'error')
            print(f"   ❌ {error_msg}")
    else:
        # Log de errores de validación
        if request.method == 'POST':
            print("❌ ERRORES DE VALIDACIÓN DEL FORMULARIO:")
            if form.errors:
                for field, errors in form.errors.items():
                    for error in errors:
                        print(f"   - {field}: {error}")
            else:
                print("   No hay errores específicos (problema general)")
    
    return render_template('create_proposal.html', form=form)

@app.route('/vote/<proposal_id>/<vote_type>')
@login_required
def vote(proposal_id, vote_type):
    if vote_type not in ['yes', 'no', 'abstain']:
        flash('Tipo de voto inválido', 'error')
        return redirect(url_for('proposal_detail', proposal_id=proposal_id))

    try:
        pid = ObjectId(proposal_id)
    except:
        flash('Propuesta no válida', 'error')
        return redirect(url_for('proposals'))

    proposal = proposals_col.find_one({'_id': pid})
    if not proposal or proposal.get('status') != 'active':
        flash('Esta propuesta ya no está disponible para votar', 'error')
        return redirect(url_for('proposal_detail', proposal_id=proposal_id))

    user_oid = ObjectId(current_user.id)
    existing_vote = votes_col.find_one({'user_id': user_oid, 'proposal_id': pid})

    if existing_vote:
        votes_col.update_one({'_id': existing_vote['_id']}, {'$set': {'vote_type': vote_type, 'created_at': datetime.utcnow()}})
    else:
        votes_col.insert_one({'user_id': user_oid, 'proposal_id': pid, 'vote_type': vote_type, 'created_at': datetime.utcnow()})

    flash('Voto registrado exitosamente', 'success')
    return redirect(url_for('proposal_detail', proposal_id=proposal_id))

@app.route('/comment/<proposal_id>', methods=['POST'])
@login_required
def add_comment(proposal_id):
    form = CommentForm()
    try:
        pid = ObjectId(proposal_id)
    except:
        return redirect(url_for('proposals'))

    proposal = proposals_col.find_one({'_id': pid})
    if not proposal:
        return redirect(url_for('proposals'))

    if form.validate_on_submit():
        comment_doc = {
            'content': form.content.data,
            'user_id': ObjectId(current_user.id),
            'proposal_id': pid,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        comments_col.insert_one(comment_doc)
        flash('Comentario agregado exitosamente', 'success')

    return redirect(url_for('proposal_detail', proposal_id=proposal_id))

# Admin Routes
@app.route('/admin')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Acceso denegado. Se requieren permisos de administrador.', 'error')
        return redirect(url_for('dashboard'))
    
    # Estadísticas generales
    total_users = users_col.count_documents({})
    total_proposals = proposals_col.count_documents({})
    total_votes = votes_col.count_documents({})
    total_comments = comments_col.count_documents({})

    # Propuestas por estado
    active_proposals = proposals_col.count_documents({'status': 'active'})
    closed_proposals = proposals_col.count_documents({'status': 'closed'})
    approved_proposals = proposals_col.count_documents({'status': 'approved'})
    rejected_proposals = proposals_col.count_documents({'status': 'rejected'})

    # Propuestas recientes con lookup
    recent_proposals = list(proposals_col.aggregate([
        {'$sort': {'created_at': DESCENDING}},
        {'$limit': 10},
        {'$lookup': {
            'from': 'categories',
            'localField': 'category_id',
            'foreignField': '_id',
            'as': 'category'
        }},
        {'$lookup': {
            'from': 'users',
            'localField': 'author_id',
            'foreignField': '_id',
            'as': 'author'
        }},
        {'$unwind': {
            'path': '$category',
            'preserveNullAndEmptyArrays': True
        }},
        {'$unwind': {
            'path': '$author',
            'preserveNullAndEmptyArrays': True
        }}
    ]))

    # Usuarios recientes
    recent_users = list(users_col.find().sort('created_at', DESCENDING).limit(10))

    # Propuestas más votadas (agregación)
    pipeline = [
        {'$group': {'_id': '$proposal_id', 'vote_count': {'$sum': 1}}},
        {'$sort': {'vote_count': -1}},
        {'$limit': 5},
        {'$lookup': {'from': 'proposals', 'localField': '_id', 'foreignField': '_id', 'as': 'proposal'}},
        {'$unwind': '$proposal'},
        {'$lookup': {
            'from': 'categories',
            'localField': 'proposal.category_id',
            'foreignField': '_id',
            'as': 'proposal.category'
        }},
        {'$lookup': {
            'from': 'users',
            'localField': 'proposal.author_id',
            'foreignField': '_id',
            'as': 'proposal.author'
        }},
        {'$unwind': {
            'path': '$proposal.category',
            'preserveNullAndEmptyArrays': True
        }},
        {'$unwind': {
            'path': '$proposal.author',
            'preserveNullAndEmptyArrays': True
        }}
    ]
    most_voted = list(votes_col.aggregate(pipeline))
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         total_proposals=total_proposals,
                         total_votes=total_votes,
                         total_comments=total_comments,
                         active_proposals=active_proposals,
                         closed_proposals=closed_proposals,
                         approved_proposals=approved_proposals,
                         rejected_proposals=rejected_proposals,
                         recent_proposals=recent_proposals,
                         recent_users=recent_users,
                         most_voted=most_voted)

@app.route('/admin/proposals')
@login_required
def admin_proposals():
    if not current_user.is_admin:
        flash('Acceso denegado. Se requieren permisos de administrador.', 'error')
        return redirect(url_for('dashboard'))
    
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    query = {}
    if status_filter:
        query['status'] = status_filter

    per_page = 20
    skip = (page - 1) * per_page
    proposals = list(proposals_col.aggregate([
        {'$match': query},
        {'$sort': {'created_at': DESCENDING}},
        {'$skip': skip},
        {'$limit': per_page},
        {'$lookup': {
            'from': 'categories',
            'localField': 'category_id',
            'foreignField': '_id',
            'as': 'category'
        }},
        {'$lookup': {
            'from': 'users',
            'localField': 'author_id',
            'foreignField': '_id',
            'as': 'author'
        }},
        {'$unwind': {
            'path': '$category',
            'preserveNullAndEmptyArrays': True
        }},
        {'$unwind': {
            'path': '$author',
            'preserveNullAndEmptyArrays': True
        }}
    ]))

    return render_template('admin/proposals.html', proposals=proposals, status_filter=status_filter)

@app.route('/admin/users')
@login_required
def admin_users():
    if not current_user.is_admin:
        flash('Acceso denegado. Se requieren permisos de administrador.', 'error')
        return redirect(url_for('dashboard'))
    
    page = request.args.get('page', 1, type=int)
    per_page = 20
    skip = (page - 1) * per_page
    users = list(users_col.find().sort('created_at', DESCENDING).skip(skip).limit(per_page))

    return render_template('admin/users.html', users=users)

@app.route('/admin/proposal/<proposal_id>/status', methods=['POST'])
@login_required
def admin_change_proposal_status(proposal_id):
    if not current_user.is_admin:
        flash('Acceso denegado. Se requieren permisos de administrador.', 'error')
        return redirect(url_for('dashboard'))

    try:
        pid = ObjectId(proposal_id)
    except:
        flash('ID inválido', 'error')
        return redirect(url_for('admin_proposals'))

    new_status = request.form.get('status')

    if new_status in ['active', 'closed', 'approved', 'rejected']:
        proposals_col.update_one({'_id': pid}, {'$set': {'status': new_status}})
        flash(f'Estado de la propuesta cambiado a {new_status}', 'success')
    else:
        flash('Estado inválido', 'error')

    return redirect(url_for('admin_proposals'))

@app.route('/admin/user/<user_id>/toggle_admin', methods=['POST'])
@login_required
def admin_toggle_user_admin(user_id):
    if not current_user.is_admin:
        flash('Acceso denegado. Se requieren permisos de administrador.', 'error')
        return redirect(url_for('dashboard'))

    if user_id == current_user.id:
        flash('No puedes modificar tus propios permisos de administrador', 'error')
        return redirect(url_for('admin_users'))

    try:
        uid = ObjectId(user_id)
    except:
        flash('ID inválido', 'error')
        return redirect(url_for('admin_users'))

    doc = users_col.find_one({'_id': uid})
    if not doc:
        flash('Usuario no encontrado', 'error')
        return redirect(url_for('admin_users'))

    new_status = not doc.get('is_admin', False)
    users_col.update_one({'_id': uid}, {'$set': {'is_admin': new_status}})

    status = 'administrador' if new_status else 'usuario regular'
    flash(f"{doc.get('full_name', doc.get('username'))} ahora es {status}", 'success')
    return redirect(url_for('admin_users'))

# Función para inicializar datos de ejemplo
def init_db():
    # Crear índices y categorías iniciales en MongoDB
    users_col.create_index('username', unique=True)
    users_col.create_index('email', unique=True)
    categories_col.create_index('name', unique=True)
    votes_col.create_index([('user_id', 1), ('proposal_id', 1)], unique=True)

    if categories_col.count_documents({}) == 0:
        categories = [
            {'name': 'Desarrollo Urbano', 'description': 'Propuestas relacionadas con infraestructura y planificación urbana'},
            {'name': 'Cultura', 'description': 'Actividades culturales, eventos y espacios artísticos'},
            {'name': 'Seguridad', 'description': 'Medidas de seguridad ciudadana y prevención'},
            {'name': 'Medio Ambiente', 'description': 'Iniciativas ambientales y sostenibilidad'},
            {'name': 'Educación', 'description': 'Propuestas educativas y formativas'},
            {'name': 'Salud', 'description': 'Servicios de salud y bienestar comunitario'},
            {'name': 'Deportes', 'description': 'Actividades deportivas y recreativas'},
            {'name': 'Transporte', 'description': 'Movilidad y transporte público'}
        ]
        categories_col.insert_many(categories)
        print("Categorías creadas exitosamente")

if __name__ == '__main__':
    if os.environ.get("FLASK_ENV") == "development":
        init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)

