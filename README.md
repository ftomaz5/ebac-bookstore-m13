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
