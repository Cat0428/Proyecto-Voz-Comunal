from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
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

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///voz_comunal.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Por favor, inicia sesión para acceder a esta página.'

# Modelos de base de datos
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    proposals = db.relationship('Proposal', backref='author', lazy=True)
    votes = db.relationship('Vote', backref='voter', lazy=True)
    comments = db.relationship('Comment', backref='author', lazy=True)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    
    # Relaciones
    proposals = db.relationship('Proposal', backref='category', lazy=True)

class Proposal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), default='active')  # active, closed, approved, rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    vote_deadline = db.Column(db.DateTime, nullable=True)
    
    # Relaciones
    votes = db.relationship('Vote', backref='proposal', lazy=True, cascade='all, delete-orphan')
    comments = db.relationship('Comment', backref='proposal', lazy=True, cascade='all, delete-orphan')

class Vote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    proposal_id = db.Column(db.Integer, db.ForeignKey('proposal.id'), nullable=False)
    vote_type = db.Column(db.String(10), nullable=False)  # 'yes', 'no', 'abstain'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Evitar votos duplicados
    __table_args__ = (db.UniqueConstraint('user_id', 'proposal_id', name='unique_user_proposal_vote'),)

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    proposal_id = db.Column(db.Integer, db.ForeignKey('proposal.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Formularios
class LoginForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired()])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    submit = SubmitField('Iniciar Sesión')

class RegisterForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired(), Length(min=4, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    full_name = StringField('Nombre Completo', validators=[DataRequired(), Length(min=2, max=100)])
    address = StringField('Dirección', validators=[DataRequired(), Length(min=10, max=200)])
    phone = StringField('Teléfono', validators=[Length(max=20)])
    password = PasswordField('Contraseña', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Confirmar Contraseña', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Registrarse')

class ProposalForm(FlaskForm):
    title = StringField('Título', validators=[DataRequired(), Length(min=5, max=200)])
    description = TextAreaField('Descripción', validators=[DataRequired(), Length(min=20)])
    category_id = SelectField('Categoría', coerce=int, validators=[DataRequired()])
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
    return User.query.get(int(user_id))

# Rutas principales
@app.route('/')
def index():
    proposals = Proposal.query.filter_by(status='active').order_by(Proposal.created_at.desc()).limit(6).all()
    categories = Category.query.all()
    return render_template('index.html', proposals=proposals, categories=categories)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and verify_password_hash(form.password.data, user.password_hash):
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
        # Verificar si el usuario ya existe
        if User.query.filter_by(username=form.username.data).first():
            flash('El nombre de usuario ya está en uso', 'error')
            return render_template('register.html', form=form)
        
        if User.query.filter_by(email=form.email.data).first():
            flash('El email ya está registrado', 'error')
            return render_template('register.html', form=form)
        
        # Crear nuevo usuario
        user = User(
            username=form.username.data,
            email=form.email.data,
            full_name=form.full_name.data,
            address=form.address.data,
            phone=form.phone.data,
            password_hash=create_password_hash(form.password.data)
        )
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registro exitoso. Ahora puedes iniciar sesión.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_proposals = Proposal.query.filter_by(author_id=current_user.id).order_by(Proposal.created_at.desc()).all()
    user_votes = Vote.query.filter_by(user_id=current_user.id).all()
    recent_proposals = Proposal.query.filter_by(status='active').order_by(Proposal.created_at.desc()).limit(5).all()
    
    return render_template('dashboard.html', 
                         user_proposals=user_proposals, 
                         user_votes=user_votes,
                         recent_proposals=recent_proposals)

@app.route('/proposals')
def proposals():
    page = request.args.get('page', 1, type=int)
    category_id = request.args.get('category', type=int)
    status = request.args.get('status', 'active')
    
    query = Proposal.query
    if category_id:
        query = query.filter_by(category_id=category_id)
    if status:
        query = query.filter_by(status=status)
    
    proposals = query.order_by(Proposal.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False)
    
    categories = Category.query.all()
    return render_template('proposals.html', proposals=proposals, categories=categories)

@app.route('/proposal/<int:id>')
def proposal_detail(id):
    proposal = Proposal.query.get_or_404(id)
    comments = Comment.query.filter_by(proposal_id=id).order_by(Comment.created_at.desc()).all()
    
    # Obtener estadísticas de votos
    total_votes = Vote.query.filter_by(proposal_id=id).count()
    yes_votes = Vote.query.filter_by(proposal_id=id, vote_type='yes').count()
    no_votes = Vote.query.filter_by(proposal_id=id, vote_type='no').count()
    abstain_votes = Vote.query.filter_by(proposal_id=id, vote_type='abstain').count()
    
    # Verificar si el usuario actual ya votó
    user_vote = None
    if current_user.is_authenticated:
        user_vote = Vote.query.filter_by(user_id=current_user.id, proposal_id=id).first()
    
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
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
    
    if form.validate_on_submit():
        proposal = Proposal(
            title=form.title.data,
            description=form.description.data,
            category_id=form.category_id.data,
            author_id=current_user.id
        )
        
        db.session.add(proposal)
        db.session.commit()
        
        flash('Propuesta creada exitosamente', 'success')
        return redirect(url_for('proposal_detail', id=proposal.id))
    
    return render_template('create_proposal.html', form=form)

@app.route('/vote/<int:proposal_id>/<vote_type>')
@login_required
def vote(proposal_id, vote_type):
    if vote_type not in ['yes', 'no', 'abstain']:
        flash('Tipo de voto inválido', 'error')
        return redirect(url_for('proposal_detail', id=proposal_id))
    
    proposal = Proposal.query.get_or_404(proposal_id)
    
    # Verificar si la propuesta está activa
    if proposal.status != 'active':
        flash('Esta propuesta ya no está disponible para votar', 'error')
        return redirect(url_for('proposal_detail', id=proposal_id))
    
    # Verificar si ya votó
    existing_vote = Vote.query.filter_by(user_id=current_user.id, proposal_id=proposal_id).first()
    
    if existing_vote:
        # Actualizar voto existente
        existing_vote.vote_type = vote_type
        existing_vote.created_at = datetime.utcnow()
    else:
        # Crear nuevo voto
        vote = Vote(
            user_id=current_user.id,
            proposal_id=proposal_id,
            vote_type=vote_type
        )
        db.session.add(vote)
    
    db.session.commit()
    flash('Voto registrado exitosamente', 'success')
    return redirect(url_for('proposal_detail', id=proposal_id))

@app.route('/comment/<int:proposal_id>', methods=['POST'])
@login_required
def add_comment(proposal_id):
    form = CommentForm()
    proposal = Proposal.query.get_or_404(proposal_id)
    
    if form.validate_on_submit():
        comment = Comment(
            content=form.content.data,
            user_id=current_user.id,
            proposal_id=proposal_id
        )
        
        db.session.add(comment)
        db.session.commit()
        
        flash('Comentario agregado exitosamente', 'success')
    
    return redirect(url_for('proposal_detail', id=proposal_id))

# Admin Routes
@app.route('/admin')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Acceso denegado. Se requieren permisos de administrador.', 'error')
        return redirect(url_for('dashboard'))
    
    # Estadísticas generales
    total_users = User.query.count()
    total_proposals = Proposal.query.count()
    total_votes = Vote.query.count()
    total_comments = Comment.query.count()
    
    # Propuestas por estado
    active_proposals = Proposal.query.filter_by(status='active').count()
    closed_proposals = Proposal.query.filter_by(status='closed').count()
    approved_proposals = Proposal.query.filter_by(status='approved').count()
    rejected_proposals = Proposal.query.filter_by(status='rejected').count()
    
    # Propuestas recientes
    recent_proposals = Proposal.query.order_by(Proposal.created_at.desc()).limit(10).all()
    
    # Usuarios recientes
    recent_users = User.query.order_by(User.created_at.desc()).limit(10).all()
    
    # Propuestas más votadas
    most_voted = db.session.query(Proposal, db.func.count(Vote.id).label('vote_count'))\
        .join(Vote, Proposal.id == Vote.proposal_id)\
        .group_by(Proposal.id)\
        .order_by(db.desc('vote_count'))\
        .limit(5).all()
    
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
    
    query = Proposal.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    proposals = query.order_by(Proposal.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False)
    
    return render_template('admin/proposals.html', proposals=proposals, status_filter=status_filter)

@app.route('/admin/users')
@login_required
def admin_users():
    if not current_user.is_admin:
        flash('Acceso denegado. Se requieren permisos de administrador.', 'error')
        return redirect(url_for('dashboard'))
    
    page = request.args.get('page', 1, type=int)
    users = User.query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False)
    
    return render_template('admin/users.html', users=users)

