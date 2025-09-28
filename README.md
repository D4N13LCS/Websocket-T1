# FastAPI Chat Mínimo + MongoDB Atlas

Um chat mínimo construído com **FastAPI**, **WebSockets**, e **MongoDB Atlas**.  
Permite criar salas de chat, enviar mensagens em tempo real e consultar histórico via REST.

---

## Tecnologias utilizadas

- Python ≥ 3.10
- FastAPI
- Motor (driver assíncrono para MongoDB)
- Pydantic (validação de dados)
- WebSockets
- MongoDB Atlas (banco de dados)

---

## Estrutura do projeto

```bash

app/
├─ main.py # Inicialização do FastAPI e rotas
├─ config.py # Configurações do projeto (.env)
├─ database.py # Conexão e helpers do MongoDB
├─ models.py # Modelos Pydantic (entrada e saída de mensagens)
├─ ws_manager.py # Gerencia conexões WebSocket por sala
├─ routes/
│ ├─ messages.py # Rotas REST de mensagens
│ └─ rooms.py # Rotas WebSocket por sala
└─ static/
└─ index.html # Cliente web mínimo

```


---

## Configuração do ambiente

1. Crie um **cluster gratuito no MongoDB Atlas**:  
   [https://cloud.mongodb.com](https://cloud.mongodb.com)

2. Em **Database Access**, crie um usuário e senha.

3. Em **Network Access**, libere seu IP (ou use `0.0.0.0/0` para testes).

4. Copie a **Connection String** (`mongodb+srv://usuario:senha@cluster.mongodb.net`).

5. Crie um arquivo `.env` na raiz do projeto contendo a seguinte variável:
<code>MONGO_URL=cole_sua_string_aqui</code>

6. Crie um ambiente virtual e instale dependências:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / Mac
source .venv/bin/activate

pip install -r requirements.txt

```

## Executando o projeto
1. <code>uvicorn app.main:app --reload</code>

2. Acesse o cliente web: http://localhost:8000

### Endpoints principais

| Método | Endpoint | Descrição |
|--------|---------|-----------|
| GET | `/messages/rooms/{room}/messages?limit=20&before_id=...` | Retorna histórico de mensagens de uma sala, ordenadas cronologicamente. |
| POST | `/messages/rooms/{room}/messages` | Envia uma mensagem para a sala. Mensagens vazias não são aceitas. |
| WS | `ws://localhost:8000/ws/{room}` | Conexão WebSocket para enviar e receber mensagens em tempo real. |

#### Exemplo GET:

```bash
curl http://localhost:8000/messages/rooms/geral/messages

```
Exemplo resposta GET:

```bash
{
  "items": [
    {
      "_id": "653b2f4e1a2b4e5c7f8d9a0b",
      "room": "geral",
      "username": "Joao",
      "content": "Olá!",
      "created_at": "2025-09-28T15:20:30Z"
    }
  ],
  "next_cursor": "653b2f4e1a2b4e5c7f8d9a0b"
}

```

### Exemplo POST:

```bash
curl -X POST http://localhost:8000/messages/rooms/geral/messages \
  -H "Content-Type: application/json" \
  -d '{"username":"Joao","content":"Olá"}'
```

#### Exemplo resposta POST:
```bash
{
  "_id": "653b2f4e1a2b4e5c7f8d9a0b",
  "room": "geral",
  "username": "Joao",
  "content": "Olá",
  "created_at": "2025-09-28T15:20:30Z"
}
```

### WebSocket

- Enviar JSON:

```bash

{
  "username": "Joao",
  "content": "Olá!"
}
```

#### Possíveis respostas:

```bash

{
  "type": "history",
  "items": "[ ... ]"
}

```

```bash
{
  "type": "message",
  "item": { ... }
}

```

```bash
{
  "type": "error",
  "detail": "Message content cannot be empty"
}

```

## Cliente Web

Arquivo: <strong> app/static/index.html</strong>

Funcionalidades:

- Conectar a uma sala e definir username

- Enviar mensagens em tempo real

- Exibir histórico e novas mensagens

- Mostrar erros (mensagens vazias, payload inválido) diretamente na tela

## Boas práticas e validações

- Mensagens vazias não são enviadas e retornam erro (type: error).

- Validação de tamanho de username (≤50) e conteúdo (1–1000 caracteres).

- Histórico ordenado cronologicamente.

- WebSocket gerencia salas e desconecta automaticamente clientes inativos.

## Observações

- O banco cria automaticamente a coleção messages na primeira mensagem.

- O frontend é apenas um cliente mínimo, qualquer outro WebSocket client pode ser usado.

- Recomendado Python ≥ 3.10 para suportar tipagem moderna e Pydantic Settings.