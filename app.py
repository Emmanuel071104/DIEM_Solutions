import os
import re
import uuid
import resend
import requests
from flask import Flask, request, jsonify, render_template, make_response, abort
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError
from datetime import datetime

# Configuracion de la aplicacion Flask
app = Flask(__name__)

# Conexion a PostgreSQL (Render) con respaldo SQLite solo para pruebas locales
db_url = os.environ.get('DATABASE_URL')
if not db_url:
    print("Aviso: DATABASE_URL no definida. Usando SQLite local (local_dev.db) para desarrollo.")
    db_url = "sqlite:///local_dev.db"
else:
    # Fuerza a SQLAlchemy a usar el driver psycopg2 en Render
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql+psycopg2://", 1)
    elif db_url.startswith("postgresql://") and not db_url.startswith("postgresql+psycopg2://"):
        db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)

app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# Modelo ORM
class Prospecto(db.Model):
    __tablename__ = 'prospectos'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    nombre = db.Column(db.String(100), nullable=False)
    correo = db.Column(db.String(120), nullable=False, unique=True)
    empresa = db.Column(db.String(100), nullable=False)
    servicio = db.Column(db.String(120), nullable=True)
    mensaje = db.Column(db.Text, nullable=True)
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    def __repr__(self):
        return f"<Prospecto {self.empresa} {self.nombre}>"


# Inicializacion de tablas
with app.app_context():
    db.create_all()