@app.route('/admin/proposal/<int:id>/status', methods=['POST'])
@login_required
def admin_change_proposal_status(id):
    if not current_user.is_admin:
        flash('Acceso denegado. Se requieren permisos de administrador.', 'error')
        return redirect(url_for('dashboard'))
    
    proposal = Proposal.query.get_or_404(id)
    new_status = request.form.get('status')
    
    if new_status in ['active', 'closed', 'approved', 'rejected']:
        proposal.status = new_status
        db.session.commit()
        flash(f'Estado de la propuesta cambiado a {new_status}', 'success')
    else:
        flash('Estado inválido', 'error')
    
    return redirect(url_for('admin_proposals'))

@app.route('/admin/user/<int:id>/toggle_admin', methods=['POST'])
@login_required
def admin_toggle_user_admin(id):
    if not current_user.is_admin:
        flash('Acceso denegado. Se requieren permisos de administrador.', 'error')
        return redirect(url_for('dashboard'))
    
    user = User.query.get_or_404(id)
    
    # No permitir que un admin se quite sus propios permisos
    if user.id == current_user.id:
        flash('No puedes modificar tus propios permisos de administrador', 'error')
        return redirect(url_for('admin_users'))
    
    user.is_admin = not user.is_admin
    db.session.commit()
    
    status = 'administrador' if user.is_admin else 'usuario regular'
    flash(f'{user.full_name} ahora es {status}', 'success')
    
    return redirect(url_for('admin_users'))

# Función para inicializar datos de ejemplo
def init_db():
    with app.app_context():
        db.create_all()
        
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
            print("Categorías creadas exitosamente")

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
