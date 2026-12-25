# 💰 Organização Financeira Pessoal

Sistema web simples para controle financeiro pessoal com dashboard, gráfico e gestão de transações.

## 🛠️ Tecnologias

- **Frontend:** HTML5, CSS3, JavaScript (Vanilla ES6+)
- **Backend:** Python + Flask
- **Banco de Dados:** SQLite
- **Gráficos:** Chart.js (CDN)

## 📁 Estrutura do Projeto

```
organizacao-financeira/
│
├── backend/
│   ├── app.py              # API Flask
│   ├── database.py         # Funções de banco de dados
│   └── requirements.txt    # Dependências Python
│
├── frontend/
│   ├── index.html          # Página principal
│   ├── style.css           # Estilização
│   └── script.js           # Lógica JavaScript
│
└── README.md
```

## 🚀 Como Rodar o Projeto

### Passo 1: Instalar Python

Certifique-se de ter o Python 3.8+ instalado:
- Baixe em: https://www.python.org/downloads/

### Passo 2: Instalar Dependências do Backend

Abra o terminal na pasta `backend`:

```bash
cd backend
pip install -r requirements.txt
```

### Passo 3: Iniciar o Servidor Backend

Na mesma pasta `backend`, execute:

```bash
python app.py
```

Você verá:
```
🚀 Servidor Flask iniciando...
📍 Acesse: http://localhost:5000
✅ Banco de dados inicializado!
```

**Mantenha este terminal aberto!**

### Passo 4: Abrir o Frontend

Abra o arquivo `frontend/index.html` no seu navegador:

- **Opção 1:** Dê dois cliques no arquivo `index.html`
- **Opção 2:** Arraste o arquivo para uma aba do navegador
- **Opção 3:** Use um servidor local (recomendado para desenvolvimento)

Se usar VS Code, instale a extensão "Live Server" e clique em "Go Live" com o `index.html` aberto.

## 📋 Funcionalidades

### Dashboard
- ✅ Saldo Total
- ✅ Total de Entradas (Receitas)
- ✅ Total de Saídas (Despesas)
- ✅ Gráfico visual (Chart.js)

### Gestão de Transações
- ✅ Adicionar nova transação (Descrição, Valor, Tipo, Categoria, Data)
- ✅ Listar transações recentes em tabela
- ✅ Excluir transação

### API Endpoints

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/transacoes` | Lista todas as transações |
| POST | `/api/transacoes` | Cria nova transação |
| DELETE | `/api/transacoes/<id>` | Remove transação |
| GET | `/api/resumo` | Retorna totais calculados |

## 🎨 Categorias Disponíveis

- Salário
- Alimentação
- Transporte
- Lazer
- Moradia
- Saúde
- Educação
- Outros

## 🔧 Desenvolvimento

### Backend (Flask)

O arquivo `app.py` configura:
- Servidor Flask com CORS habilitado
- 4 endpoints RESTful
- Inicialização automática do SQLite

O arquivo `database.py` contém:
- Funções para CRUD de transações
- Cálculo de resumo financeiro

### Frontend

O arquivo `script.js` implementa:
- Fetch API para consumir endpoints
- Atualização dinâmica sem recarregar página
- Gráfico Chart.js atualizado em tempo real

## 📝 Exemplo de Uso

1. **Adicionar Salário:**
   - Descrição: "Salário Mensal"
   - Valor: 5000
   - Tipo: Entrada
   - Categoria: Salário
   - Data: (hoje)

2. **Adicionar Despesa:**
   - Descrição: "Aluguel"
   - Valor: 1500
   - Tipo: Saída
   - Categoria: Moradia
   - Data: (hoje)

3. **Visualizar:**
   - Dashboard atualiza automaticamente
   - Gráfico mostra proporção entrada/saída
   - Tabela lista todas as transações

## ⚠️ Solução de Problemas

### "Erro ao conectar com o servidor"

- Verifique se o backend está rodando (`python app.py`)
- Confirme que está acessando `http://localhost:5000`
- Verifique se o CORS está habilitado no Flask

### Banco de dados não cria

- O SQLite cria o arquivo `financeiro.db` automaticamente na primeira execução
- O arquivo será criado na pasta `backend/`

### Frontend não carrega dados

- Abra o Console do navegador (F12) para ver erros
- Verifique se a URL da API está correta no `script.js`

## 🧪 Testes automatizados

A API tem testes automatizados com o cliente de teste do Flask e um
banco SQLite temporário, cobrindo criação, listagem, remoção, cálculo
do resumo e as validações de entrada:

```bash
cd backend
pip install -r requirements.txt
python -m unittest discover ../tests -v
```

## 💡 O que eu aprendi

- Separar a API (`app.py`) do acesso ao banco (`database.py`) deixa o
  código organizado e fácil de testar.
- Validar os dados no backend, e não só no formulário, evita registros
  inválidos mesmo quando a requisição não vem da tela.
- Testes com banco temporário permitem validar as regras sem tocar nos
  dados reais.

## 📄 Licença

Projeto educacional - uso livre para estudos.

---

**Desenvolvido por Gabriel Pereira de Melo com Flask + Vanilla JS** 🚀