# CATÁLOGO DE ARQUITECTURAS (PORTAFOLIO DINÁMICO)
PROYECTOS_PORTAFOLIO = {
    "analitica-ejecutiva-ventas-power-bi": {
        "slug": "analitica-ejecutiva-ventas-power-bi",
        "categoria": "Business Intelligence · Power BI",
        "titulo": "Plataforma Integral de Analítica Comercial, Producto y Clientes",
        "subtitulo": "Solución end-to-end en Power BI con modelado dimensional, inteligencia de tiempo en DAX, mapas geográficos y simulador de precios What-If.",
        "resumen_corto": "Consolidación de $24.9M en ingresos y +25,200 órdenes en un modelo relacional con simulación de precios y segmentación de clientes.",
        "imagen_principal": "images1/dashboard_demo_1.1.png",
        "ventana_titulo": "Power BI Desktop · Modelo Dimensional, DAX & What-If",
        "stack": ["Power BI", "Power Query (M)", "DAX Avanzado", "Modelado Dimensional", "Parámetros What-If"],
        "metricas": [
            {"valor": "4 Vistas", "etiqueta": "Ejecutiva, Geográfica, Producto y Clientes"},
            {"valor": "+20 DAX", "etiqueta": "Medidas de inteligencia de tiempo y metas"},
            {"valor": "What-If", "etiqueta": "Simulador dinámico de ajuste de precios"}
        ],
        "reto": "La dirección comercial necesitaba auditar simultáneamente ingresos, margen operativo, tasas de devolución por producto y comportamiento de compra por región y perfil demográfico, sin depender de reportes estáticos en Excel ni cálculos manuales cada cierre de mes.",
        "arquitectura": [
            {
                "titulo": "1. Modelado Relacional Multi-Hecho (Sales & Returns)",
                "detalle": "Diseño de un esquema dimensional limpio que conecta dos tablas transaccionales (Sales Data y Returns Data) con catálogos maestros de Clientes, Productos (Categoría y Subcategoría), Territorios y una tabla Calendario dedicada para inteligencia de tiempo."
            },
            {
                "titulo": "2. Capa Semántica y Tabla Dedicada de Medidas DAX",
                "detalle": "Centralización de más de 20 indicadores calculados (10-day Rolling Revenue, 90-day Rolling Profit, comparativos contra mes anterior y brechas frente a objetivos mensuales) junto con parámetros dinámicos de selección de métricas."
            },
            {
                "titulo": "3. Exploración Ejecutiva, Geográfica y Simulación What-If",
                "detalle": "Navegación entre 4 reportes especializados: resumen ejecutivo de KPIs, mapa interactivo por continentes, análisis unitario de producto con simulador de ajuste de precio y ranking de clientes por nivel socioeconómico y ocupación."
            }
        ],
        "evidencias": [
            {
                "tab": "1. Resumen Ejecutivo",
                "imagen": "images1/dashboard_demo_1.1.png",
                "pie": "Vista ejecutiva principal ($24.9M en ingresos, $10.5M de utilidad, 25.2K órdenes y 2.2% tasa de devolución) con tendencia histórica, cumplimiento de metas mensuales y Top 10 de productos."
            },
            {
                "tab": "2. Mapa Geográfico",
                "imagen": "images1/dashboard_demo_1.2.png",
                "pie": "Distribución geoespacial interactiva de demanda y volumen comercial segmentada por regiones globales (Norteamérica, Europa y Pacífico)."
            },
            {
                "tab": "3. Producto & What-If",
                "imagen": "images1/dashboard_demo_1.3.png",
                "pie": "Análisis granular por SKU con tacómetros de cumplimiento mensual, selector dinámico de métricas y parámetro What-If para simular impacto por ajuste de precios."
            },
            {
                "tab": "4. Analítica de Clientes",
                "imagen": "images1/dashboard_demo_1.4.png",
                "pie": "Segmentación de 17.4K clientes únicos por nivel de ingresos y ocupación, ranking Top 100 por facturación y narrativas automáticas de hallazgos."
            },
            {
                "tab": "5. Modelo de Datos",
                "imagen": "images1/dashboard_demo_1.5.png",
                "pie": "Arquitectura relacional en Power BI: tablas de hechos (Sales Data y Returns Data) vinculadas 1 a muchos con dimensiones maestras y tablas de parámetros."
            },
            {
                "tab": "6. Medidas DAX",
                "imagen": "images1/dashboard_demo_1.6.png",
                "pie": "Tabla dedicada de medidas DAX organizadas para cálculos acumulados (Rolling Revenue/Profit), comparativos intermensuales y tasas de devolución."
            }
        ],
        "entregables": [
            "Modelo dimensional multi-hecho documentado y optimizado para alto rendimiento.",
            "Tabla dedicada con más de 20 medidas DAX de rentabilidad, rolling windows y metas.",
            "Cuatro vistas interactivas con navegación lateral y simulador de escenarios What-If."
        ]
    },
    "control-logistico-supply-chain-power-bi": {
        "slug": "control-logistico-supply-chain-power-bi",
        "categoria": "Business Intelligence · Power Bi",
        "titulo": "Control de Cumplimiento Logístico, Cadena de Suministro y Rentabilidad",
        "subtitulo": "Sistema de inteligencia operativa en Power BI para auditar entregas a tiempo (OTIF), tiempos de envío por modalidad y margen real por categoría.",
        "resumen_corto": "Monitoreo de $56.83M en ventas y 15.54K órdenes bajo un Esquema Estrella que detecta retrasos regionales y categorías con margen negativo.",
        "imagen_principal": "images1/dashboard_demo_2.1.png",
        "ventana_titulo": "Power BI · Supply Chain, Fulfillment & Star Schema",
        "stack": ["Power BI", "Star Schema", "DAX", "Power Query (M)", "Supply Chain Analytics"],
        "metricas": [
            {"valor": "15.54K", "etiqueta": "Órdenes auditadas por estado de entrega"},
            {"valor": "8 Días", "etiqueta": "Tiempo promedio de envío monitoreado"},
            {"valor": "Star Schema", "etiqueta": "Fact_OrderItems + 4 dimensiones"}
        ],
        "reto": "La operación enfrentaba una tasa de entrega a tiempo del 42.26% y cerca de 9,000 órdenes con retraso sin visibilidad clara de qué regiones geográficas, modalidades de envío o estatus de pedido concentraban los cuellos de botella ni qué líneas de producto operaban con margen negativo.",
        "arquitectura": [
            {
                "titulo": "1. Diseño en Esquema Estrella",
                "detalle": "Normalización del dataset transaccional en una tabla central de hechos vinculada mediante relaciones 1 a muchos con cuatro dimensiones."
            },
            {
                "titulo": "2. Lógica de Cumplimiento y Tabla Dedicada de Medidas",
                "detalle": "Creación de reglas de clasificación para auditar el Estado de Entrega y centralización de indicadores DAX: Ganancia neta ($5.97M), Margen de beneficio % (10.51%), Tasa de entrega a tiempo %, Órdenes retrasadas y Tiempo promedio de envío en días."
            },
            {
                "titulo": "3. Tres Vistas Especializadas de Decisión",
                "detalle": "Navegación intuitiva entre el Resumen Ejecutivo (tendencia mensual y mapa global), el Panel de Desempeño Logístico (retrasos por región y tiempos por clase de envío) y el Análisis de Rentabilidad (Top 10 categorías y matriz de dispersión ventas vs. margen)."
            }
        ],
        "evidencias": [
            {
                "tab": "1. Resumen Ejecutivo",
                "imagen": "images1/dashboard_demo_2.1.png",
                "pie": "Panorama general ($56.83M en ventas, $5.97M ganancia neta, 10.51% margen y 42.26% entregas a tiempo) con evolución mensual, desglose de 15.54K órdenes por estado de entrega y mapa global."
            },
            {
                "tab": "2. Logística y Retrasos",
                "imagen": "images1/dashboard_demo_2.2.png",
                "pie": "Diagnóstico operativo: ranking de órdenes retrasadas por región (Central America y Western Europe a la cabeza), tiempos promedio por clase de envío y matriz por estatus del pedido."
            },
            {
                "tab": "3. Rentabilidad y Categorías",
                "imagen": "images1/dashboard_demo_2.3.png",
                "pie": "Top 10 categorías por volumen de ventas, ganancia neta por segmento (Consumer, Corporate, Home Office) y gráfico de dispersión para detectar categorías con margen negativo."
            },
            {
                "tab": "4. Esquema Estrella",
                "imagen": "images1/dashboard_demo_2.5.png",
                "pie": "Modelo dimensional en Power BI: tabla central Fact_OrderItems conectada 1 a muchos con OrderLocation, Product, Customer y Calendar."
            },
            {
                "tab": "5. Tabla de Medidas",
                "imagen": "images1/dashboard_demo_2.4.png",
                "pie": "Estructura limpia del modelo de datos con la tabla dedicada _Medidas para indicadores financieros y logísticos en DAX."
            }
        ],
        "entregables": [
            "Esquema Estrella normalizado de alta velocidad.",
            "Auditoría automatizada de tiempos de envío, retrasos regionales y cumplimiento SLA.",
            "Matriz de rentabilidad por categoría y segmento para detección de fugas de margen."
        ]
    },
    "orquestacion-ordenes-b2b-sap-cpi": {
        "slug": "orquestacion-ordenes-b2b-sap-cpi",
        "categoria": "Integración Empresarial · SAP CPI",
        "titulo": "Orquestación de Órdenes B2B con Validación XPath y Tolerancia a Fallos",
        "subtitulo": "Servicio de integración en la nube que recibe pedidos externos vía HTTPS, valida su integridad estructural en tiempo real y gestiona excepciones sin pérdida de datos.",
        "resumen_corto": "iFlow en SAP Integration Suite con enrutamiento XPath, cola de recuperación en Data Store y alertas automáticas por correo ante pedidos incompletos.",
        "imagen_principal": "images1/datastore.png",
        "ventana_titulo": "SAP Integration Suite (CPI) · iFlow, XPath & Data Store",
        "stack": ["SAP Integration Suite", "SAP CPI", "XPath Routing", "SAP Data Store", "XML / HTTPS"],
        "metricas": [
            {"valor": "0 Órdenes", "etiqueta": "Perdidas ante fallos de origen"},
            {"valor": "XPath", "etiqueta": "Validación estructural en tiempo real"},
            {"valor": "200 OK", "etiqueta": "Respuesta síncrona y alertas SMTP"}
        ],
        "reto": "Al recibir órdenes de compra desde portales externos o sistemas comerciales hacia el ERP, los payloads incompletos (como pedidos sin dirección de envío o datos fiscales críticos) provocaban rechazos silenciosos, reprocesos manuales y pérdida de trazabilidad operativa.",
        "arquitectura": [
            {
                "titulo": "1. Recepción Segura vía Adaptador HTTPS",
                "detalle": "Exposición de un endpoint REST/HTTPS en SAP Cloud Integration que recibe la estructura XML de la orden de compra (NumeroPedido, Cliente, DireccionEnvio y Total) y responde de forma síncrona al sistema emisor."
            },
            {
                "titulo": "2. Validación y Enrutamiento Condicional (Content Router)",
                "detalle": "Evaluación mediante expresiones XPath que inspeccionan en milisegundos si los nodos críticos contienen información válida antes de autorizar el procesamiento."
            },
            {
                "titulo": "3. Persistencia en SAP Data Store y Alertas Automáticas",
                "detalle": "Cuando la orden está completa (ej. Orden 405), se procesa y dispara una confirmación XML estructurada. Si llega con un campo obligatorio vacío (ej. Orden 210 sin DireccionEnvio), el iFlow la resguarda en el almacén persistente 'Pedidos_No_Procesados' en estado Waiting y envía una alerta inmediata para revisión."
            }
        ],
        "evidencias": [
            {
                "tab": "1. Request Orden Válida",
                "imagen": "images1/postman_orden_correcta.png",
                "pie": "Prueba HTTPS POST con payload XML completo (Orden 405 · Acme Corp · $50,000) y respuesta síncrona 200 OK confirmando el procesamiento."
            },
            {
                "tab": "2. Notificación XML",
                "imagen": "images1/gmail orden correcta.png",
                "pie": "Salida automatizada del camino exitoso: notificación por correo con la estructura XML procesada de la orden 405."
            },
            {
                "tab": "3. Request Orden Incompleta",
                "imagen": "images1/postman_orden_error.png",
                "pie": "Prueba de tolerancia a fallos: envío de la Orden 210 (Tech Global) con el nodo <DireccionEnvio> vacío; el iFlow detecta la anomalía al instante."
            },
            {
                "tab": "4. SAP Data Store (Cola)",
                "imagen": "images1/datastore.png",
                "pie": "Almacenamiento persistente 'Pedidos_No_Procesados' en SAP CPI reteniendo la Orden 210 en estado Waiting para evitar pérdida de transacciones."
            },
            {
                "tab": "5. Alerta de Excepción",
                "imagen": "images1/gmail orden error.png",
                "pie": "Enrutamiento por excepción (XPath) que dispara una alerta automática indicando el ID de orden afectado (210) para su atención inmediata."
            }
        ],
        "entregables": [
            "Integration Flow (iFlow) productivo en SAP Integration Suite con manejo de excepciones.",
            "Reglas de validación XPath y almacenamiento persistente en SAP Data Store.",
            "Esquema de notificaciones automáticas para auditoría de órdenes exitosas y fallidas."
        ]
    }
}

