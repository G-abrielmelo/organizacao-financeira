// ===========================================
// script.js - Lógica do Frontend (Fetch API)
// ===========================================

// Endereço relativo: funciona no localhost e no Railway sem trocar código,
// porque o Flask serve a tela e a API no mesmo endereço.
const API_URL = "/api";

// Elementos do DOM
const loginSection = document.getElementById("login-section");
const appContainer = document.getElementById("app-container");
const formLogin = document.getElementById("form-login");
const loginErro = document.getElementById("login-erro");
const usuarioLogadoEl = document.getElementById("usuario-logado");
const formTransacao = document.getElementById("form-transacao");
const tabelaTransacoes = document.getElementById("tabela-transacoes").querySelector("tbody");
const saldoTotalEl = document.getElementById("saldo-total");
const totalEntradasEl = document.getElementById("total-entradas");
const totalSaidasEl = document.getElementById("total-saidas");
const mensagemSemTransacoes = document.getElementById("mensagem-sem-transacoes");
let chartInstance = null;

// ==================== AUTENTICAÇÃO ====================

function mostrarLogin() {
    appContainer.classList.add("hidden");
    loginSection.classList.remove("hidden");
}

function mostrarApp(usuario) {
    loginSection.classList.add("hidden");
    appContainer.classList.remove("hidden");
    usuarioLogadoEl.textContent = usuario.is_demo
        ? "👀 Conta demo (dados fictícios)"
        : `👤 ${usuario.username}`;
    carregarDados();
}

async function verificarSessao() {
    try {
        const response = await fetch(`${API_URL}/me`);
        if (response.ok) {
            mostrarApp(await response.json());
        } else {
            mostrarLogin();
        }
    } catch (error) {
        console.error("Erro ao verificar sessão:", error);
        mostrarLogin();
    }
}

async function fazerLogin(username, senha) {
    loginErro.classList.add("hidden");
    try {
        const response = await fetch(`${API_URL}/login`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ username, senha })
        });
        const resultado = await response.json();
        if (response.ok) {
            mostrarApp(resultado);
        } else {
            loginErro.textContent = resultado.erro || "Não foi possível entrar.";
            loginErro.classList.remove("hidden");
        }
    } catch (error) {
        console.error("Erro ao entrar:", error);
        loginErro.textContent = "Erro ao conectar com o servidor.";
        loginErro.classList.remove("hidden");
    }
}

formLogin.addEventListener("submit", (event) => {
    event.preventDefault();
    fazerLogin(
        document.getElementById("login-username").value.trim(),
        document.getElementById("login-senha").value
    );
});

document.getElementById("btn-demo").addEventListener("click", () => {
    fazerLogin("demo", "demo123");
});

document.getElementById("btn-logout").addEventListener("click", async () => {
    await fetch(`${API_URL}/logout`, { method: "POST" });
    mostrarLogin();
});

// ==================== INICIALIZAÇÃO ====================

document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("data").valueAsDate = new Date();
    verificarSessao();
});

// ==================== FUNÇÕES PRINCIPAIS ====================

/**
 * Carrega todas as transações e o resumo financeiro
 */
async function carregarDados() {
    await carregarResumo();
    await carregarTransacoes();
}

/**
 * Se a sessão caiu (401), volta pra tela de login.
 * Retorna true quando tratou o 401.
 */
function tratar401(response) {
    if (response.status === 401) {
        mostrarLogin();
        return true;
    }
    return false;
}

/**
 * Carrega o resumo financeiro (saldo, entradas, saídas)
 */
async function carregarResumo() {
    try {
        const response = await fetch(`${API_URL}/resumo`);
        if (tratar401(response)) return;
        const resumo = await response.json();

        saldoTotalEl.textContent = formatarMoeda(resumo.saldo);
        totalEntradasEl.textContent = formatarMoeda(resumo.total_entradas);
        totalSaidasEl.textContent = formatarMoeda(resumo.total_saidas);

        atualizarGrafico(resumo);
    } catch (error) {
        console.error("Erro ao carregar resumo:", error);
        alert("Erro ao carregar dados do servidor. Verifique se o backend está rodando.");
    }
}

/**
 * Carrega e exibe todas as transações na tabela
 */
async function carregarTransacoes() {
    try {
        const response = await fetch(`${API_URL}/transacoes`);
        if (tratar401(response)) return;
        const transacoes = await response.json();

        tabelaTransacoes.innerHTML = "";

        if (transacoes.length === 0) {
            mensagemSemTransacoes.style.display = "block";
        } else {
            mensagemSemTransacoes.style.display = "none";
            transacoes.forEach(transacao => {
                adicionarLinhaTabela(transacao);
            });
        }
    } catch (error) {
        console.error("Erro ao carregar transações:", error);
    }
}

