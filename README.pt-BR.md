<div align="center">

# MaricaCity

**Um guia de turismo em três idiomas para Maricá, no litoral do Rio de Janeiro.**

Visitantes descobrem lugares e eventos em português, inglês ou espanhol. A comunidade
sugere novos lugares, e a moderação decide o que vai ao ar.

[![PR Checks](https://github.com/GabrielaPeroni/marica-city/actions/workflows/pr-checks.yml/badge.svg?branch=main)](https://github.com/GabrielaPeroni/marica-city/actions/workflows/pr-checks.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Django 5.2](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)](https://www.djangoproject.com)
[![Licença MIT](https://img.shields.io/badge/Licença-MIT-lightgrey)](./LICENSE)

**[Ver o site](https://marica-city.vercel.app)** · [Documentação](#documentação) · [English](./README.md)

<a href="https://marica-city.vercel.app"><img src="docs/screenshots/landing.webp" alt="Página inicial do MaricaCity" width="100%"></a>

</div>

## Sobre

O MaricaCity é uma aplicação full stack em Django, projetada e desenvolvida por
[Gabriela Peroni](https://github.com/GabrielaPeroni), do banco de dados à interface.
Começou como projeto acadêmico
([versão 1](https://github.com/GabrielaPeroni/Marica-City-v1)). Esta segunda versão é
uma reescrita completa, com foco em estrutura de código, testes, deploy e qualidade do
front-end.

## Funcionalidades

- **Envios com moderação.** Membros enviam lugares com fotos. A moderação aprova,
  rejeita ou pede mudanças, e cada decisão fica no histórico.
- **Avaliações e favoritos.** Uma nota por membro e lugar. Os favoritos mudam na hora e
  sincronizam com o servidor em segundo plano.
- **Crawler de eventos.** Lê as publicações da Prefeitura, extrai datas e locais e monta
  uma fila para a equipe revisar antes de publicar.
- **Três idiomas.** Português, inglês e espanhol, na interface e no conteúdo. As
  traduções do DeepL ficam salvas, então nenhuma visita espera por uma API externa.
- **Contas verificadas.** Um código de 6 dígitos por e-mail confirma cada cadastro e
  recuperação de senha.
- **Painel administrativo.** Fila de aprovação, triagem de eventos, papéis de usuário e
  tendências semanais.

## Telas

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/explore.webp" alt="Página Explorar com busca, ordenação e filtros por categoria"></td>
    <td width="50%"><img src="docs/screenshots/place-detail.webp" alt="Página de um lugar com descrição, nota e avaliações"></td>
  </tr>
  <tr>
    <td align="center">Explorar lugares</td>
    <td align="center">Detalhes e avaliações</td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/screenshots/events.webp" alt="Página de eventos com cartões"></td>
    <td width="50%"><img src="docs/screenshots/moderation.webp" alt="Painel com lugares aguardando aprovação"></td>
  </tr>
  <tr>
    <td align="center">Eventos</td>
    <td align="center">Painel de moderação</td>
  </tr>
</table>

## Tecnologias

| Área           | Tecnologias                                                        |
| -------------- | ------------------------------------------------------------------ |
| Backend        | Python, Django 5.2, PostgreSQL, Redis                              |
| Frontend       | Templates Django, Tailwind CSS 4, JavaScript, Leaflet              |
| Infraestrutura | Vercel, Neon, Upstash, Cloudflare R2, Docker                       |
| Qualidade      | GitHub Actions, CodeQL, Lighthouse CI, Playwright, Black, Prettier |

## Arquitetura

```mermaid
flowchart LR
    Browser["Navegador"] --> App["Django na Vercel"]
    Browser --> R2[("Cloudflare R2<br>fotos")]
    App --> DB[("PostgreSQL<br>Neon")]
    App --> Cache[("Redis<br>Upstash")]
    App --> R2
    Cron["Cron diário"] --> App
    App --> City["Portal da Prefeitura<br>eventos"]
    App --> DeepL["DeepL<br>traduções"]
```

As páginas são renderizadas no servidor, com scripts pequenos para mapas, favoritos e
formulários. O código se divide em quatro apps Django, `core`, `accounts`, `explore` e
`news`, cada um com seus modelos, views e testes.

## Qualidade

O GitHub Actions roda estas verificações em cada pull request:

- testes automatizados em PostgreSQL, com cobertura mínima de 80% do código
- checagem em navegador de requisições com falha, erros no console e chamadas repetidas
- build do contêiner de produção com testes de fumaça
- notas mínimas no Lighthouse: 95 em acessibilidade, boas práticas e SEO, e 85 em
  desempenho
- linters, auditoria de dependências e análise de segurança com CodeQL

## Como rodar

Requer Python 3.11+ e [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/GabrielaPeroni/marica-city.git
cd marica-city
uv sync
cp .env.example .env
uv run python manage.py migrate
uv run python manage.py load_demo_data
uv run python manage.py runserver
```

Abra http://localhost:8000. Rode os testes com `uv run python manage.py test apps`. Para
testar o cadastro localmente, inicie o capturador de e-mails com
`docker compose up mailhog`. Docker e build do CSS estão no
[guia de contribuição](./docs/CONTRIBUTING.md).

## Documentação

- [Estrutura do projeto](./docs/STRUCTURE.md)
- [Operações de dados](./docs/CRUD.md)
- [Contribuição](./docs/CONTRIBUTING.md)
- [Deploy](./docs/DEPLOYMENT.md) (em inglês)
- [Changelog](./CHANGELOG.md) (em inglês)

## Licença

O código está sob a [licença MIT](./LICENSE). As fotos vêm do Wikimedia Commons e de
colaboradores, com crédito no site.
