# ebac-bookstore-m13

## Modulo 16: paginacao e depuracao local

As listagens de categorias, produtos e pedidos retornam 5 itens por pagina.
Use os campos "next" e "previous" para navegar. Tambem e possivel pedir ate
10 itens por pagina. Exemplo: /api/products/?page=2&page_size=10.

Para executar localmente no PowerShell:

~~~powershell
poetry install --with dev
poetry run python manage.py migrate
poetry run python manage.py test
$env:BOOKSTORE_DEBUG_TOOLBAR = "1"
poetry run python manage.py runserver 127.0.0.1:8002
~~~

Abra http://127.0.0.1:8002/api/products/ no navegador para ver a API e a
barra de depuracao na resposta HTML. A barra fica desativada por padrao
e deve ser usada apenas localmente, nunca em producao.


## Modulo 17: autenticacao por token

A consulta em /api/products/ continua publica. Para /api/orders/, aplique as
migracoes e gere um token para um usuario local existente:

~~~powershell
poetry run python manage.py migrate
poetry run python manage.py drf_create_token NOME_DO_USUARIO
~~~

No cliente da API, envie o cabecalho Authorization com o valor Token SEU_TOKEN.
Cada usuario lista e acessa apenas seus pedidos. Pedidos antigos sem dono sao
preservados no banco, mas nao aparecem na API. Nao publique tokens reais.
Use HTTPS fora do ambiente local.

Rode poetry run python manage.py test para verificar as permissoes e a paginacao.

## Modulo 19: Bookstore no Docker

Na raiz do projeto, com o Docker Desktop em execucao:

~~~powershell
docker build -t ebac-bookstore-m19:1.0 .
docker run --rm -p 127.0.0.1:8003:8000 ebac-bookstore-m19:1.0
~~~

Abra http://127.0.0.1:8003/api/products/ para consultar produtos sem login.
O container aplica as migracoes ao iniciar, usa SQLite dentro do proprio
container e descarta esse banco quando removido. E um ambiente de estudo:
nao exponha o servidor de desenvolvimento na internet.

Para rodar os testes dentro da imagem:

~~~powershell
docker run --rm ebac-bookstore-m19:1.0 python manage.py test
~~~

Referencia: [Dockerfile para EBAC](https://gist.github.com/havokkmorands/b96edb3a81d836d6bd4926511a1742b3).
A imagem usa Python 3.12 para respeitar a faixa definida no pyproject.toml.

## Modulo 20: Bookstore e PostgreSQL com Docker Compose

Na raiz do projeto, crie um arquivo .env (nao versionado) usando o modelo:

~~~powershell
Copy-Item .env.example .env
notepad .env
docker compose up --build -d --wait
~~~

Preencha POSTGRES_PASSWORD com uma senha local antes de executar o Compose.
Abra http://127.0.0.1:8004/api/products/ (ou a porta em BOOKSTORE_PORT).
O Bookstore aplica as migracoes ao iniciar, depois que o PostgreSQL estiver
pronto. O banco nao publica porta no Windows, e o volume postgres_data
preserva os dados quando o ambiente e desligado.

~~~powershell
docker compose exec web python manage.py test
docker compose down
~~~

Sem POSTGRES_HOST, a execucao isolada (Modulo 19) continua usando SQLite.
A configuracao do Compose e para desenvolvimento local.

## Modulo 21: rede dedicada no Docker Compose

Os servicos web e db usam a rede bridge bookstore_net, criada pelo Compose.
O Bookstore encontra o PostgreSQL pelo nome db, sem depender de um IP fixo.
A porta do PostgreSQL continua sem publicacao no host.

Com os servicos iniciados como no modulo anterior, confira a rede e rode os testes:

~~~powershell
docker compose config --networks
docker compose exec web python manage.py test
~~~

## Modulo 22: integracao continua no GitHub Actions

Ao abrir ou atualizar um pull request, a integracao continua valida
o Django e as migracoes, roda os testes com SQLite, gera cobertura
e constroi a imagem do Bookstore sem publica-la. O arquivo coverage.xml
fica disponivel no artefato cobertura-bookstore da execucao no GitHub.

Em um workflow separado, o Ruff analisa o Python e mostra problemas
como anotacoes no GitHub. A revisao automatica ajuda a revisao humana,
mas nao a substitui. Nenhum workflow precisa de segredos do repositorio.

A aula tambem demonstra o [CodeFactor](https://docs.codefactor.io/common-tasks/pull-requests/).
Ele e uma integracao externa: para usar suas verificacoes no PR, o dono precisa
conectar e autorizar somente este repositorio. Nao esta habilitado por estes
arquivos. O Ruff ja fornece verificacoes sem conectar a conta a outro servico.
O relatorio de cobertura tambem fica no GitHub, sem envio ao Codecov.

~~~powershell
poetry install --with dev
poetry run python -m pip install coverage==7.18.0 ruff==0.17.6
poetry run python -m ruff check --select E4,E7,E9,F .
poetry run python -m coverage run --source=bookstore,catalog,order,product --omit='*/migrations/*,*/test*.py,*/tests.py' manage.py test
poetry run python -m coverage report
poetry run python -m coverage xml
~~~
