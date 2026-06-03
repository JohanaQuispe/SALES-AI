-- ============================================
-- SALES AI DASHBOARD - Schema de Base de Datos
-- Compatible con SQLite y SQL Server
-- ============================================

-- Sucursales
CREATE TABLE IF NOT EXISTS sucursales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(100) NOT NULL,
    ciudad VARCHAR(100) NOT NULL,
    region VARCHAR(100) NOT NULL,
    gerente VARCHAR(100) NOT NULL,
    fecha_apertura DATE NOT NULL,
    activa BOOLEAN DEFAULT TRUE
);

-- Categorías de productos
CREATE TABLE IF NOT EXISTS categorias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT
);

-- Productos
CREATE TABLE IF NOT EXISTS productos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(200) NOT NULL,
    categoria_id INTEGER NOT NULL,
    precio_unitario DECIMAL(10,2) NOT NULL,
    costo_unitario DECIMAL(10,2) NOT NULL,
    stock_actual INTEGER DEFAULT 0,
    activo BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (categoria_id) REFERENCES categorias(id)
);

-- Vendedores
CREATE TABLE IF NOT EXISTS vendedores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    sucursal_id INTEGER NOT NULL,
    email VARCHAR(200),
    fecha_ingreso DATE NOT NULL,
    activo BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (sucursal_id) REFERENCES sucursales(id)
);

-- Clientes
CREATE TABLE IF NOT EXISTS clientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    email VARCHAR(200),
    telefono VARCHAR(20),
    ciudad VARCHAR(100),
    fecha_registro DATE NOT NULL
);

-- Ventas (cabecera)
CREATE TABLE IF NOT EXISTS ventas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha DATE NOT NULL,
    sucursal_id INTEGER NOT NULL,
    vendedor_id INTEGER NOT NULL,
    cliente_id INTEGER NOT NULL,
    total DECIMAL(12,2) NOT NULL,
    estado VARCHAR(20) DEFAULT 'completada',
    FOREIGN KEY (sucursal_id) REFERENCES sucursales(id),
    FOREIGN KEY (vendedor_id) REFERENCES vendedores(id),
    FOREIGN KEY (cliente_id) REFERENCES clientes(id)
);

-- Detalle de ventas
CREATE TABLE IF NOT EXISTS detalle_ventas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    venta_id INTEGER NOT NULL,
    producto_id INTEGER NOT NULL,
    cantidad INTEGER NOT NULL,
    precio_unitario DECIMAL(10,2) NOT NULL,
    descuento DECIMAL(5,2) DEFAULT 0,
    subtotal DECIMAL(12,2) NOT NULL,
    FOREIGN KEY (venta_id) REFERENCES ventas(id),
    FOREIGN KEY (producto_id) REFERENCES productos(id)
);

-- ============================================
-- Vistas útiles para el dashboard
-- ============================================

-- Vista: Resumen de ventas por mes
CREATE VIEW IF NOT EXISTS v_ventas_por_mes AS
SELECT
    strftime('%Y', fecha) AS anio,
    strftime('%m', fecha) AS mes,
    strftime('%Y-%m', fecha) AS periodo,
    COUNT(*) AS total_transacciones,
    SUM(total) AS ingresos_totales,
    AVG(total) AS ticket_promedio
FROM ventas
WHERE estado = 'completada'
GROUP BY strftime('%Y-%m', fecha);

-- Vista: Ventas por sucursal
CREATE VIEW IF NOT EXISTS v_ventas_por_sucursal AS
SELECT
    s.id,
    s.nombre AS sucursal,
    s.ciudad,
    s.region,
    COUNT(v.id) AS total_ventas,
    SUM(v.total) AS ingresos,
    AVG(v.total) AS ticket_promedio
FROM sucursales s
LEFT JOIN ventas v ON s.id = v.sucursal_id AND v.estado = 'completada'
GROUP BY s.id, s.nombre, s.ciudad, s.region;

-- Vista: Productos más vendidos
CREATE VIEW IF NOT EXISTS v_productos_top AS
SELECT
    p.id,
    p.nombre AS producto,
    c.nombre AS categoria,
    SUM(dv.cantidad) AS unidades_vendidas,
    SUM(dv.subtotal) AS ingresos,
    COUNT(DISTINCT dv.venta_id) AS num_ventas
FROM productos p
JOIN categorias c ON p.categoria_id = c.id
JOIN detalle_ventas dv ON p.id = dv.producto_id
JOIN ventas v ON dv.venta_id = v.id AND v.estado = 'completada'
GROUP BY p.id, p.nombre, c.nombre
ORDER BY unidades_vendidas DESC;

-- Vista: Rendimiento de vendedores
CREATE VIEW IF NOT EXISTS v_vendedores_rendimiento AS
SELECT
    ve.id,
    ve.nombre || ' ' || ve.apellido AS vendedor,
    s.nombre AS sucursal,
    COUNT(v.id) AS total_ventas,
    SUM(v.total) AS ingresos_generados,
    AVG(v.total) AS ticket_promedio
FROM vendedores ve
JOIN sucursales s ON ve.sucursal_id = s.id
LEFT JOIN ventas v ON ve.id = v.vendedor_id AND v.estado = 'completada'
GROUP BY ve.id, ve.nombre, ve.apellido, s.nombre
ORDER BY ingresos_generados DESC;
