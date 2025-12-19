from flask import Flask, request, jsonify
from flask_cors import CORS
from flasgger import Swagger
import sqlite3
from database import criar_tabela, conectar

app = Flask(__name__)
CORS(app)
Swagger(app)

#criar tabelas ao iniciar
criar_tabela()

#cartões
@app.route("/cadastrar_cartao", methods=["POST"])
def cadastrar_cartao():
    """
    Cadastrar um cartão
    ---
    parameters:
      - name: cartao
        in: body
        required: true
        schema:
          type: object
          properties:
            nome: { type: string }
            limite: { type: number }
            dia_fechamento: { type: integer }
            dia_vencimento: { type: integer }
    """

    data = request.json

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO cartoes (nome, limite, dia_fechamento, dia_vencimento)
        VALUES (?, ?, ?, ?)
    """, (
        data.get("nome"),
        data.get("limite"),
        data.get("dia_fechamento"),
        data.get("dia_vencimento")
    ))

    conn.commit()
    conn.close()

    return jsonify({"mensagem": "Cartão cadastrado com sucesso!"})

@app.route("/listar_cartoes", methods=["GET"])
def listar_cartoes():
    """
    Listar todos os cartões
    ---
    responses:
      200:
        description: Lista de cartões
    """

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM cartoes")
    rows = cursor.fetchall()
    conn.close()

    cartoes = [dict(r) for r in rows]
    return jsonify(cartoes)

@app.route("/buscar_cartao/<int:id>", methods=["GET"])
def buscar_cartao(id):
    """
    Buscar um cartão pelo ID
    """
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM cartoes WHERE id=?", (id,))
    r = cursor.fetchone()
    conn.close()

    if r:
        return jsonify(dict(r))
    else:
        return jsonify({"error": "Cartão não encontrado"}), 404

@app.route("/deletar_cartao/<int:id>", methods=["DELETE"])
def deletar_cartao(id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cartoes WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return jsonify({"mensagem": "Cartão deletado com sucesso"})


#gastos
@app.route("/cadastrar_gasto", methods=["POST"])
def cadastrar_gasto():
    """
    Cadastrar um gasto (tanto pelo formulário normal quanto pelo modal)
    ---
    """

    data = request.json

    valor = data.get("valor") or data.get("valorModal")
    descricao = data.get("descricao") or data.get("descricaoModal")
    categoria = data.get("categoria") or data.get("categoriaModal")
    data_compra = data.get("data") or data.get("dataModal")
    tipo_pagamento = data.get("tipo_pagamento") or data.get("tipoPagamentoModal")

    cartao_id = data.get("cartao_id") or data.get("cartaoIDModal")
    tipo_cartao = data.get("tipo_cartao") or data.get("tipoCartaoModal")
    parcelado = data.get("parcelado") or data.get("parceladoModal")
    num_parcelas = data.get("num_parcelas") or data.get("numParcelasModal")
    parcela_atual = data.get("parcela_atual") or data.get("parcelaAtualModal")

    if cartao_id == "" or cartao_id is None:
        cartao_id = None
    else:
        cartao_id = int(cartao_id)

    if parcelado is None:
        parcelado = 0

    if num_parcelas == "" or num_parcelas is None:
        num_parcelas = None
    else:
        num_parcelas = int(num_parcelas)

    if parcela_atual == "" or parcela_atual is None:
        parcela_atual = None
    else:
        parcela_atual = int(parcela_atual)

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO gastos (
            valor, descricao, categoria, data,
            tipo_pagamento, cartao_id, tipo_cartao,
            parcelado, num_parcelas, parcela_atual
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        float(valor),
        descricao,
        categoria,
        data_compra,
        tipo_pagamento,
        cartao_id,
        tipo_cartao,
        int(parcelado),
        num_parcelas,
        parcela_atual
    ))

    conn.commit()
    conn.close()

    return jsonify({"mensagem": "Gasto cadastrado com sucesso!"})

@app.route("/listar_gastos", methods=["GET"])
def listar_gastos():
    """
    Listar gastos
    """
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT g.*, c.nome AS cartao_nome
        FROM gastos g
        LEFT JOIN cartoes c ON g.cartao_id = c.id
    """)
    rows = cursor.fetchall()
    conn.close()

    gastos = []
    for r in rows:
        gastos.append({
            "id": r["id"],
            "valor": r["valor"],
            "descricao": r["descricao"],
            "categoria": r["categoria"],
            "data": r["data"],
            "tipo_pagamento": r["tipo_pagamento"],
            "cartao_id": r["cartao_id"],
            "cartao_nome": r["cartao_nome"],
            "tipo_cartao": r["tipo_cartao"],
            "parcelado": r["parcelado"],
            "num_parcelas": r["num_parcelas"],
            "parcela_atual": r["parcela_atual"]
        })

    return jsonify(gastos)

@app.route("/buscar_por_categoria/<categoria>", methods=["GET"])
def buscar_por_categoria(categoria):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT g.*, c.nome AS cartao_nome
        FROM gastos g
        LEFT JOIN cartoes c ON g.cartao_id = c.id
        WHERE g.categoria = ?
    """, (categoria,))
    
    rows = cursor.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/deletar_gasto/<int:id>", methods=["DELETE"])
def deletar_gasto(id):
    """
    Deletar gasto
    """
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM gastos WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return jsonify({"mensagem": "Gasto deletado com sucesso"})

#home
@app.route("/")
def home():
    return "<h2>Teste - API rodando! Acesse /apidocs</h2>"

if __name__ == "__main__":
    app.run(debug=True)