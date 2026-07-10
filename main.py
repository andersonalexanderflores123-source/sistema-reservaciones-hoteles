import random
from faker import Faker
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import psycopg2 # Para CockroachDB

fake = Faker(['es_ES']) # Generador de datos en español

# 1. Configuración de Credenciales
# ---- Qdrant Cloud ----
QDRANT_URL = "https://53ad5196-97aa-46ba-b9ff-9f9a76d8e5d8.australia-southeast1-0.gcp.cloud.qdrant.io"
QDRANT_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIiwic3ViamVjdCI6ImFwaS1rZXk6YTY4NjMwNGQtNzRlNy00MGZkLTg1ZjktOWYxZjIwMTY0ODlkIn0.8jx90IO-4tLpLlqrX3YSWJBJu-WAl-kGRJhs-RdO7bQ"

# ---- CockroachDB ----
# Reemplaza con la cadena de conexión que te da el panel de CockroachDB
COCKROACH_CONN_STRING = "postgresql://usuario:password@cluster-name.gcp-us-central1.cockroachlabs.cloud:26257/defaultdb?sslmode=verify-full"

# 2. Inicializar Clientes
qdrant_client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
# conn = psycopg2.connect(COCKROACH_CONN_STRING) # Descomentar cuando tengas tu url de Cockroach

# Asegurar que la colección de hoteles existe en Qdrant (usaremos vectores de tamaño 4 para el ejemplo)
COLECCION_HOTELES = "reservaciones_hoteles"
if not qdrant_client.collection_exists(COLECCION_HOTELES):
    qdrant_client.create_collection(
        collection_name=COLECCION_HOTELES,
        vectors_config=VectorParams(size=4, distance=Distance.COSINE)
    )

print("Generando 1000 reservaciones...")

puntos_qdrant = []
datos_cockroach = []

for i in range(1, 1001):
    # --- Datos para CockroachDB (Relacional) ---
    id_reservacion = i
    nombre_cliente = fake.name()
    hotel = f"Hotel {fake.city()} Resort"
    fecha_ingreso = fake.date_between(start_date='today', end_date='+30d')
    noches = random.randint(1, 7)
    precio_total = round(random.uniform(50, 300) * noches, 2)
    
    datos_cockroach.append((id_reservacion, nombre_cliente, hotel, fecha_ingreso, noches, precio_total))
    
    # --- Datos para Qdrant Cloud (Vectorial/No relacional) ---
    # Nota: En un entorno real, este vector saldría de pasar el texto por un modelo de Embeddings (como OpenAI o HuggingFace)
    vector_preferencias = [random.uniform(-1, 1) for _ in range(4)] 
    
    payload_reserva = {
        "id_relacional": id_reservacion,
        "hotel": hotel,
        "review_predictiva": f"El cliente prefiere habitaciones con vista al {random.choice(['mar', 'bosque', 'piscina'])} y desayuno incluido."
    }
    
    puntos_qdrant.append(
        PointStruct(id=id_reservacion, vector=vector_preferencias, payload=payload_reserva)
    )

# 3. Subir los datos en lotes a Qdrant Cloud
print("Subiendo vectores a Qdrant Cloud...")
qdrant_client.upload_points(collection_name=COLECCION_HOTELES, points=puntos_qdrant)
print(" -> ¡1000 Vectores guardados en Qdrant!")

# 4. Insertar datos en CockroachDB (Ejemplo estructurado)
print("Subiendo datos estructurados a CockroachDB...")
# cursor = conn.cursor()
# query = "INSERT INTO reservaciones (id, cliente, hotel, fecha, noches, total) VALUES (%s, %s, %s, %s, %s, %s);"
# cursor.executemany(query, datos_cockroach)
# conn.commit()
print(" -> ¡1000 Registros listos para insertar en CockroachDB!")

print("\n¡Flujo de simulación completado con éxito! 🚀")