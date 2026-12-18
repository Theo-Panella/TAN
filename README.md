# TAN — Consumer de logs

Consumer em Python que lê lotes de logs já parseados de uma fila do RabbitMQ e monta uma **ficha por IP de origem**, com quantas vezes cada pattern apareceu. A ficha é a base para correlacionar eventos de um mesmo atacante.

## Como rodar

Dependências:

```bash
pip install aio-pika python-dotenv
```

Crie um `.env` na raiz. Se ele não existir, o programa pergunta os valores na primeira execução.

```env
ADDR_RABBITMQ    = "127.0.0.1"
USUARIO_RABBITMQ = "usuario"
PASSWD_RABBITMQ  = "senha"
PATH_FICHA_JSON  = "ficha.json"
```

O arquivo da ficha precisa existir antes de rodar. Para começar do zero, crie um `ficha.json` contendo `{}`.

```bash
python consumer.py
```

O consumer lê a fila `openssh` (durable).

## Formato da ficha

```json
{
    "173.234.31.186": {
        "patterns_encontrados": {
            "InvalidUser": {
                "Servidor_acessado": "LabSZ",
                "Usuario_usado": ["webmaster"],
                "Ocorrencias": 48
            }
        }
    }
}
```

A chave é `campos.ip` ou, se ele não existir, `campos.rhost`. `Servidor_acessado` guarda o valor do **primeiro** evento daquele pattern. `Usuario_usado` lista todos os usuários distintos tentados, na ordem em que apareceram. Quando um evento chega sem usuário, a lista recebe `"Null user for this operation"`, porque isso também faz parte do padrão de ataque: no `PamAuthFailure`, por exemplo, indica tentativa com um usuário que não existe no sistema.

## Estado atual

Conferido contra os 24 arquivos de log do OpenSSH: 99 de 100 pares (IP, pattern) batem exatamente. O único que diverge é o caso da última linha, descrito no TODO.

## TODO

### Integridade dos dados
- [ ] **Mesmo atacante em duas fichas, uma por IP e outra por hostname.** Isso acontece quando o `rhost` vem como nome, por exemplo `5.36.59.76` e `5.36.59.76.dynamic-dsl-ip.omantel.net.om`. É preciso normalizar a chave, extraindo o IP do hostname ou guardando o hostname em um campo separado.

### Modelo da ficha (correlação)
- [x] Guardar **todos os usuários** tentados por pattern, não só o primeiro. O `187.141.143.180`, por exemplo, tentou 24 usuários.
- [ ] Adicionar `Ocorrencias_sem_usuario` em cada pattern. Hoje o `"Null user for this operation"` entra na lista uma vez só: mostra que houve tentativa sem usuário, mas não quantas. Com o contador, dá para ver a proporção de tentativas com usuários inexistentes e com contas reais. No `PamAuthFailure` do `103.99.0.122`, por exemplo, o atacante misturou os dois tipos (`root`, `uucp`, `sshd`, `ftp`), e essa proporção ajuda a caracterizar o padrão de ataque.
- [ ] Adicionar `primeira_vez` e `ultima_vez` para permitir regras com janela de tempo.
- [ ] Escrever as primeiras regras: brute force, enumeração de usuários e login aceito depois de várias falhas.

### Robustez
- [ ] Tratar `ficha.json` inexistente, começando com `{}` em vez de quebrar ao iniciar.
- [ ] Escrita atômica da ficha: gravar em um arquivo temporário e depois usar `os.replace`, para não corromper o JSON se o processo cair durante a escrita.
- [ ] Trocar o `except Exception: print(error)` por `logging.exception`, ou deixar o erro estourar, para não esconder bugs.

### Desempenho / escala
- [ ] Com mais de um consumer, o estado em memória fica dividido entre eles. Nesse caso, rotear as mensagens por IP ou mover o estado para Redis ou SQLite.