# RUTAS DE VISTAS
@app.route('/')
def inicio():
    proyectos_destacados = [
        PROYECTOS_PORTAFOLIO["analitica-ejecutiva-ventas-power-bi"],
        PROYECTOS_PORTAFOLIO["orquestacion-ordenes-b2b-sap-cpi"],
    ]
    return render_template('index.html', proyectos_destacados=proyectos_destacados)

@app.route('/servicios')
def servicios():
    return render_template('servicios.html')

@app.route('/portafolio')
def portafolio():
    return render_template('portafolio.html', proyectos=PROYECTOS_PORTAFOLIO)

@app.route('/portafolio/<slug>')
def proyecto_detalle(slug):
    proyecto = PROYECTOS_PORTAFOLIO.get(slug)
    if not proyecto:
        abort(404)
    otros_proyectos = [p for k, p in PROYECTOS_PORTAFOLIO.items() if k != slug]
    return render_template(
        'proyecto_detalle.html',
        proyecto=proyecto,
        otros_proyectos=otros_proyectos
    )

@app.route('/nosotros')
def nosotros():
    return render_template('nosotros.html')

@app.route('/contacto')
def contacto():
    return render_template('contacto.html')

@app.route('/privacidad')
def privacidad():
    return render_template('privacidad.html')

