
import os

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

from agent.agricultural_agent import obter_resposta
from database.db import (
    inicializar_banco,
    criar_conversa,
    guardar_mensagem,
    listar_conversas,
    obter_conversa,
    listar_mensagens,
    actualizar_titulo
)

load_dotenv()

app = Flask(__name__)

inicializar_banco()


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/api/conversations", methods=["GET"])
def obter_lista_conversas():
    return jsonify(listar_conversas())


@app.route("/api/conversations/<int:conversa_id>", methods=["GET"])
def carregar_conversa(conversa_id):
    conversa = obter_conversa(conversa_id)

    if not conversa:
        return jsonify({"error": "Conversa não encontrada."}), 404

    return jsonify({
        "conversation": conversa,
        "messages": listar_mensagens(conversa_id)
    })


@app.route("/api/chat", methods=["POST"])
def conversar():
    dados = request.get_json(silent=True)

    if not dados or not isinstance(dados, dict):
        return jsonify({"reply": "Pedido inválido."}), 400

    mensagem = dados.get("message")

    if not isinstance(mensagem, str) or not mensagem.strip():
        return jsonify({"reply": "Escreve uma mensagem válida."}), 400

    mensagem = mensagem.strip()

    conversa_id = dados.get("conversation_id")

    # Criar uma nova conversa se não existir ID
    if conversa_id is None:
        titulo = mensagem[:60]
        conversa_id = criar_conversa(titulo)

    else:
        # Validar o ID
        if not isinstance(conversa_id, int) or conversa_id <= 0:
            return jsonify({"reply": "ID de conversa inválido."}), 400

        conversa = obter_conversa(conversa_id)

        if not conversa:
            return jsonify({"reply": "Conversa não encontrada."}), 404

    try:
        # Guardar a mensagem do agricultor
        guardar_mensagem(conversa_id, "user", mensagem)

        # Recuperar o histórico completo da conversa
        mensagens = listar_mensagens(conversa_id)

        # Enviar o histórico ao agente Gemini
        resposta = obter_resposta(mensagens)

        # Guardar a resposta do agente
        guardar_mensagem(conversa_id, "assistant", resposta)

        return jsonify({
            "reply": resposta,
            "conversation_id": conversa_id
        })

    except Exception as erro:
        app.logger.exception("Erro ao processar conversa")

        return jsonify({
            "reply": "Não foi possível obter uma resposta neste momento.",
            "conversation_id": conversa_id
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
