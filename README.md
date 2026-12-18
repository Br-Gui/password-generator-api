## Gerador de Senhas HTTP com Avaliação de Força

Este projeto implementa uma API HTTP simples em Python para geração de senhas seguras e avaliação da sua força com base em critérios de complexidade. A API permite a personalização do tamanho da senha e dos tipos de caracteres (maiúsculas, minúsculas, números e símbolos) por meio de parâmetros na requisição.

Cada pedido gera uma senha com o módulo `secrets` do Python e inclui ao menos um caractere de cada grupo selecionado.

Ideal para integração em sistemas que necessitam de geração automatizada de senhas fortes com alta performance e flexibilidade.

## Funcionalidades

- **Geração de senhas seguras** (personalizáveis)
- **Avaliação da força da senha** (fraca, média ou forte)
- **API HTTP simples** (endpoint `/genpas`)
- **Resposta em JSON** com senha, força, cor e data/hora de geração


## Requisitos

- Python 3.7 ou superior


## Instalação

Baixe o código e abra a pasta do projeto. Mantenha `Main.py` e `senhas.py` juntos.

## Como Executar

Para testes locais, restrinja o servidor à interface de loopback.

```bash
python3 -B -c 'from Main import PasswordHandler, ThreadingHTTPServer; ThreadingHTTPServer(("127.0.0.1",5000),PasswordHandler).serve_forever()'
```

O comando acima atende somente em `127.0.0.1:5000`. Executar `Main.py` diretamente faz o servidor escutar em todas as interfaces. Use essa opção apenas em rede isolada, sem publicar a porta do contêiner. O servidor integrado não exige autenticação e usa HTTP sem criptografia.

## Uso da API

### Endpoint

```
POST /genpas
Content-Type: application/json
```


### Corpo da Requisição (JSON)

| Parâmetro | Tipo | Obrigatório | Padrão | Descrição |
| :-- | :-- | :-- | :-- | :-- |
| tamanho | int | Não | 12 | Tamanho da senha (mínimo 4, máximo 9999) |
| incluir_maiusculas | bool | Não | true | Incluir letras maiúsculas |
| incluir_minusculas | bool | Não | true | Incluir letras minúsculas |
| incluir_numeros | bool | Não | true | Incluir números |
| incluir_simbolos | bool | Não | true | Incluir símbolos especiais |

#### Exemplo

```json
{
  "tamanho": 16,
  "incluir_maiusculas": true,
  "incluir_minusculas": true,
  "incluir_numeros": true,
  "incluir_simbolos": false
}
```


### Resposta (JSON)

```json
{
  "senha": "aSenhaGerada1234",
  "forca": "Média",
  "cor": "orange",
  "valor": 60,
  "gerada_em": "26/06/2025 14:48:00",
  "cached": false
}
```

- **senha**: A senha gerada
- **forca**: Nível da senha (Fraca, Média, Forte)
- **cor**: Cor indicativa (red, orange, green)
- **valor**: Score de força (30, 60, 100)
- **gerada_em**: Data/hora da geração
- **cached**: Sempre `false`, mantido por compatibilidade


## Observações

- O endpoint retorna erro 400 para parâmetros inválidos.
- A API envia `Cache-Control: no-store` e não reutiliza senhas.
- O corpo JSON aceita até 16 KiB. Requisições maiores recebem HTTP 413.
- Execute os testes com `python3 -m unittest -v`.

- Envie `Content-Type: application/json` e um único `Content-Length`. Outros tipos de conteúdo recebem HTTP 415. Campos desconhecidos ou repetidos recebem HTTP 400.

## Como a senha é gerada

A API sorteia cada caractere com a mesma probabilidade e descarta a senha inteira se faltar algum grupo solicitado. Assim, todas as senhas válidas para a mesma configuração têm a mesma chance de sair.

A classificação de força considera apenas comprimento e variedade de caracteres. O servidor HTTP integrado é indicado para desenvolvimento local. Use HTTPS para proteger as senhas em trânsito em uma implantação real.

## Desenvolvimento

- `senhas.py` contém as regras de geração e classificação. Execute `python3 -m unittest -v test_senhas` para testá-las sem abrir uma porta.
- `Main.py` trata as requisições HTTP. Execute `python3 -m unittest -v test_main` para testar a API em uma porta temporária.

Em `/genpas`, GET, HEAD, PUT, PATCH, DELETE e OPTIONS recebem HTTP 405 com `Allow: POST`. A API rejeita cabeçalhos Content-Length duplicados com HTTP 400 e Content-Type duplicados com HTTP 415. Se a leitura do corpo ficar 10 segundos sem receber dados, o servidor responde com HTTP 408.

## Como testar passo a passo

### 1. Prepare o terminal

Na raiz do projeto, confira a versão do Python e execute a suíte. Não é preciso instalar pacotes nem iniciar a API para os testes automatizados.

```bash
python3 --version
python3 -m unittest -v
```

Confira se aparecem `Ran 10 tests` e `OK`. As linhas HTTP com códigos 4xx são esperadas nos testes de entradas inválidas.

### 2. Inicie a API para os testes manuais

```bash
python3 -B -c 'from Main import PasswordHandler, ThreadingHTTPServer; ThreadingHTTPServer(("127.0.0.1",5000),PasswordHandler).serve_forever()'
```

Mantenha esse terminal aberto. Se a API já estiver rodando na porta 5000, use a instância existente.

### 3. Gere uma senha em outro terminal

```bash
curl -i -H 'Content-Type: application/json' -d '{"tamanho":16}' http://127.0.0.1:5000/genpas
```

Espere HTTP 200, o cabeçalho `Cache-Control: no-store` e um JSON com uma senha de 16 caracteres, `forca` igual a `Forte` e `cached` igual a `false`. A senha aparece no terminal. Use-a apenas para teste.

### 4. Confira o tratamento de erros

```bash
curl -i -H 'Content-Type: application/json' -d '{"tamanho":3}' http://127.0.0.1:5000/genpas
```

Espere HTTP 400 e um JSON com o campo `error` indicando o intervalo de 4 a 9999. Se iniciou o servidor no passo 2, encerre-o com Ctrl+C no primeiro terminal.
