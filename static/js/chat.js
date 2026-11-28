
const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const chatBox = document.getElementById("chat-box");
const sendButton = document.getElementById("send-button");

const newChatButton = document.getElementById("new-chat-button");
const conversationList = document.getElementById("conversation-list");
const menuButton = document.getElementById("menu-button");
const sidebar = document.getElementById("sidebar");

let conversaAtual = null;
let enviando = false;

function mostrarBoasVindas() {
    chatBox.innerHTML = "";

    const div = document.createElement("div");
    div.className = "welcome-message";

    const titulo = document.createElement("h2");
    titulo.textContent = " Bem-vindo ao AgriUnikiv, Por onde começamos?";

    const texto = document.createElement("p");
    texto.textContent =
        "Estou aqui para ajudar a compreender problemas nas suas culturas e encontrar orientações agrícolas.";

    div.append(titulo, texto);
    chatBox.appendChild(div);
}

function adicionarMensagem(texto, tipo) {
    const div = document.createElement("div");

    div.classList.add("message");

    if (tipo === "user") {
        div.classList.add("user-message");
    } else {
        div.classList.add("bot-message");
    }

    div.textContent = texto;
    chatBox.appendChild(div);

    chatBox.scrollTop = chatBox.scrollHeight;
}

function mostrarIndicador() {
    const div = document.createElement("div");

    div.id = "indicador";
    div.className = "message bot-message";
    div.textContent = "Pensando...";

    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function removerIndicador() {
    const indicador = document.getElementById("indicador");

    if (indicador) {
        indicador.remove();
    }
}

async function carregarHistorico() {
    try {
        const resposta = await fetch("/api/conversations");
        const conversas = await resposta.json();

        conversationList.innerHTML = "";

        if (conversas.length === 0) {
            const vazio = document.createElement("p");
            vazio.className = "history-empty";
            vazio.textContent = "Ainda não existem conversas.";
            conversationList.appendChild(vazio);
            return;
        }

        conversas.forEach(conversa => {
            const item = document.createElement("div");

            item.className = "conversation-item";

            if (conversa.id === conversaAtual) {
                item.classList.add("active");
            }

            item.textContent = conversa.titulo;
            item.title = conversa.titulo;

            item.addEventListener("click", () => {
                abrirConversa(conversa.id);
            });

            conversationList.appendChild(item);
        });

    } catch (erro) {
        console.error("Erro ao carregar histórico:", erro);
    }
}

async function abrirConversa(id) {
    if (enviando) return;

    try {
        const resposta = await fetch(`/api/conversations/${id}`);

        if (!resposta.ok) {
            throw new Error("Não foi possível abrir a conversa.");
        }

        const dados = await resposta.json();

        conversaAtual = dados.conversation.id;

        chatBox.innerHTML = "";

        dados.messages.forEach(mensagem => {
            adicionarMensagem(mensagem.conteudo || mensagem.content,
                mensagem.role);
        });

        await carregarHistorico();

        sidebar.classList.remove("open");

    } catch (erro) {
        console.error(erro);
        alert("Não foi possível carregar esta conversa.");
    }
}

function novaConversa() {
    if (enviando) return;

    conversaAtual = null;

    mostrarBoasVindas();

    carregarHistorico();

    messageInput.focus();

    sidebar.classList.remove("open");
}

chatForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    if (enviando) return;

    const mensagem = messageInput.value.trim();

    if (!mensagem) return;

    enviando = true;

    adicionarMensagem(mensagem, "user");

    messageInput.value = "";

    sendButton.disabled = true;
    sendButton.textContent = "A analisar...";

    mostrarIndicador();

    try {
        const resposta = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: mensagem,
                conversation_id: conversaAtual
            })
        });

        const dados = await resposta.json();

        if (!resposta.ok) {
            throw new Error(dados.reply || "Erro no servidor.");
        }

        conversaAtual = dados.conversation_id;

        removerIndicador();

        adicionarMensagem(dados.reply, "assistant");

        await carregarHistorico();

    } catch (erro) {
        removerIndicador();

        adicionarMensagem(
            "Não foi possível obter uma resposta. " +
            "Tenta novamente numa nova mensagem.",
            "assistant"
        );

        console.error("Erro:", erro);

    } finally {
        enviando = false;
        sendButton.disabled = false;
        sendButton.textContent = "Enviar";
        messageInput.focus();
    }
});

newChatButton.addEventListener("click", novaConversa);

menuButton.addEventListener("click", function() {
    sidebar.classList.toggle("open");
});

// Iniciar aplicação
mostrarBoasVindas();
carregarHistorico();
