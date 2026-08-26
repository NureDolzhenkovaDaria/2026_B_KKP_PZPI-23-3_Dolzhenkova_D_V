import sqlite3
import os
import shutil
import hashlib
from datetime import datetime
import ollama
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

def init_db():
    conn = sqlite3.connect("media_library.db")
    cursor = conn.cursor()
  
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS media_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            creator TEXT NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE,
            UNIQUE(title, creator, category_id)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_library (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            media_id INTEGER NOT NULL,
            status TEXT NOT NULL,       
            progress INTEGER DEFAULT 0, 
            ai_annotation TEXT,         
            created_at TEXT NOT NULL,   
            updated_at TEXT NOT NULL,   
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (media_id) REFERENCES media_items(id) ON DELETE CASCADE,
            UNIQUE(user_id, media_id)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            media_id INTEGER NOT NULL,
            rating INTEGER CHECK(rating >= 0 AND rating <= 10),
            comment TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (media_id) REFERENCES media_items(id) ON DELETE CASCADE,
            UNIQUE(user_id, media_id)
        )
    """)
    cursor.executemany("""
        INSERT OR IGNORE INTO categories (name) VALUES (?)
    """, [("Книги",), ("Анімаційні проєкти",), ("Музика",)])

    conn.commit()
    conn.close()
init_db()


def db_register_user(username: str, email: str, password_raw: str) -> str:
    conn = sqlite3.connect("media_library.db")
    cursor = conn.cursor()
    password_hash = hashlib.sha256(password_raw.encode()).hexdigest()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    try:
        cursor.execute("""
            INSERT INTO users (username, email, password_hash, created_at)
            VALUES (?, ?, ?, ?)
        """, (username.strip(), email.strip().lower(), password_hash, now))
        conn.commit()
        result = "success"
    except sqlite3.IntegrityError as e:
        error_msg = str(e).lower()
        if "username" in error_msg:
            result = "username_exists"
        elif "email" in error_msg:
            result = "email_exists"
        else:
            result = "exists"
            
    conn.close()
    return result

def db_authenticate_user(username: str, password_raw: str):
    conn = sqlite3.connect("media_library.db")
    cursor = conn.cursor()
    password_hash = hashlib.sha256(password_raw.encode()).hexdigest()
    
    cursor.execute("""
        SELECT id FROM users WHERE username = ? AND password_hash = ?
    """, (username.strip(), password_hash))
    
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return result[0]
    return None


def db_add_to_library(user_id: int, title: str, creator: str, media_type: str, status: str, rating: int, progress: int, review: str):
    conn = sqlite3.connect("media_library.db")
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM categories WHERE name = ?", (media_type,))
    cat_res = cursor.fetchone()
    category_id = cat_res[0] if cat_res else 1

    cursor.execute(
        "INSERT OR IGNORE INTO media_items (category_id, title, creator) VALUES (?, ?, ?)",
        (category_id, title, creator)
    )

    cursor.execute(
        "SELECT id FROM media_items WHERE title=? AND creator=? AND category_id=?",
        (title, creator, category_id)
    )
    media_id = cursor.fetchone()[0]

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ai_annotation = f"Об'єкт типу '{media_type}' від {creator} додано у статус '{status}' з оцінкою {rating}/10."

    try:
        cursor.execute("""
            INSERT INTO user_library (user_id, media_id, status, progress, ai_annotation, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, media_id, status, progress, ai_annotation, now, now))        
        cursor.execute("""
            INSERT OR REPLACE INTO reviews (user_id, media_id, rating, comment, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, media_id, rating, review, now))

        conn.commit()
        success = True
    except sqlite3.IntegrityError:
        success = False  

    conn.close()
    return success

def db_get_user_library(user_id: int, media_type: str, status_filter: str = None, sort_by: str = "updated_at"):
    conn = sqlite3.connect("media_library.db")
    cursor = conn.cursor()
    
    query = """
        SELECT m.title, m.creator, ul.status, r.rating, ul.progress, r.comment, ul.ai_annotation, ul.created_at, ul.updated_at, ul.id
        FROM user_library ul
        JOIN media_items m ON ul.media_id = m.id
        JOIN categories c ON m.category_id = c.id
        LEFT JOIN reviews r ON ul.user_id = r.user_id AND ul.media_id = r.media_id
        WHERE ul.user_id = ? AND c.name = ?
    """
    params = [user_id, media_type]

    if status_filter and status_filter != "Всі":
        query += " AND ul.status = ?"
        params.append(status_filter)

    allowed_sorts = {
        "updated_at": "ul.updated_at DESC",
        "created_at": "ul.created_at DESC",
        "rating": "r.rating DESC",
        "title": "m.title ASC"
    }
    order_clause = allowed_sorts.get(sort_by, "ul.updated_at DESC")
    query += f" ORDER BY {order_clause}"

    cursor.execute(query, params)
    data = cursor.fetchall()
    conn.close()
    return data

def db_update_library_item(item_id: int, user_id: int, status: str, rating: int, progress: int, review: str):
    conn = sqlite3.connect("media_library.db")
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
  
    cursor.execute("""
        UPDATE user_library 
        SET status = ?, progress = ?, updated_at = ?
        WHERE id = ? AND user_id = ?
    """, (status, progress, now, item_id, user_id))

    cursor.execute("SELECT media_id FROM user_library WHERE id = ?", (item_id,))
    media_res = cursor.fetchone()
    
    if media_res:
        media_id = media_res[0]
        cursor.execute("""
            INSERT OR REPLACE INTO reviews (user_id, media_id, rating, comment, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, media_id, rating, review, now))

    conn.commit()
    conn.close()

