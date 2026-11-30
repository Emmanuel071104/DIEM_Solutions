import os
import re
import uuid
import resend
import requests
from flask import Flask, request, jsonify, render_template
from flask import make_response
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError
from datetime import datetime

# Configuracion de render
app = Flask(__name__)

# Conexion estricta a PostgreSQL (Render)
db_url = os.environ.get('DATABASE_URL')
if not db_url:
    raise ValueError("Error. No se encontro la variable DATABASE_URL en el entorno.")

# Fuerza a SQLAlchemy a usar el driver psycopg2
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+psycopg2://", 1)
elif db_url.startswith("postgresql://") and not db_url.startswith("postgresql+psycopg2://"):
    db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)

app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modelo ORM (Tabla de la base de datos)
class Prospecto(db.Model):
    __tablename__ = 'prospectos'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    nombre = db.Column(db.String(100), nullable=False)
    correo = db.Column(db.String(120), nullable=False, unique=True)
    empresa = db.Column(db.String(100), nullable=False)
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    def __repr__(self):
        return f"<Prospecto {self.empresa} {self.nombre}>"

# Inicializacion automatica en render
with app.app_context():
    db.create_all()

# Rutas de la aplicacion
@app.route('/')
def inicio():
    return render_template('index.html')

@app.route('/sitemap.xml')
def sitemap():
    # Lista de tus rutas públicas
    pages = [
        {"loc": "/", "lastmod": datetime.now().date().isoformat()}
    ]
    
    base_url = request.url_root.rstrip('/')
    
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    
    for page in pages:
        xml += '  <url>\n'
        xml += f'    <loc>{base_url}{page["loc"]}</loc>\n'
        xml += f'    <lastmod>{page["lastmod"]}</lastmod>\n'
        xml += '  </url>\n'
        
    xml += '</urlset>'
    
    response = make_response(xml)
    response.headers["Content-Type"] = "application/xml"
    return response

@app.route('/api/contacto', methods=['POST'])
def recibir_contacto():
    # 1. TRAMPA HONEYPOT
    trampa = request.form.get('website_url', '').strip()
    if trampa:
        return jsonify({"mensaje": "Datos guardados correctamente", "empresa": "Bot atrapado"}), 200

    # --- reCAPTCHA ---
    recaptcha_token = request.form.get('recaptcha_token')
    if not recaptcha_token:
        return jsonify({"error": "Falta el token de seguridad."}), 400

    secret_key = os.environ.get('RECAPTCHA_SECRET_KEY')
    if not secret_key:
        print("Advertencia: No se encontro la variable RECAPTCHA_SECRET_KEY")
    else:
        verify_url = "https://www.google.com/recaptcha/api/siteverify"
        payload = {
            "secret": secret_key,
            "response": recaptcha_token
        }
        
        try:
            verify_response = requests.post(verify_url, data=payload).json()
            if not verify_response.get("success") or verify_response.get("score", 0) < 0.5:
                return jsonify({"error": "Tráfico sospechoso detectado. Envío bloqueado."}), 403
        except Exception as e:
            print(f"Error al conectar con reCAPTCHA: {e}")
            return jsonify({"error": "Error interno al validar la seguridad."}), 500
    # --- FIN VALIDACIÓN reCAPTCHA v3 ---

    # Captura y limpieza basica
    nombre = request.form.get('nombre', '').strip()
    correo = request.form.get('correo', '').strip().lower()
    empresa = request.form.get('empresa', '').strip()

    # Validacion de campos vacios
    if not nombre or not correo or not empresa:
        return jsonify({"error": "Todos los campos son obligatorios."}), 400

    # Prevencion de inyeccion de datos masivos
    if len(nombre) < 2 or len(nombre) > 100:
        return jsonify({"error": "El nombre debe tener entre 2 y 100 caracteres."}), 400
    if len(empresa) < 2 or len (empresa) > 100:
        return jsonify({"error": "El nombre de la empresa no es valido"}), 400

    # Validacion corporativa de correo (Regex)
    patron_correo = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    if not re.match(patron_correo, correo):
        return jsonify({"error": "Por favor, ingresa un correo electronico valido."}), 400

    # 2. BLOQUEO DE CORREOS TEMPORALES (Filtro de calidad)
    dominios_basura = ['10minutemail.com', 'guerrillamail.com', 'mailinator.com', 'tempmail.com', 'yopmail.com']
    dominio_correo = correo.split('@')[-1]
    if dominio_correo in dominios_basura:
        return jsonify({"error": "Por favor, utiliza un correo corporativo o personal válido."}), 400

    # Verificacion de existencia previa en el backend
    prospecto_existente = Prospecto.query.filter_by(correo=correo).first()
    if prospecto_existente:
        return jsonify({"error": "Este correo ya se encuentra registrado"}), 409

    # Guardado transaccional en PostgreSQL
    try:
        nuevo_prospecto = Prospecto(
            nombre=nombre,
            correo=correo,
            empresa=empresa
        )
        db.session.add(nuevo_prospecto)
        db.session.commit()

        # Notificacion via API (Resend)
        resend.api_key = os.environ.get('RESEND_API_KEY')
        correo_destino = "diemsolutionsmx@gmail.com"

        if resend.api_key:
            cuerpo_mensaje = f"""
            ¡Excelente noticia! Un nuevo cliente potencial ha dejado sus datos en la Landing Page.
            
            Datos del contacto:
            -Nombre: {nombre}
            -Empresa: {empresa}
            -Correo: {correo}
            
            Es momento de cerrar la venta. ¡Contáctalo lo antes posible!"""

            try:
                resend.Emails.send({
                    "from": "contacto@diemsolutions.me",
                    "to": [correo_destino],
                    "subject": f"Nuevo Prospecto: {empresa}",
                    "text": cuerpo_mensaje
                })
            except Exception as api_error:
                print(f"Error interno API Resend: {api_error}")
        else:
            print("Advertencia: No se encontro la variable RESEND_API_KEY")
        
        return jsonify({"mensaje" : "Datos guardados correctamente", "empresa": empresa}), 200

    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Este correo ya se encuentra registrado."}), 409

    except Exception as e:
        db.session.rollback()
        print(f"Falla critica en transaccion PostgreSQL: {e}")
        return jsonify({"error": "Ocurrio un error interno al procesar tu solicitud."}), 500

if __name__ == '__main__':
    app.run(debug=False)
