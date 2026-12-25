"""
app.py - API Flask para Organização Financeira Pessoal
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
from database import init_db, get_all_transacoes, add_transacao, delete_transacao, get_resumo

app = Flask(__name__)

# Habilita CORS para o frontend poder fazer requisições
CORS(app)

# Inicializa o banco de dados ao iniciar a aplicação
init_db()

# ==================== API ENDPOINTS ====================

@app.route('/api/transacoes', methods=['GET'])
def listar_transacoes():
    """GET /api/transacoes - Lista todas as transações"""
    transacoes = get_all_transacoes()
    return jsonify(transacoes)

@app.route('/api/transacoes', methods=['POST'])
def criar_transacao():
    """POST /api/transacoes - Cria uma nova transação"""
    dados = request.get_json()

    # Validação básica dos dados
    if not dados:
        return jsonify({'erro': 'Dados não fornecidos'}), 400

    descricao = dados.get('descricao', '').strip()
    valor = dados.get('valor')
    tipo = dados.get('tipo')
    categoria = dados.get('categoria', '').strip()
    data = dados.get('data', '')

    # Validações
    if not descricao:
        return jsonify({'erro': 'Descrição é obrigatória'}), 400

    if valor is None or not isinstance(valor, (int, float)) or valor <= 0:
        return jsonify({'erro': 'Valor deve ser um número positivo'}), 400

    if tipo not in ['entrada', 'saida']:
        return jsonify({'erro': 'Tipo deve ser "entrada" ou "saida"'}), 400

    if not categoria:
        return jsonify({'erro': 'Categoria é obrigatória'}), 400

    if not data:
        return jsonify({'erro': 'Data é obrigatória'}), 400

    try:
        from datetime import date
        date.fromisoformat(data)
    except ValueError:
        return jsonify({'erro': 'Data deve estar no formato AAAA-MM-DD'}), 400

    # Adiciona a transação
    novo_id = add_transacao(descricao, valor, tipo, categoria, data)

    return jsonify({
        'mensagem': 'Transação criada com sucesso!',
        'id': novo_id
    }), 201

@app.route('/api/transacoes/<int:id_transacao>', methods=['DELETE'])
def remover_transacao(id_transacao):
    """DELETE /api/transacoes/<id> - Remove uma transação"""
    sucesso = delete_transacao(id_transacao)

    if sucesso:
        return jsonify({'mensagem': 'Transação removida com sucesso!'}), 200
    else:
        return jsonify({'erro': 'Transação não encontrada'}), 404

@app.route('/api/resumo', methods=['GET'])
def obter_resumo():
    """GET /api/resumo - Retorna totais calculados"""
    resumo = get_resumo()
    return jsonify(resumo)

# ==================== INICIALIZAÇÃO ====================

if __name__ == '__main__':
    print("🚀 Servidor Flask iniciando...")
    print("📍 Acesse: http://localhost:5000")
    app.run(debug=True, port=5000)
