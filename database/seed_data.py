"""
Generador de datos de prueba realistas para el dashboard de ventas.
Ejecutar: python database/seed_data.py
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
import random
from pathlib import Path
from datetime import datetime, timedelta
from faker import Faker

fake = Faker('es_MX')
random.seed(42)

DB_PATH = Path("data/sales.db")
SCHEMA_PATH = Path("database/schema.sql")

# ─── Datos maestros ───────────────────────────────────────────────────────────

SUCURSALES = [
    ("Sucursal Norte",     "Monterrey",       "Norte",   "Carlos Mendoza"),
    ("Sucursal Sur",       "Guadalajara",     "Occidente", "Ana López"),
    ("Sucursal Centro",    "Ciudad de México", "Centro",  "Roberto García"),
    ("Sucursal Oriente",   "Puebla",          "Centro",  "María Torres"),
    ("Sucursal Occidente", "León",            "Occidente", "Jorge Ramírez"),
    ("Sucursal Bajío",     "Querétaro",       "Centro",  "Sofía Herrera"),
]

CATEGORIAS = [
    ("Electrónica",    "Dispositivos y accesorios electrónicos"),
    ("Ropa y Moda",    "Prendas de vestir y accesorios de moda"),
    ("Hogar",          "Productos para el hogar y decoración"),
    ("Deportes",       "Equipos y ropa deportiva"),
    ("Alimentos",      "Productos alimenticios y bebidas"),
    ("Tecnología",     "Software, hardware y servicios tech"),
]

PRODUCTOS_POR_CATEGORIA = {
    "Electrónica": [
        ("Smartphone Samsung Galaxy", 8999, 5500),
        ("Auriculares Bluetooth Sony", 1299, 700),
        ("Tablet iPad Air", 14999, 9500),
        ("Smart TV 55\" LG", 12500, 7800),
        ("Cámara Canon EOS", 22000, 14000),
        ("Laptop Dell Inspiron", 19999, 13000),
    ],
    "Ropa y Moda": [
        ("Playera Nike Dri-FIT", 599, 280),
        ("Jeans Levi's 501", 1299, 650),
        ("Tenis Adidas Ultraboost", 2899, 1500),
        ("Chamarra Columbia", 3499, 1800),
        ("Vestido Zara Casual", 899, 400),
    ],
    "Hogar": [
        ("Juego de Sábanas Premium", 799, 350),
        ("Cafetera Nespresso", 3999, 2100),
        ("Licuadora Oster Pro", 1499, 750),
        ("Aspiradora Dyson", 8999, 5500),
        ("Set de Cuchillos Zwilling", 2599, 1300),
    ],
    "Deportes": [
        ("Bicicleta de Montaña Trek", 15000, 9000),
        ("Pesas Ajustables 20kg", 3499, 1700),
        ("Colchoneta Yoga Premium", 599, 250),
        ("Cuerda para Saltar Pro", 399, 150),
        ("Guantes de Box Everlast", 899, 420),
    ],
    "Alimentos": [
        ("Proteína Whey Gold Standard", 1299, 600),
        ("Set de Especias Gourmet", 449, 180),
        ("Café de Especialidad 500g", 399, 150),
        ("Aceite de Oliva Extra Virgen", 299, 120),
        ("Té Verde Premium 100g", 249, 90),
    ],
    "Tecnología": [
        ("Software Office 365 (anual)", 2499, 1200),
        ("Disco Duro Externo 2TB", 1799, 900),
        ("Mouse Inalámbrico Logitech", 699, 320),
        ("Teclado Mecánico Corsair", 2199, 1100),
        ("Webcam 4K Logitech", 3499, 1800),
    ],
}


def create_database():
    """Crea la base de datos y aplica el esquema."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    if DB_PATH.exists():
        DB_PATH.unlink()
        print("🗑️  Base de datos anterior eliminada")
    
    conn = sqlite3.connect(DB_PATH)
    
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        schema = f.read()
    
    conn.executescript(schema)
    conn.commit()
    print("✅ Esquema creado correctamente")
    return conn


