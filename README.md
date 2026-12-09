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