# SEO: SITEMAP DINAMICO
@app.route('/sitemap.xml')
def sitemap():
    hoy = datetime.now().date().isoformat()
    pages = [
        {"loc": "/", "lastmod": hoy},
        {"loc": "/servicios", "lastmod": hoy},
        {"loc": "/portafolio", "lastmod": hoy},
        {"loc": "/nosotros", "lastmod": hoy},
        {"loc": "/contacto", "lastmod": hoy},
        {"loc": "/privacidad", "lastmod": hoy},
    ]

    for slug in PROYECTOS_PORTAFOLIO.keys():
        pages.append({"loc": f"/portafolio/{slug}", "lastmod": hoy})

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

# API de contacto y diagnostico
@app.route('/api/contacto', methods=['POST'])
def recibir_contacto():
    # 1. TRAMPA HONEYPOT
    trampa = request.form.get('website_url', '').strip()
    if trampa:
        return jsonify({"mensaje": "Datos guardados correctamente", "empresa": "Bot atrapado"}), 200

    # Validacion reCAPTCHA v3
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
    # Fin de validacion reCAPTCHA v3 

    # Captura y limpieza basica
    nombre = request.form.get('nombre', '').strip()
    correo = request.form.get('correo', '').strip().lower()
    empresa = request.form.get('empresa', '').strip()

    # Campos opcionales del formulario ampliado (/contacto)
    servicio = request.form.get('servicio', '').strip()
    mensaje_usuario = request.form.get('mensaje', '').strip()

    # Validacion de campos obligatorios
    if not nombre or not correo or not empresa:
        return jsonify({"error": "Todos los campos son obligatorios."}), 400

    # Prevencion de inyeccion de datos masivos
    if len(nombre) < 2 or len(nombre) > 100:
        return jsonify({"error": "El nombre debe tener entre 2 y 100 caracteres."}), 400
    if len(empresa) < 2 or len(empresa) > 100:
        return jsonify({"error": "El nombre de la empresa no es valido."}), 400
    if len(servicio) > 120:
        return jsonify({"error": "El área de interés no es válida."}), 400
    if len(mensaje_usuario) > 1500:
        return jsonify({"error": "El mensaje excede el límite de 1500 caracteres."}), 400

    # Validacion corporativa de correo (Regex)
    patron_correo = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    if not re.match(patron_correo, correo):
        return jsonify({"error": "Por favor, ingresa un correo electronico valido."}), 400

    # 2. Bloqueo de correos temporales(Filtro de calidad)
    dominios_basura = ['10minutemail.com', 'guerrillamail.com', 'mailinator.com', 'tempmail.com', 'yopmail.com']
    dominio_correo = correo.split('@')[-1]
    if dominio_correo in dominios_basura:
        return jsonify({"error": "Por favor, utiliza un correo corporativo o personal válido."}), 400

    # Verificacion de existencia previa en el backend
    prospecto_existente = Prospecto.query.filter_by(correo=correo).first()
    if prospecto_existente:
        return jsonify({"error": "Este correo ya se encuentra registrado"}), 409

    # Guardado transaccional en Base de Datos
    try:
        nuevo_prospecto = Prospecto(
            nombre=nombre,
            correo=correo,
            empresa=empresa,
            servicio=servicio or None,
            mensaje=mensaje_usuario or None
        )
        db.session.add(nuevo_prospecto)
        db.session.commit()

        # Notificacion via API (Resend)
        resend.api_key = os.environ.get('RESEND_API_KEY')
        correo_destino = os.environ.get('DIEM_CORREO')
        correo_sender = os.environ.get('DIEM_CONTACTO')

        if resend.api_key and correo_destino and correo_sender:
            origen_formulario = "Formulario de Contacto (/contacto)" if servicio else "Formulario Rápido (Inicio)"
            detalle_extra = f"\n-Origen: {origen_formulario}"
            if servicio:
                detalle_extra += f"\n-Área de interés: {servicio}"
            if mensaje_usuario:
                detalle_extra += f"\n-Sistemas / Reto operativo: {mensaje_usuario}"

            cuerpo_mensaje = f"""¡Excelente noticia! Un nuevo cliente potencial ha dejado sus datos en el sitio web.

Datos del contacto:
-Nombre: {nombre}
-Empresa: {empresa}
-Correo: {correo}{detalle_extra}

Es momento de cerrar la venta. ¡Contáctalo lo antes posible!"""

            try:
                resend.Emails.send({
                    "from": correo_sender,
                    "to": [correo_destino],
                    "subject": f"Nuevo Prospecto: {empresa}",
                    "text": cuerpo_mensaje
                })
            except Exception as api_error:
                print(f"Error interno API Resend: {api_error}")
        else:
            print("Advertencia: Faltan variables de entorno de correo (RESEND_API_KEY, DIEM_CORREO o DIEM_CONTACTO)")

        return jsonify({"mensaje": "Datos guardados correctamente", "empresa": empresa}), 200

    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Este correo ya se encuentra registrado."}), 409

    except Exception as e:
        db.session.rollback()
        print(f"Falla critica en transaccion de base de datos: {e}")
        return jsonify({"error": "Ocurrio un error interno al procesar tu solicitud."}), 500


if __name__ == '__main__':
    app.run(debug=True)