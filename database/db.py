
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "agriunikiv.db"


def conectar():
    conexao = sqlite3.connect(DB_PATH)
    conexao.row_factory = sqlite3.Row
    return conexao


def inicializar_banco():
    with conectar() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                criada_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                actualizada_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS mensagens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversa_id INTEGER NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                conteudo TEXT NOT NULL,
                criada_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversa_id)
                    REFERENCES conversas(id)
                    ON DELETE CASCADE
            )
        """)


def criar_conversa(titulo="Nova conversa"):
    with conectar() as conn:
        cursor = conn.execute(
            "INSERT INTO conversas (titulo) VALUES (?)",
            (titulo,)
        )
        return cursor.lastrowid


def guardar_mensagem(conversa_id, role, conteudo):
    with conectar() as conn:
        conn.execute(
            """
            INSERT INTO mensagens (conversa_id, role, conteudo)
            VALUES (?, ?, ?)
            """,
            (conversa_id, role, conteudo)
        )

        conn.execute(
            """
            UPDATE conversas
            SET actualizada_em = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (conversa_id,)
        )


def listar_conversas():
    with conectar() as conn:
        cursor = conn.execute("""
            SELECT id, titulo, criada_em, actualizada_em
            FROM conversas
            ORDER BY actualizada_em DESC, id DESC
        """)
        return [dict(row) for row in cursor.fetchall()]


def obter_conversa(conversa_id):
    with conectar() as conn:
        cursor = conn.execute(
            "SELECT * FROM conversas WHERE id = ?",
            (conversa_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def listar_mensagens(conversa_id):
    with conectar() as conn:
        cursor = conn.execute("""
            SELECT role, conteudo, criada_em
            FROM mensagens
            WHERE conversa_id = ?
            ORDER BY id ASC
        """, (conversa_id,))

        return [
            {
                "role": row["role"],
                "content": row["conteudo"],
                "criada_em": row["criada_em"]
            }
            for row in cursor.fetchall()
        ]


def actualizar_titulo(conversa_id, titulo):
    with conectar() as conn:
        conn.execute(
            "UPDATE conversas SET titulo = ? WHERE id = ?",
            (titulo, conversa_id)
        )
