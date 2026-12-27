"""Testes automatizados da API.

Usam o cliente de teste do Flask com um banco SQLite temporário,
sem tocar no banco real. Para rodar:

    python -m unittest discover tests -v
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

# Banco temporário e conta de teste ANTES de importar a aplicação.
_tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp.close()
os.environ["FINANCEIRO_DB"] = _tmp.name
os.environ["SECRET_KEY"] = "segredo-de-teste"
os.environ["ADMIN_USERNAME"] = "gabriel"
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from werkzeug.security import generate_password_hash  # noqa: E402

os.environ["ADMIN_PASSWORD_HASH"] = generate_password_hash("senha-teste")

from app import app, semear_usuarios  # noqa: E402
import database  # noqa: E402


class TestAPI(unittest.TestCase):
    def setUp(self):
        # Banco limpo e usuários semeados a cada teste.
        if os.path.exists(_tmp.name):
            os.remove(_tmp.name)
        database.init_db()
        semear_usuarios()
        self.client = app.test_client()
        self.login("gabriel", "senha-teste")

    def login(self, username, senha):
        return self.client.post(
            "/api/login", json={"username": username, "senha": senha}
        )

    def criar(self, **sobrescrever):
        dados = {
            "descricao": "Mercado",
            "valor": 450.50,
            "tipo": "saida",
            "categoria": "Alimentação",
            "data": "2026-12-07",
        }
        dados.update(sobrescrever)
        return self.client.post("/api/transacoes", json=dados)

    def test_criar_e_listar_transacao(self):
        resposta = self.criar()
        self.assertEqual(resposta.status_code, 201)
        lista = self.client.get("/api/transacoes").get_json()
        self.assertEqual(len(lista), 1)
        self.assertEqual(lista[0]["descricao"], "Mercado")

    def test_resumo_calcula_saldo(self):
        self.criar(descricao="Salário", valor=3000, tipo="entrada", categoria="Salário")
        self.criar()
        resumo = self.client.get("/api/resumo").get_json()
        self.assertEqual(resumo["total_entradas"], 3000)
        self.assertEqual(resumo["total_saidas"], 450.50)
        self.assertEqual(resumo["saldo"], 2549.50)

    def test_remover_transacao(self):
        novo_id = self.criar().get_json()["id"]
        resposta = self.client.delete(f"/api/transacoes/{novo_id}")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(self.client.get("/api/transacoes").get_json(), [])

    def test_remover_inexistente_retorna_404(self):
        self.assertEqual(self.client.delete("/api/transacoes/999").status_code, 404)

    def test_validacoes(self):
        casos = [
            {"descricao": ""},          # descrição vazia
            {"valor": 0},               # valor zero
            {"valor": -10},             # valor negativo
            {"valor": "abc"},           # valor não numérico
            {"tipo": "gasto"},          # tipo inválido
            {"categoria": ""},          # categoria vazia
            {"data": ""},               # data vazia
            {"data": "07/12/2026"},     # data fora do formato AAAA-MM-DD
        ]
        for caso in casos:
            with self.subTest(caso=caso):
                self.assertEqual(self.criar(**caso).status_code, 400)

    def test_sem_login_retorna_401(self):
        self.client.post("/api/logout")
        self.assertEqual(self.client.get("/api/transacoes").status_code, 401)
        self.assertEqual(self.client.get("/api/resumo").status_code, 401)
        self.assertEqual(self.client.get("/api/me").status_code, 401)

    def test_senha_errada_retorna_401(self):
        self.client.post("/api/logout")
        resposta = self.login("gabriel", "senha-errada")
        self.assertEqual(resposta.status_code, 401)

    def test_demo_nao_ve_nem_apaga_transacao_de_outro_usuario(self):
        novo_id = self.criar(descricao="Gasto pessoal do Gabriel").get_json()["id"]

        self.client.post("/api/logout")
        self.login("demo", "demo123")

        descricoes = [
            t["descricao"] for t in self.client.get("/api/transacoes").get_json()
        ]
        self.assertNotIn("Gasto pessoal do Gabriel", descricoes)
        resposta = self.client.delete(f"/api/transacoes/{novo_id}")
        self.assertEqual(resposta.status_code, 404)

    def test_demo_e_restaurada_a_cada_login(self):
        self.client.post("/api/logout")
        self.login("demo", "demo123")
        exemplos = self.client.get("/api/transacoes").get_json()
        self.assertEqual(len(exemplos), 5)

        # Bagunça a demo: cria uma transação e exclui um exemplo.
        self.criar(descricao="Bagunça do visitante", valor=999)
        self.client.delete(f"/api/transacoes/{exemplos[0]['id']}")

        # No próximo login, volta exatamente aos 5 exemplos.
        self.client.post("/api/logout")
        self.login("demo", "demo123")
        descricoes = sorted(
            t["descricao"] for t in self.client.get("/api/transacoes").get_json()
        )
        self.assertEqual(
            descricoes,
            ["Aluguel", "Cinema", "Mercado", "Salário", "Transporte"],
        )
        resumo = self.client.get("/api/resumo").get_json()
        self.assertEqual(resumo["saldo"], 1609.50)


if __name__ == "__main__":
    unittest.main()
