from fastapi import FastAPI, HTTPException
from sqlite3 import connect
from string import ascii_letters, digits
from typing import Optional
from pydantic import BaseModel, EmailStr
import secrets

app = FastAPI()


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    role: str
    password: Optional[str] = None


def generate_password(length: int = 12) -> str:
    """Gera uma senha segura automaticamente"""
    characters = ascii_letters + digits + "!@#$%&*"
    return ''.join(secrets.choice(characters) for _ in range(length))


def get_db_connection():
    """Retorna uma conexão com o banco de dados"""
    conn = connect('users.db')
    return conn


def init_db():
    """Inicializa o banco de dados criando a tabela de usuários"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            role TEXT NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


init_db()


@app.post("/users", status_code=201)
def create_user(user: UserCreate):
    """Cria um novo usuário"""

    # Gera senha automaticamente se não informada
    password = user.password if user.password else generate_password()

    # Valida tamanho da senha
    if len(password) < 6 or len(password) > 20:
        raise HTTPException(
            status_code=400,
            detail="A senha deve ter entre 6 e 20 caracteres"
        )

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            'INSERT INTO users (name, email, role, password) VALUES (?, ?, ?, ?)',
            (user.name, user.email, user.role, password)
        )
        conn.commit()

        user_id = cursor.lastrowid

        return {
            "message": "Usuário criado com sucesso",
            "user": {
                "id": user_id,
                "name": user.name,
                "email": user.email,
                "role": user.role,
                "password_generated": user.password is None
            }
        }
    except Exception as e:
        if "UNIQUE constraint failed" in str(e):
            raise HTTPException(
                status_code=400,
                detail="E-mail já cadastrado"
            )
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


@app.get("/users")
def list_users():
    """Lista todos os usuários"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, email, role FROM users')
    users = cursor.fetchall()
    conn.close()

    return [
        {"id": u[0], "name": u[1], "email": u[2], "role": u[3]}
        for u in users
    ]


@app.get("/users/{user_id}")
def get_user(user_id: int):
    """Busca um usuário pelo ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        'SELECT id, name, email, role FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    conn.close()

    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    return {"id": user[0], "name": user[1], "email": user[2], "role": user[3]}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
