# Módulo 23: Bookstore no Render e PostgreSQL no Neon

Esta opção mantém o PostgreSQL e o deploy pelo GitHub Actions a partir da
`main`. A branch é local até a aprovação para publicar.

## Configuração após aprovação

1. Crie um projeto no plano gratuito do Neon. Copie a URL da conexão direta
   com SSL (`DATABASE_URL`) e guarde-a no Render; não envie o valor ao Git.
2. No Render, conecte somente o repositório do Bookstore. Use o Blueprint
   `render.yaml` na `main`, ou crie um Web Service Docker no plano Free
   com o mesmo comando e as mesmas variáveis do arquivo. A criação pode
   iniciar um primeiro deploy. Não adicione cartão nem mude para plano pago.
3. Confirme que o serviço aponta para `main` e que o Auto-Deploy do Render
   está desligado. Depois da criação, o GitHub Actions aciona os deploys.
4. No GitHub, use o ambiente `render-production`, restrito à branch `main`.
   Guarde nele o segredo `RENDER_DEPLOY_HOOK` (Settings > Deploy Hook do serviço).
   Ative a variável de repositório `RENDER_DEPLOY_ENABLED=true` somente depois
   de confirmar a configuração e a autorização de publicação.
5. Depois de uma atualização aprovada da `main`, confira os testes, o build e
   o job Deploy Render no GitHub; no Render, confirme que o commit está Live.
   Teste `/healthz/`, `/api/products/` e `/admin/login/` pelo endereço HTTPS.
   O job só solicita o deploy; a confirmação da publicação fica no Render.

O serviço gratuito do Render hiberna por inatividade. Use só dados de
demonstração e confira os limites dos dois planos antes de publicar.
