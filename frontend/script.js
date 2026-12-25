// ===========================================
// script.js - Lógica do Frontend (Fetch API)
// ===========================================

const API_URL = "http://localhost:5000/api";

// Elementos do DOM
const formTransacao = document.getElementById("form-transacao");
const tabelaTransacoes = document.getElementById("tabela-transacoes").querySelector("tbody");
const saldoTotalEl = document.getElementById("saldo-total");
const totalEntradasEl = document.getElementById("total-entradas");
const totalSaidasEl = document.getElementById("total-saidas");
const mensagemSemTransacoes = document.getElementById("mensagem-sem-transacoes");
let chartInstance = null;

// ==================== INICIALIZAÇÃO ====================

document.addEventListener("DOMContentLoaded", () => {
    // Define a data de hoje como padrão no formulário
    document.getElementById("data").valueAsDate = new Date();

    // Carrega os dados iniciais
    carregarDados();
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
 * Carrega o resumo financeiro (saldo, entradas, saídas)
 */
async function carregarResumo() {
    try {
        const response = await fetch(`${API_URL}/resumo`);
        const resumo = await response.json();

        // Atualiza os cards do dashboard
        saldoTotalEl.textContent = formatarMoeda(resumo.saldo);
        totalEntradasEl.textContent = formatarMoeda(resumo.total_entradas);
        totalSaidasEl.textContent = formatarMoeda(resumo.total_saidas);

        // Atualiza o gráfico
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
        const transacoes = await response.json();

        // Limpa a tabela
        tabelaTransacoes.innerHTML = "";

        // Mostra ou esconde mensagem de "sem transações"
        if (transacoes.length === 0) {
            mensagemSemTransacoes.style.display = "block";
        } else {
            mensagemSemTransacoes.style.display = "none";

            // Adiciona cada transação na tabela
            transacoes.forEach(transacao => {
                adicionarLinhaTabela(transacao);
            });
        }

    } catch (error) {
        console.error("Erro ao carregar transações:", error);
    }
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
        <td>${transacao.descricao}</td>
        <td>${transacao.categoria}</td>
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
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(dados)
        });

        const resultado = await response.json();

        if (response.ok) {
            alert("✅ " + resultado.mensagem);
            formTransacao.reset();
            document.getElementById("data").valueAsDate = new Date();
            carregarDados(); // Recarrega dashboard e tabela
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

        const resultado = await response.json();

        if (response.ok) {
            alert("✅ " + resultado.mensagem);
            carregarDados(); // Recarrega dashboard e tabela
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
