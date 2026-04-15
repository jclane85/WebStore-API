import aiosqlite
from app.config import settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    email       TEXT UNIQUE NOT NULL,
    full_name   TEXT NOT NULL,
    role        TEXT NOT NULL DEFAULT 'viewer',
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS categories (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT UNIQUE NOT NULL,
    description TEXT
);

CREATE TABLE IF NOT EXISTS products (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    description   TEXT,
    price         REAL NOT NULL,
    category_id   INTEGER REFERENCES categories(id),
    stock_count   INTEGER NOT NULL DEFAULT 0,
    is_active     INTEGER NOT NULL DEFAULT 1,
    created_at    TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS orders (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER REFERENCES users(id),
    status      TEXT NOT NULL DEFAULT 'pending',
    total       REAL NOT NULL DEFAULT 0,
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS order_items (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id    INTEGER REFERENCES orders(id),
    product_id  INTEGER REFERENCES products(id),
    quantity    INTEGER NOT NULL DEFAULT 1,
    unit_price  REAL NOT NULL
);
"""

SEED_USERS = """
INSERT OR IGNORE INTO users (email, full_name, role) VALUES
    ('alice@example.com',   'Alice Johnson',    'admin'),
    ('bob@example.com',     'Bob Smith',        'editor'),
    ('carol@example.com',   'Carol Williams',   'viewer'),
    ('dave@example.com',    'Dave Brown',       'editor'),
    ('eve@example.com',     'Eve Davis',        'viewer'),
    ('frank@example.com',   'Frank Miller',     'viewer'),
    ('grace@example.com',   'Grace Wilson',     'editor'),
    ('hank@example.com',    'Hank Moore',       'viewer'),
    ('ivy@example.com',     'Ivy Taylor',       'admin'),
    ('jack@example.com',    'Jack Anderson',    'viewer');
"""

SEED_CATEGORIES = """
INSERT OR IGNORE INTO categories (name, description) VALUES
    ('Electronics',     'Phones, laptops, and gadgets'),
    ('Books',           'Fiction, non-fiction, and textbooks'),
    ('Clothing',        'Apparel and accessories'),
    ('Home & Garden',   'Furniture, tools, and decor'),
    ('Sports',          'Equipment and activewear');
"""

SEED_PRODUCTS = """
INSERT OR IGNORE INTO products (name, description, price, category_id, stock_count) VALUES
    ('Wireless Headphones',     'Noise-cancelling over-ear headphones',     89.99,  1, 150),
    ('USB-C Hub',               '7-in-1 adapter for laptops',               34.99,  1, 300),
    ('Mechanical Keyboard',     'Cherry MX switches, RGB backlit',          129.99, 1, 80),
    ('Smartphone Stand',        'Adjustable aluminum desk mount',           19.99,  1, 500),
    ('The Great Gatsby',        'Classic novel by F. Scott Fitzgerald',     12.99,  2, 200),
    ('Clean Code',              'Software craftsmanship by Robert Martin',  39.99,  2, 120),
    ('Denim Jacket',            'Classic blue denim, all sizes',            59.99,  3, 90),
    ('Running Shoes',           'Lightweight mesh trainers',                74.99,  3, 200),
    ('Standing Desk',           'Electric height-adjustable, 60 inch',     449.99, 4, 35),
    ('Indoor Plant Set',        'Set of 3 low-maintenance plants',         29.99,  4, 180),
    ('Yoga Mat',                'Non-slip, 6mm thick',                     24.99,  5, 400),
    ('Resistance Bands Set',    '5 bands with varying resistance',         18.99,  5, 350),
    ('4K Monitor',              '27-inch IPS, 144Hz refresh rate',         349.99, 1, 60),
    ('Python Crash Course',     'Hands-on project-based introduction',     29.99,  2, 250),
    ('Hiking Backpack',         '40L waterproof with rain cover',          64.99,  5, 110);
"""

SEED_ORDERS = """
INSERT OR IGNORE INTO orders (user_id, status, total) VALUES
    (1, 'completed',  124.98),
    (2, 'completed',  89.99),
    (3, 'pending',    509.98),
    (4, 'shipped',    74.99),
    (5, 'completed',  42.98),
    (1, 'pending',    449.99),
    (6, 'completed',  129.99),
    (7, 'shipped',    154.98),
    (8, 'pending',    29.99),
    (3, 'completed',  64.99);
"""

SEED_ORDER_ITEMS = """
INSERT OR IGNORE INTO order_items (order_id, product_id, quantity, unit_price) VALUES
    (1,  1,  1, 89.99),
    (1,  2,  1, 34.99),
    (2,  1,  1, 89.99),
    (3,  9,  1, 449.99),
    (3,  7,  1, 59.99),
    (4,  8,  1, 74.99),
    (5,  5,  1, 12.99),
    (5, 14,  1, 29.99),
    (6,  9,  1, 449.99),
    (7,  3,  1, 129.99),
    (8,  8,  1, 74.99),
    (8, 11,  1, 24.99),
    (8, 12,  2, 18.99),
    (9, 10,  1, 29.99),
    (10, 15, 1, 64.99);
"""


async def init_db():
    """Create tables and seed data if the database is empty."""
    db = await aiosqlite.connect(settings.db_path)
    try:
        await db.executescript(SCHEMA)

        # Only seed if users table is empty
        cursor = await db.execute("SELECT COUNT(*) FROM users")
        count = (await cursor.fetchone())[0]
        if count == 0:
            await db.executescript(SEED_USERS)
            await db.executescript(SEED_CATEGORIES)
            await db.executescript(SEED_PRODUCTS)
            await db.executescript(SEED_ORDERS)
            await db.executescript(SEED_ORDER_ITEMS)
            await db.commit()
    finally:
        await db.close()