def seed_sucursales(conn):
    """Inserta sucursales."""
    fecha_base = datetime(2020, 1, 1)
    for i, (nombre, ciudad, region, gerente) in enumerate(SUCURSALES):
        fecha = fecha_base + timedelta(days=i * 90)
        conn.execute(
            "INSERT INTO sucursales (nombre, ciudad, region, gerente, fecha_apertura) VALUES (?,?,?,?,?)",
            (nombre, ciudad, region, gerente, fecha.strftime('%Y-%m-%d'))
        )
    conn.commit()
    print(f"✅ {len(SUCURSALES)} sucursales insertadas")


def seed_categorias_y_productos(conn):
    """Inserta categorías y productos."""
    cat_ids = {}
    for nombre, desc in CATEGORIAS:
        cursor = conn.execute(
            "INSERT INTO categorias (nombre, descripcion) VALUES (?,?)", (nombre, desc)
        )
        cat_ids[nombre] = cursor.lastrowid
    
    total_productos = 0
    for cat_nombre, productos in PRODUCTOS_POR_CATEGORIA.items():
        cat_id = cat_ids[cat_nombre]
        for prod_nombre, precio, costo in productos:
            stock = random.randint(10, 200)
            conn.execute(
                "INSERT INTO productos (nombre, categoria_id, precio_unitario, costo_unitario, stock_actual) VALUES (?,?,?,?,?)",
                (prod_nombre, cat_id, precio, costo, stock)
            )
            total_productos += 1
    
    conn.commit()
    print(f"✅ {len(CATEGORIAS)} categorías y {total_productos} productos insertados")


def seed_vendedores(conn):
    """Inserta vendedores por sucursal."""
    sucursal_ids = [r[0] for r in conn.execute("SELECT id FROM sucursales").fetchall()]
    total = 0
    for suc_id in sucursal_ids:
        num_vendedores = random.randint(4, 8)
        for _ in range(num_vendedores):
            fecha_ingreso = fake.date_between(start_date='-3y', end_date='-6m')
            conn.execute(
                "INSERT INTO vendedores (nombre, apellido, sucursal_id, email, fecha_ingreso) VALUES (?,?,?,?,?)",
                (fake.first_name(), fake.last_name(), suc_id,
                fake.email(), fecha_ingreso.strftime('%Y-%m-%d'))
            )
            total += 1
    conn.commit()
    print(f"✅ {total} vendedores insertados")


def seed_clientes(conn, n=500):
    """Inserta clientes."""
    ciudades = ["Ciudad de México", "Guadalajara", "Monterrey", "Puebla",
                "Querétaro", "León", "Mérida", "Tijuana", "Cancún", "Toluca"]
    for _ in range(n):
        fecha_reg = fake.date_between(start_date='-3y', end_date='today')
        conn.execute(
            "INSERT INTO clientes (nombre, apellido, email, telefono, ciudad, fecha_registro) VALUES (?,?,?,?,?,?)",
            (fake.first_name(), fake.last_name(), fake.email(),
            fake.phone_number()[:20], random.choice(ciudades), fecha_reg.strftime('%Y-%m-%d'))
        )
    conn.commit()
    print(f"✅ {n} clientes insertados")


