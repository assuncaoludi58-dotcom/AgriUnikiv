
import os

from google import genai
from google.genai import types

from agent.prompts import PROMPT_AGRICOLA


def obter_resposta(mensagens):
    chave_api = os.getenv("GEMINI_API_KEY")

    if not chave_api:
        raise RuntimeError("A chave de API Gemini não está configurada.")

    modelo = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
    cliente = genai.Client(api_key=chave_api)

    historico = []

    for mensagem in mensagens:
        papel = mensagem.get("role")
        texto = mensagem.get("content", "")

        if papel not in ("user", "assistant"):
            continue

        if not isinstance(texto, str) or not texto.strip():
            continue

        papel_gemini = "user" if papel == "user" else "model"

        historico.append(
            types.Content(
                role=papel_gemini,
                parts=[types.Part.from_text(text=texto)]
            )
        )

    if not historico:
        raise ValueError("Nenhuma mensagem válida encontrada para enviar ao modelo.")

    resposta = cliente.models.generate_content(
        model=modelo,
        contents=historico,
        config=types.GenerateContentConfig(
            system_instruction=PROMPT_AGRICOLA,
            temperature=0.4,
            max_output_tokens=800
        )
    )

    if not resposta.text:
        raise RuntimeError("O modelo não devolveu uma resposta.")

    return resposta.text