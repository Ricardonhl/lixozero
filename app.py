import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from datetime import datetime

app = Flask(__name__)

# --- CONFIGURAÇÕES ---
app.config['SECRET_KEY'] = 'chave-segura-unitins'

# CONEXÃO MYSQL: Ajustado com a senha padrão e apontando para a tabela 'lixozero'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:sql@2121@127.0.0.1/lixozero'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

UPLOAD_FOLDER = os.path.join('static', 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

db = SQLAlchemy(app)

# --- LOGIN ---
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class UsuarioAdmin(UserMixin):
    id = 1
    username = "unitins"

@login_manager.user_loader
def load_user(user_id):
    return UsuarioAdmin()

# --- MODELO (Refletindo exatamente a tabela do MySQL Workbench) ---
class Denuncia(db.Model):
    _tablename_ = 'denuncias'  # Correção dos underscores e nome no plural
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    usuario_id = db.Column(db.Integer, nullable=False, default=1) # Chave estrangeira simulada do usuário logado
    latitude = db.Column(db.Numeric(10, 8), nullable=False)       # Mapeado conforme o banco físico
    longitude = db.Column(db.Numeric(11, 8), nullable=False)     # Mapeado conforme o banco físico
    descricao = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='Pendente')
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)

# --- ROTAS ---

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/denunciar')
def denunciar():
    return render_template('denunciar.html')

@app.route('/enviar_denuncia', methods=['POST'])
def enviar_denuncia():
    # Coleta as coordenadas vindas do formulário/mapa
    lat_form = request.form.get('latitude')
    long_form = request.form.get('longitude')
    desc_form = request.form.get('descricao')
    
    # Validação simples
    if not lat_form or not long_form or not desc_form:
        flash('Por favor, preencha a localização e a descrição!', 'danger')
        return redirect(url_for('denunciar'))

    # Salva uma nova instância do modelo Denuncia apontando para as colunas corrigidas
    nova_denuncia = Denuncia(
        usuario_id=1, # Vinculando ao usuário padrão
        latitude=float(lat_form), 
        longitude=float(long_form), 
        descricao=desc_form
    )
    
    db.session.add(nova_denuncia)
    db.session.commit()
    
    flash('Denúncia registrada no MySQL com sucesso!', 'success')
    return redirect(url_for('home'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form['username'] == 'unitins' and request.form['password'] == '12345':
            login_user(UsuarioAdmin())
            return redirect(url_for('admin'))
    return render_template('login.html')

@app.route('/admin')
@login_required
def admin():
    # Envelopando a busca para dar o contexto que o Flask-SQLAlchemy precisa
    with app.app_context():
        lista = Denuncia.query.all()
    return render_template('admin.html', denuncias=lista)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)