/**
 * Escapa texto digitado pelo usuário antes de entrar no innerHTML,
 * pra descrição virar texto na tela, nunca código executável (XSS).
 */
function escaparHTML(texto) {
    const div = document.createElement("div");
    div.textContent = texto;
    return div.innerHTML;
}

/**
 * Adiciona uma linha na tabela de transações
 */
function adicionarLinhaTabela(transacao) {
    const linha = document.createElement("tr");

    const tipoClass = transacao.tipo === "entrada" ? "entrada" : "saida";
    const tipoTexto = transacao.tipo === "entrada" ? "Entrada" : "Saída";
    const valorFormatado = formatarMoeda(transacao.valor);
    const dataFormatada = formatarData(transacao.data);

    linha.innerHTML = `
        <td>${dataFormatada}</td>
        <td>${escaparHTML(transacao.descricao)}</td>
        <td>${escaparHTML(transacao.categoria)}</td>
        <td><span class="badge ${tipoClass}">${tipoTexto}</span></td>
        <td>${valorFormatado}</td>
        <td>
            <button class="btn-excluir" onclick="excluirTransacao(${transacao.id})">
                Excluir
            </button>
        </td>
    `;

    tabelaTransacoes.appendChild(linha);
}

/**
 * Adiciona uma nova transação via POST
 */
async function adicionarTransacao(event) {
    event.preventDefault();

    const dados = {
        descricao: document.getElementById("descricao").value,
        valor: parseFloat(document.getElementById("valor").value),
        tipo: document.getElementById("tipo").value,
        categoria: document.getElementById("categoria").value,
        data: document.getElementById("data").value
    };

    try {
        const response = await fetch(`${API_URL}/transacoes`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(dados)
        });
        if (tratar401(response)) return;

        const resultado = await response.json();

        if (response.ok) {
            alert("✅ " + resultado.mensagem);
            formTransacao.reset();
            document.getElementById("data").valueAsDate = new Date();
            carregarDados();
        } else {
            alert("❌ Erro: " + resultado.erro);
        }
    } catch (error) {
        console.error("Erro ao adicionar transação:", error);
        alert("Erro ao conectar com o servidor.");
    }
}

/**
 * Exclui uma transação via DELETE
 */
async function excluirTransacao(id) {
    if (!confirm("Tem certeza que deseja excluir esta transação?")) {
        return;
    }

    try {
        const response = await fetch(`${API_URL}/transacoes/${id}`, {
            method: "DELETE"
        });
        if (tratar401(response)) return;

        const resultado = await response.json();

        if (response.ok) {
            alert("✅ " + resultado.mensagem);
            carregarDados();
        } else {
            alert("❌ Erro: " + resultado.erro);
        }
    } catch (error) {
        console.error("Erro ao excluir transação:", error);
        alert("Erro ao conectar com o servidor.");
    }
}


// ==================== GRÁFICO (Chart.js) ====================

/**
 * Atualiza o gráfico de pizza com entradas e saídas
 */
function atualizarGrafico(resumo) {
    const ctx = document.getElementById("graficoFinanceiro").getContext("2d");

    // Destrói gráfico anterior se existir
    if (chartInstance) {
        chartInstance.destroy();
    }

    // Cria novo gráfico
    chartInstance = new Chart(ctx, {
        type: "doughnut",
        data: {
            labels: ["Entradas", "Saídas"],
            datasets: [{
                data: [resumo.total_entradas, resumo.total_saidas],
                backgroundColor: ["#48bb78", "#f56565"],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: "bottom",
                    labels: {
                        font: {
                            size: 14
                        }
                    }
                }
            }
        }
    });
}

// ==================== FUNÇÕES UTILITÁRIAS ====================

/**
 * Formata número como moeda brasileira (R$)
 */
function formatarMoeda(valor) {
    return valor.toLocaleString("pt-BR", {
        style: "currency",
        currency: "BRL"
    });
}

/**
 * Formata data no padrão brasileiro (DD/MM/AAAA)
 */
function formatarData(dataISO) {
    const [ano, mes, dia] = dataISO.split("-");
    return `${dia}/${mes}/${ano}`;
}

// ==================== EVENT LISTENERS ====================

formTransacao.addEventListener("submit", adicionarTransacao);
