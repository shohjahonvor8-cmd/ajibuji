import sqlite3

conn = sqlite3.connect("students.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone_number VARCHAR(100),
    user_id VARCHAR(100),
    full_name VARCHAR(1000),
    location VARCHAR(1000),
    lat VARCHAR(100),
    long VARCHAR(100)
)
""")


cursor.execute("""
CREATE TABLE IF NOT EXISTS categories(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS products(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100),
    category INTEGER,
    image VARCHAR(1000),
    price INTEGER,
    description VARCHAR(10000),
    FOREIGN KEY(category) REFERENCES categories(id)
)
""")


cursor.execute("""
CREATE TABLE IF NOT EXISTS cart(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user BIGINT,
    product BIGINT,
    count INTEGER,
    FOREIGN KEY(user) REFERENCES users(id),
    FOREIGN KEY(product) REFERENCES products(id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user BIGINT,
    full_name VARCHAR(1000),
    phone VARCHAR(100),
    address VARCHAR(1000),
    products TEXT,
    total_price BIGINT,
    karta VARCHAR(10000000000000),
    kart_name TEXT,
                                     
    date DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

try:
    cursor.execute("ALTER TABLE orders ADD COLUMN karta VARCHAR(10000000000000)")
except sqlite3.OperationalError:
    pass 

try:
    cursor.execute("ALTER TABLE orders ADD COLUMN kart_name TEXT")
except sqlite3.OperationalError:
    pass  

try:
    cursor.execute("ALTER TABLE orders ADD COLUMN payment_method VARCHAR(100)")
except sqlite3.OperationalError:
    pass  

conn.commit()