def seed_ventas(conn, num_ventas=3000):
    """Inserta ventas y detalles con patrones realistas."""
    sucursal_ids = [r[0] for r in conn.execute("SELECT id FROM sucursales").fetchall()]
    cliente_ids  = [r[0] for r in conn.execute("SELECT id FROM clientes").fetchall()]
    producto_ids = [(r[0], r[1]) for r in conn.execute("SELECT id, precio_unitario FROM productos").fetchall()]
    
    vendedor_por_suc = {}
    for suc_id in sucursal_ids:
        vids = [r[0] for r in conn.execute(
            "SELECT id FROM vendedores WHERE sucursal_id=?", (suc_id,)).fetchall()]
        vendedor_por_suc[suc_id] = vids
    
    # Generar ventas en los últimos 24 meses
    fecha_inicio = datetime.now() - timedelta(days=730)
    
    # Pesos de meses para estacionalidad (dic y nov más altos)
    month_weights = [0.7, 0.6, 0.8, 0.85, 0.9, 0.8, 0.75, 0.85, 0.9, 1.0, 1.2, 1.5]
    
    # Pesos de sucursales (Norte y Centro venden más)
    suc_weights = [1.3, 0.8, 1.5, 0.9, 0.7, 1.0]
    
    total_ventas = 0
    for _ in range(num_ventas):
        fecha = fake.date_time_between(start_date=fecha_inicio, end_date='now')
        
        # Estacionalidad
        if random.random() > month_weights[fecha.month - 1] / 1.5:
            continue
        
        suc_id = random.choices(sucursal_ids, weights=suc_weights)[0]
        vendedor_id = random.choice(vendedor_por_suc[suc_id])
        cliente_id  = random.choice(cliente_ids)
        
        # Productos en esta venta (1-4)
        num_items = random.choices([1, 2, 3, 4], weights=[0.5, 0.3, 0.15, 0.05])[0]
        items = random.sample(producto_ids, min(num_items, len(producto_ids)))
        
        total_venta = 0
        detalles = []
        for prod_id, precio in items:
            cantidad = random.randint(1, 5)
            descuento = random.choices([0, 5, 10, 15], weights=[0.6, 0.2, 0.15, 0.05])[0]
            subtotal = round(cantidad * precio * (1 - descuento / 100), 2)
            total_venta += subtotal
            detalles.append((prod_id, cantidad, precio, descuento, subtotal))
        
        # Insertar venta
        cursor = conn.execute(
            "INSERT INTO ventas (fecha, sucursal_id, vendedor_id, cliente_id, total, estado) VALUES (?,?,?,?,?,?)",
            (fecha.strftime('%Y-%m-%d'), suc_id, vendedor_id, cliente_id, round(total_venta, 2), 'completada')
        )
        venta_id = cursor.lastrowid
        
        for prod_id, cantidad, precio, descuento, subtotal in detalles:
            conn.execute(
                "INSERT INTO detalle_ventas (venta_id, producto_id, cantidad, precio_unitario, descuento, subtotal) VALUES (?,?,?,?,?,?)",
                (venta_id, prod_id, cantidad, precio, descuento, subtotal)
            )
        
        total_ventas += 1
    
    conn.commit()
    print(f"✅ {total_ventas} ventas insertadas")


def print_summary(conn):
    """Imprime un resumen de los datos generados."""
    print("\n" + "="*50)
    print("📊 RESUMEN DE DATOS GENERADOS")
    print("="*50)
    
    tables = ['sucursales', 'categorias', 'productos', 'vendedores', 'clientes', 'ventas', 'detalle_ventas']
    for table in tables:
        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table:20} → {count:>6} registros")
    
    total = conn.execute("SELECT SUM(total) FROM ventas WHERE estado='completada'").fetchone()[0]
    print(f"\n💰 Ingresos totales: ${total:,.2f}")
    print("="*50)


if __name__ == "__main__":
    print("🚀 Iniciando generación de datos de prueba...\n")
    
    conn = create_database()
    seed_sucursales(conn)
    seed_categorias_y_productos(conn)
    seed_vendedores(conn)
    seed_clientes(conn)
    seed_ventas(conn)
    print_summary(conn)
    conn.close()
    
    print(f"\n✅ Base de datos creada en: {DB_PATH.absolute()}")
    print("🎉 ¡Listo! Ejecuta: streamlit run app.py")
