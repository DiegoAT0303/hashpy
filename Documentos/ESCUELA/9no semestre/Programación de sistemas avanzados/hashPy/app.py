import os
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import bcrypt
import jwt
from datetime import datetime, timedelta

app = Flask(__name__)

# Configuración de la base de datos SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# bandit:baseline
app.config['SECRET_KEY'] = 'clave_secreta_super_segura'  # Cambia esto
db = SQLAlchemy(app)


# Modelo de usuario
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)


# Función para hashear una contraseña
def hash_password(password: str) -> str:
    """
    Hashea la contraseña usando bcrypt.
    Parámetros:
        password (str): La contraseña en texto plano.
    Retorna:
        str: La contraseña hasheada.
    """
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


# Función para verificar una contraseña
def verify_password(password: str, hashed: str) -> bool:
    """
    Verifica una contraseña usando bcrypt.
    Parámetros:
        password (str): Contraseña en texto plano.
        hashed (str): Contraseña hasheada desde la base de datos.
    Retorna:
        bool: True si coincide, False si no.
    """
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


# Función para generar un token JWT
def generate_token(user_id: int) -> str:
    """
    Genera un token JWT.
    Parámetros:
        user_id (int): El ID del usuario.
    Retorna:
        str: El token JWT.
    """
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(hours=1)  # El token expira en 1h
    }
    return jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')


@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    if not username or not password:
        return jsonify({'error': 'Faltan datos'}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'El usuario ya existe'}), 409

    # Hashear la contraseña
    hashed_password = hash_password(password)
    user = User(username=username, password=hashed_password)
    db.session.add(user)
    db.session.commit()
    return jsonify({'mensaje': 'Usuario registrado exitosamente'}), 201


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'error': 'Usuario no encontrado'}), 404

    # Verificar la contraseña
    if not verify_password(password, user.password):
        return jsonify({'error': 'Contraseña incorrecta'}), 401

    # Generar y devolver el token JWT
    token = generate_token(user.id)
    return jsonify({'token': token})


if __name__ == '__main__':
    # Crea la base de datos si no existe
    if not os.path.exists('users.db'):
        with app.app_context():
            db.create_all()
    # bandit:baseline
    app.run(debug=True)  # 'debug=True' será detectado por bandit

