import mysql.connector

def make_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="actowiz",
        database="kia"
    )

def create_table_state_city_name():
    conn = make_connection()
    cursor = conn.cursor()

    query = """
    CREATE TABLE IF NOT EXISTS kia_state_city (
        id INT AUTO_INCREMENT PRIMARY KEY,
        state_name VARCHAR(255),
        state_name_key VARCHAR(255),
        city_name VARCHAR(255),
        city_name_key VARCHAR(255),
        UNIQUE KEY unique_state_city (state_name_key, city_name_key)
    )
    """
    cursor.execute(query)
    conn.commit()
    cursor.close()
    conn.close()

def insert_data(item):
    conn = make_connection()
    cursor = conn.cursor()

    query = """
    INSERT IGNORE INTO kia_state_city (
        state_name,
        state_name_key,
        city_name,
        city_name_key
    ) VALUES (%s, %s, %s, %s)
    """

    values = (
        item.get("state_name"),
        item.get("state_name_key"),
        item.get("city_name"),
        item.get("city_name_key")
    )

    cursor.execute(query, values)
    conn.commit()
    cursor.close()
    conn.close()
    
def fetch_state_city_keys():
    conn = make_connection()
    cursor = conn.cursor()

    query = """
    SELECT state_name_key, city_name_key
    FROM kia_state_city
    """

    cursor.execute(query)

    results = cursor.fetchall()

    cursor.close()
    conn.close()

    return results

def create_dealer_table():
    conn = make_connection()
    cursor = conn.cursor()

    query = """
    CREATE TABLE IF NOT EXISTS kia_dealer_urls (
        id INT AUTO_INCREMENT PRIMARY KEY,
        state_key VARCHAR(50),
        city_key VARCHAR(50),
        dealer_url TEXT
    )
    """

    cursor.execute(query)
    conn.commit()
    cursor.close()
    conn.close()


def fetch_state_city_keys_delar():
    conn = make_connection()
    cursor = conn.cursor()

    query = "SELECT state_name_key, city_name_key FROM kia_state_city"
    cursor.execute(query)

    data = cursor.fetchall()

    cursor.close()
    conn.close()
    return data


def insert_dealer_url(data_list):
    conn = make_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO kia_dealer_urls (state_key, city_key, dealer_url)
    VALUES (%s, %s, %s)
    """

    values = []
    for data in data_list:
        values.append((
            data.get("state_key"),
            data.get("city_key"),
            data.get("dealer_url")
        ))

    cursor.executemany(query, values)
    conn.commit()

    print(f"Inserted: {len(values)}")

    cursor.close()
    conn.close()
    
    
def create_store_table():
    conn = make_connection()
    cursor = conn.cursor()

    query = """
    CREATE TABLE IF NOT EXISTS kia_stores (
        id INT AUTO_INCREMENT PRIMARY KEY,
        dealer_name VARCHAR(255),
        dealer_id VARCHAR(100),
        dealer_type VARCHAR(100),
        address TEXT,
        phone VARCHAR(100),
        email VARCHAR(255),
        web_url TEXT,
        state VARCHAR(255),
        city VARCHAR(255),
        state_key VARCHAR(100),
        city_key VARCHAR(100)
    )
    """

    cursor.execute(query)
    conn.commit()
    cursor.close()
    conn.close()


def fetch_state_city_keys():
    conn = make_connection()
    cursor = conn.cursor()

    query = """
    SELECT state_name_key, city_name_key
    FROM kia_state_city
    """

    cursor.execute(query)
    results = cursor.fetchall()

    cursor.close()
    conn.close()

    return results


def insert_store_batch(data_list):
    conn = make_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO kia_stores (
        dealer_name,
        dealer_id,
        dealer_type,
        address,
        phone,
        email,
        web_url,
        state,
        city,
        state_key,
        city_key
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    values = []
    for item in data_list:
        values.append((
            item.get("dealer_name"),
            item.get("dealer_id"),
            item.get("dealer_type"),
            item.get("address"),
            item.get("phone"),
            item.get("email"),
            item.get("web_url"),
            item.get("state"),
            item.get("city"),
            item.get("state_key"),
            item.get("city_key")
        ))

    cursor.executemany(query, values)
    conn.commit()

    print(f"Inserted: {len(values)}")

    cursor.close()
    conn.close()