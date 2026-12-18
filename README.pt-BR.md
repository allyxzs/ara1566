# ARA 1566 · Verificador de Direitos de Imagem

[English](README.md) · **Português** · [Español](README.es.md)

![ARA 1566 Verificador de Direitos de Imagem demo](assets/demo.gif)

<img src="assets/logo.svg" alt="ARA 1566 logo" width="96" align="left">

**Pendure cada foto só depois de conferir a moldura de direitos dela.**

Image and portrait rights checklist for publishers — molduras de direitos · só local. Tudo roda na sua máquina: só biblioteca padrão, zero dependências, sem telemetria, sem rede externa, sem CDN. Suas entradas nunca saem de `127.0.0.1`.

<br clear="left">

![A página local](assets/print.png)

## O que faz

- Pontuação de risco por imagem: tipo de licença, uso editorial × comercial, atribuição, compartilhar igual, autorizações de imagem/imóvel, procedência web e território.
- Bloqueios duros para direitos reservados e imagem editorial em uso comercial; vereditos liberada / revisar / bloqueada com alertas nomeados.
- Checklist de editor para rodar antes de fechar o layout — registros locais, sem upload.
- **Trilingual interface** — complete EN (default) / PT / ES page with a visible selector and the preference saved in `localStorage`; READMEs in the three languages.

![Notas da demo determinística, geradas pelo próprio agente](assets/grafico.svg)

## Exemplo real (demo determinística)

```console
$ ./bin/ara1566 demo
ARA 1566 — Image Rights Checker (demo, 2026-12-18)
- Web portrait, campaign (fictional)  score 15  blocked  [unknown_license, missing_model_release, web_source]
- Editorial press photo in ad (fictional)  score 60  blocked  [editorial_commercial]
- CC-BY-SA illustration, no credit yet (fictional)  score 65  review  [missing_attribution, share_alike]
- Client venue photo (fictional)  score 85  review  [missing_property_release]
- Studio product shot (fictional)  score 100  clear
- CC-BY mountain photo (fictional)  score 100  clear
- CC0 texture (fictional)  score 100  clear
7 items · average 75.0 · flagged 4 · top Studio product shot (fictional)
next: find_license, get_release, add_attribution, respect_share_alike, keep_records, seek_counsel
```

Input format: `{"images":[...]}` — cada uma com `id`, `title`, `source` (own|stock|web|client), `license` (owned|cc0|cc-by|cc-by-sa|editorial|unknown|all-rights-reserved) e booleanos `commercial`, `people`, `modelRelease`, `property`, `propertyRelease`, `attributionGiven`, `modified`, `territoryRestricted`.

```console
./bin/ara1566 check exemplo/images.json
./bin/ara1566 check exemplo/images.json --json
```

## Como rodar

Requires Python 3.10+. Sem instalação, sem dependências, sem conta. O servidor escuta só em `127.0.0.1:15660`.

```console
./bin/ara1566 demo            # offline deterministic demo (fictional data, 2026-12-18)
./bin/ara1566 check exemplo/images.json
./bin/ara1566 grafico         # deterministic SVG chart
./bin/ara1566 serve           # http://127.0.0.1:15660/
./bin/ara1566 --version
make test
make check                   # tests + chart diff + demo + example
```

CLI accepts `--lang en|pt|es` for its title line; the page and READMEs cover the three languages fully.

## API local

| Rota | Descrição |
|---|---|
| `GET /` | Página trilíngue (EN/PT/ES) |
| `GET /api/health` | `{"ok":true,"agente":"ara1566","porta":15660}` |
| `GET /api/demo` | Deterministic demo analysis |
| `POST /api/check` | Main analysis (JSON body as above) |

Entrada inválida retorna HTTP 400 com mensagem `error` clara.

## Testes

```console
make test
```

14 testes cobrem as regras do núcleo, validação, demo e gráfico determinísticos, o contrato HTTP e a regra trilíngue (dicionários EN/PT/ES com as mesmas chaves, seletor + preferência salva + inglês padrão no HTML servido, e os três READMEs se linkando).

## Privacidade

Tudo roda na sua máquina: só biblioteca padrão, zero dependências, sem telemetria, sem rede externa, sem CDN. Suas entradas nunca saem de `127.0.0.1`.

## Limites honestos

Este verificador é um checklist educacional, não é aconselhamento jurídico nem liberação de direitos. Regras de imagem, marca e privacidade variam por país e contexto; só assessoria jurídica qualificada libera uma publicação específica.

## Licença

MIT — veja [LICENSE](LICENSE). Copyright (c) 2026 allyxzs.
