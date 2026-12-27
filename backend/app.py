"""
app.py - API Flask para Organização Financeira Pessoal
"""
import os
from datetime import date, timedelta
from functools import wraps

from flask import Flask, jsonify, request, send_from_directory, session
from flask_cors import CORS
from werkzeug.security import check_password_hash, generate_password_hash

from database import (
    add_transacao,
    apagar_transacoes_do_usuario,
    atribuir_transacoes_sem_dono,
    criar_usuario,
    delete_transacao,
    get_all_transacoes,
    get_resumo,
    get_usuario_por_id,
    get_usuario_por_username,
    init_db,
)

FRONTEND_DIR = os.path.join(os.path.dirname(__file__), '..', 'frontend')

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-apenas-local-troque-em-producao')
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    SESSION_COOKIE_SECURE=os.environ.get('COOKIE_SECURE') == '1',
)

# supports_credentials permite o navegador enviar o cookie de sessão
CORS(app, supports_credentials=True)

init_db()


def semear_usuarios():
    """Cria a conta demo e, se configurada, a conta do dono do app."""
    criar_usuario('demo', generate_password_hash('demo123'), is_demo=True)

    admin_username = os.environ.get('ADMIN_USERNAME')
    admin_password_hash = os.environ.get('ADMIN_PASSWORD_HASH')
    if admin_username and admin_password_hash:
        admin = criar_usuario(admin_username, admin_password_hash)
        atribuir_transacoes_sem_dono(admin['id'])


def resetar_demo(usuario_id):
    """Restaura a demo: apaga o que houver e repõe os dados fictícios."""
    apagar_transacoes_do_usuario(usuario_id)
    hoje = date.today()
    exemplos = [
        ('Salário', 3500, 'entrada', 'Salário', hoje - timedelta(days=20)),
        ('Aluguel', 1200, 'saida', 'Moradia', hoje - timedelta(days=18)),
        ('Mercado', 450.50, 'saida', 'Alimentação', hoje - timedelta(days=10)),
        ('Transporte', 180, 'saida', 'Transporte', hoje - timedelta(days=5)),
        ('Cinema', 60, 'saida', 'Lazer', hoje - timedelta(days=2)),
    ]
    for descricao, valor, tipo, categoria, data in exemplos:
        add_transacao(usuario_id, descricao, valor, tipo, categoria, data.isoformat())


def login_required(view):
    """Bloqueia a rota com 401 se não houver usuário logado na sessão."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        usuario_id = session.get('usuario_id')
        usuario = get_usuario_por_id(usuario_id) if usuario_id else None
        if not usuario:
            return jsonify({'erro': 'Login necessário'}), 401
        return view(usuario, *args, **kwargs)
    return wrapper


semear_usuarios()

# ==================== AUTENTICAÇÃO ====================

@app.route('/api/login', methods=['POST'])
def login():
    """POST /api/login - Confere usuário e senha e abre a sessão"""
    dados = request.get_json(silent=True) or {}
    username = str(dados.get('username', '')).strip()
    senha = str(dados.get('senha', ''))

    usuario = get_usuario_por_username(username)
    if not usuario or not check_password_hash(usuario['senha_hash'], senha):
        return jsonify({'erro': 'Usuário ou senha incorretos'}), 401

    session.clear()
    session['usuario_id'] = usuario['id']
    if usuario['is_demo']:
        resetar_demo(usuario['id'])
    return jsonify({'username': usuario['username'], 'is_demo': bool(usuario['is_demo'])})


@app.route('/api/logout', methods=['POST'])
def logout():
    """POST /api/logout - Encerra a sessão"""
    session.clear()
    return jsonify({'mensagem': 'Sessão encerrada'})


@app.route('/api/me', methods=['GET'])
@login_required
def me(usuario):
    """GET /api/me - Quem está logado (401 se ninguém)"""
    return jsonify({'username': usuario['username'], 'is_demo': bool(usuario['is_demo'])})


# ==================== API ENDPOINTS ====================

@app.route('/api/transacoes', methods=['GET'])
@login_required
def listar_transacoes(usuario):
    """GET /api/transacoes - Lista as transações do usuário logado"""
    return jsonify(get_all_transacoes(usuario['id']))


@app.route('/api/transacoes', methods=['POST'])
@login_required
def criar_transacao(usuario):
    """POST /api/transacoes - Cria uma nova transação"""
    dados = request.get_json(silent=True)

    if not dados:
        return jsonify({'erro': 'Dados não fornecidos'}), 400

    descricao = str(dados.get('descricao', '')).strip()
    valor = dados.get('valor')
    tipo = dados.get('tipo')
    categoria = str(dados.get('categoria', '')).strip()
    data = str(dados.get('data', ''))

    if not descricao:
        return jsonify({'erro': 'Descrição é obrigatória'}), 400

    if isinstance(valor, bool) or not isinstance(valor, (int, float)) or valor <= 0:
        return jsonify({'erro': 'Valor deve ser um número positivo'}), 400

    if tipo not in ['entrada', 'saida']:
        return jsonify({'erro': 'Tipo deve ser "entrada" ou "saida"'}), 400

    if not categoria:
        return jsonify({'erro': 'Categoria é obrigatória'}), 400

    if not data:
        return jsonify({'erro': 'Data é obrigatória'}), 400

    try:
        date.fromisoformat(data)
    except ValueError:
        return jsonify({'erro': 'Data deve estar no formato AAAA-MM-DD'}), 400

    novo_id = add_transacao(usuario['id'], descricao, valor, tipo, categoria, data)

    return jsonify({
        'mensagem': 'Transação criada com sucesso!',
        'id': novo_id
    }), 201


@app.route('/api/transacoes/<int:id_transacao>', methods=['DELETE'])
@login_required
def remover_transacao(usuario, id_transacao):
    """DELETE /api/transacoes/<id> - Remove uma transação do usuário"""
    sucesso = delete_transacao(id_transacao, usuario['id'])

    if sucesso:
        return jsonify({'mensagem': 'Transação removida com sucesso!'}), 200
    else:
        return jsonify({'erro': 'Transação não encontrada'}), 404


@app.route('/api/resumo', methods=['GET'])
@login_required
def obter_resumo(usuario):
    """GET /api/resumo - Retorna totais do usuário logado"""
    return jsonify(get_resumo(usuario['id']))


# ==================== FRONTEND ====================
# O Flask serve a tela também: um endereço só, e o cookie de sessão
# funciona sem malabarismo entre origens diferentes.

@app.route('/')
def index():
    return send_from_directory(FRONTEND_DIR, 'index.html')


@app.route('/<path:arquivo>')
def arquivos_frontend(arquivo):
    if arquivo.startswith('api/'):
        return jsonify({'erro': 'Rota não encontrada'}), 404
    return send_from_directory(FRONTEND_DIR, arquivo)


# ==================== INICIALIZAÇÃO ====================

if __name__ == '__main__':
    porta = int(os.environ.get('PORT', 5000))
    print('🚀 Servidor Flask iniciando...')
    print(f'📍 Acesse: http://localhost:{porta}')
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1', port=porta)
