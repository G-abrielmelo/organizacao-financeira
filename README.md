🇧🇷 **Português** · 🇺🇸 [English](README.en.md)

# 💰 Organização Financeira Pessoal

Sistema web para controle financeiro pessoal, com login, dashboard, gráfico e gestão de transações. Publicado no Railway com deploy automático a cada push na branch `main`.

**▶️ [Testar a demo ao vivo](https://organizacao-financeira-production-a213b18f.up.railway.app)**

Na tela de login, clique em **"Só quero conhecer: entrar na conta demo"** (usuário `demo`, senha `demo123`). A demo tem dados fictícios, permite criar e excluir transações e é restaurada a cada acesso. Como o plano gratuito dorme sem tráfego, o primeiro carregamento pode levar alguns segundos.

![Tela do dashboard na conta demo](docs/screenshot.png)

## Funcionalidades

- Login com sessão por cookie; senhas guardadas apenas como hash
- Conta demo pública com dados fictícios, isolada da conta pessoal
- Dashboard com saldo, total de entradas e total de saídas
- Gráfico de entradas × saídas (Chart.js)
- Criar, listar e excluir transações, com validação no backend
- Dados isolados por usuário: cada conta só vê e altera as próprias transações

## Tecnologias

- **Backend:** Python + Flask, servido em produção com gunicorn
- **Banco de dados:** SQLite em volume persistente
- **Frontend:** HTML5, CSS3 e JavaScript puro (sem framework), servido pelo próprio Flask
- **Gráficos:** Chart.js via CDN
- **Deploy:** Railway, a partir do GitHub
- **Testes:** `unittest` com o cliente de teste do Flask

## Estrutura do projeto

```
organizacao-financeira/
├── backend/
│   ├── app.py          # API Flask, autenticação e rotas
│   └── database.py     # Acesso ao SQLite (usuários e transações)
├── frontend/
│   ├── index.html      # Tela de login e dashboard
│   ├── style.css       # Estilos (variáveis CSS)
│   └── script.js       # Lógica da tela e chamadas à API
├── tests/
│   └── test_api.py     # Testes automatizados da API
├── docs/
│   └── screenshot.png  # Print usado neste README
├── requirements.txt    # Dependências Python
└── railpack.json       # Comando de início no Railway
```

## Como rodar localmente

Pré-requisito: Python 3.10 ou mais recente.

```powershell
git clone https://github.com/G-abrielmelo/organizacao-financeira.git
cd organizacao-financeira
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cd backend
python app.py
```

Abra http://localhost:5000 e entre pela conta demo. Para criar a conta pessoal local, defina as variáveis de ambiente `ADMIN_USERNAME` e `ADMIN_PASSWORD_HASH` (hash gerado com `werkzeug.security.generate_password_hash`) antes de iniciar o servidor.

## Testes

```powershell
python -m unittest discover tests -v
```

São 9 testes cobrindo criação, listagem, remoção, resumo, validações de entrada, rotas protegidas sem login (401), senha incorreta, isolamento entre usuários e a restauração da demo a cada login. Eles usam um banco SQLite temporário e não tocam nos dados reais.

## API

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/api/login` | Confere usuário e senha e abre a sessão |
| POST | `/api/logout` | Encerra a sessão |
| GET | `/api/me` | Retorna o usuário logado (401 se ninguém) |
| GET | `/api/transacoes` | Lista as transações do usuário logado |
| POST | `/api/transacoes` | Cria uma transação |
| DELETE | `/api/transacoes/<id>` | Remove uma transação do usuário logado |
| GET | `/api/resumo` | Retorna saldo, entradas e saídas do usuário |

Todas as rotas de transações e resumo exigem login e filtram pelo `usuario_id` da sessão.

## Decisões técnicas

- **Um serviço só:** o Flask serve o frontend e a API no mesmo endereço, então o cookie de sessão funciona sem malabarismo entre origens diferentes.
- **Isolamento no banco, não na tela:** toda consulta filtra por `usuario_id`, e o delete exige `id` e `usuario_id` juntos. A demo não consegue ver nem apagar dados da conta pessoal, mesmo conhecendo o id da transação.
- **Segredos fora do código:** `SECRET_KEY`, usuário e hash da senha do dono e o caminho do banco vêm de variáveis de ambiente. Em produção, o SQLite fica num volume persistente do Railway (`/data`), para os dados sobreviverem a redeploys.
- **Demo restaurada a cada login:** ao entrar na conta demo, as transações dela são apagadas e os exemplos são reinseridos. Cada visitante encontra a demo no mesmo estado, sem depender do que o anterior fez. O custo aceito é que dois visitantes simultâneos na demo interferem um no outro.
- **Validação no backend:** descrição, valor positivo, tipo, categoria e data no formato `AAAA-MM-DD` são conferidos na API, não só no formulário.

## O que eu aprendi

- Separar a API (`app.py`) do acesso ao banco (`database.py`) deixa o código organizado e fácil de testar.
- Hash de senha e sessão por cookie são o básico de autenticação que todo sistema com login precisa, e dá para implementar sem framework de autenticação.
- Publicar muda o jogo: ambiente de produção pede servidor de verdade (gunicorn), debug desligado, segredos em variáveis de ambiente e banco em armazenamento persistente.
- Testes com banco temporário permitem validar regras de negócio e segurança sem tocar nos dados reais.

## Licença

Projeto educacional, uso livre para estudos.

---

**Desenvolvido por Gabriel Pereira de Melo com Flask + Vanilla JS** 🚀