def db_delete_from_library(item_id: int, user_id: int):
    conn = sqlite3.connect("media_library.db")
    cursor = conn.cursor()
    
    cursor.execute("SELECT media_id FROM user_library WHERE id = ? AND user_id = ?", (item_id, user_id))
    res = cursor.fetchone()
    
    if res:
        media_id = res[0]
        cursor.execute("DELETE FROM user_library WHERE id = ? AND user_id = ?", (item_id, user_id))
        cursor.execute("DELETE FROM reviews WHERE user_id = ? AND media_id = ?", (user_id, media_id))
        
    conn.commit()
    conn.close()

class OllamaEmbeddingsLocal:
    def embed_documents(self, texts):
        return [ollama.embeddings(model='nomic-embed-text', prompt=text)['embedding'] for text in texts]
    def embed_query(self, text):
        return ollama.embeddings(model='nomic-embed-text', prompt=text)['embedding']

def sync_vector_db(user_id: int):
    conn = sqlite3.connect("media_library.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT m.title, m.creator, c.name, r.rating, r.comment, ul.status
        FROM user_library ul
        JOIN media_items m ON ul.media_id = m.id
        JOIN categories c ON m.category_id = c.id
        LEFT JOIN reviews r ON ul.user_id = r.user_id AND ul.media_id = r.media_id
        WHERE ul.user_id = ?
    """, (user_id,))
    all_media = cursor.fetchall()
    conn.close()

    documents = []
    for item in all_media:
        m_type = item[2]
        role = "Виконавець" if m_type == "Музика" else "Студія" if m_type == "Анімаційні проєкти" else "Автор"
        rating_val = item[3] if item[3] is not None else 0
        review_val = item[4] if item[4] is not None else ""
        
        text_content = (
            f"Категорія: {m_type}. Назва: '{item[0]}'. {role}: {item[1]}. "
            f"Статус користувача: {item[5]}. Оцінка: {rating_val} з 10. Нотатки: {review_val}"
        )
        documents.append(Document(page_content=text_content))

    if os.path.exists("./chroma_db"):
        try:
            shutil.rmtree("./chroma_db")
        except:
            pass

    if documents:
        return Chroma.from_documents(documents, OllamaEmbeddingsLocal(), persist_directory="./chroma_db")
    return None