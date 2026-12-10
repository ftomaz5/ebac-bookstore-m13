# Módulo 23: deploy contínuo do Bookstore

O módulo usa uma aplicação **Heroku Cedar** e Heroku Postgres. Nenhum recurso é criado
só por adicionar estes arquivos. Verifique os custos antes de provisionar.

## Configuração no Heroku
- Selecione o buildpack de Python. O projeto usa o `poetry.lock` e Python 3.12.
- Anexe o PostgreSQL e mantenha o `DATABASE_URL` gerenciado pelo Heroku.
- Defina `DJANGO_SETTINGS_MODULE=bookstore.settings_production`,
  `DJANGO_ALLOWED_HOSTS` com o domínio real do app (sem https://), e
  `DJANGO_SECRET_KEY` com uma chave aleatória exclusiva. Não grave esses valores no Git.
- O build pode executar `collectstatic` com WhiteNoise. Na fase release, o Procfile
  aplica as migrações; depois, Gunicorn atende na porta atribuída pelo Heroku.

## GitHub Actions
- Depois de revisadas, as mudanças que compõem o Bookstore devem estar na `main`.
  O primeiro deploy deve usar essa mesma branch; não use force push no Heroku.
- Crie o ambiente `heroku-production` no GitHub e restrinja-o à branch `main`.
  Nele, salve a variável `HEROKU_APP_NAME` e o segredo `HEROKU_API_KEY` de uma
  conta com acesso ao app. Nunca cole o segredo no workflow ou no terminal compartilhado.
- Só quando estiver pronto para publicar, configure a variável **do repositório**
  `HEROKU_DEPLOY_ENABLED` com o valor `true`.
- O job de deploy só roda em push na `main` e depois que os testes e o build passam.
  O job não roda por abertura ou atualização de pull request.
- Após o primeiro deploy, abra `https://DOMINIO-DO-APP/admin/login/` e confira a aba Actions.
