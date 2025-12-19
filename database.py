import sqlite3

def conectar():
    conn = sqlite3.connect("easygastos.db")
    conn.row_factory = sqlite3.Row
    return conn

def criar_tabela():
    conn = conectar()
    cursor = conn.cursor()

  #tabela de cartões
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cartoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            limite REAL,
            dia_fechamento INTEGER,
            dia_vencimento INTEGER
        )
    """)

   #tabela de gastos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS gastos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            valor REAL NOT NULL,
            descricao TEXT NOT NULL,
            categoria TEXT,
            data TEXT NOT NULL,

            tipo_pagamento TEXT NOT NULL,       -- pix, dinheiro, cartao

            cartao_id INTEGER,                  -- referência ao cartão
            tipo_cartao TEXT,                   -- debito, credito

            parcelado INTEGER,                  -- 0 / 1
            num_parcelas INTEGER,
            parcela_atual INTEGER,

            FOREIGN KEY (cartao_id) REFERENCES cartoes(id)
        )
    """)

    conn.commit()
    conn.close()
