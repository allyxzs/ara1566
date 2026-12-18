# ARA 1566 · Verificador de Derechos de Imagen

[English](README.md) · [Português](README.pt-BR.md) · **Español**

![ARA 1566 Verificador de Derechos de Imagen demo](assets/demo.gif)

<img src="assets/logo.svg" alt="ARA 1566 logo" width="96" align="left">

**Cuelga cada foto solo después de revisar su marco de derechos.**

Image and portrait rights checklist for publishers — marcos de derechos · solo local. Todo funciona en tu máquina: solo biblioteca estándar, cero dependencias, sin telemetría, sin red externa, sin CDN. Tus entradas nunca salen de `127.0.0.1`.

<br clear="left">

![La página local](assets/print.png)

## Qué hace

- Puntuación de riesgo por imagen: tipo de licencia, uso editorial frente a comercial, atribución, compartir igual, autorizaciones de imagen/inmueble, procedencia web y territorio.
- Bloqueos duros para derechos reservados e imagen editorial en uso comercial; veredictos lista / revisar / bloqueada con alertas nombradas.
- Lista de verificación editorial para antes de cerrar el diseño: registros locales, sin subir nada.
- **Trilingual interface** — complete EN (default) / PT / ES page with a visible selector and the preference saved in `localStorage`; READMEs in the three languages.

![Puntuaciones de la demo determinista, generadas por el propio agente](assets/grafico.svg)

## Ejemplo real (demo determinista)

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

Input format: `{"images":[...]}`: cada una con `id`, `title`, `source` (own|stock|web|client), `license` (owned|cc0|cc-by|cc-by-sa|editorial|unknown|all-rights-reserved) y booleanos `commercial`, `people`, `modelRelease`, `property`, `propertyRelease`, `attributionGiven`, `modified`, `territoryRestricted`.

```console
./bin/ara1566 check exemplo/images.json
./bin/ara1566 check exemplo/images.json --json
```

## Cómo ejecutar

Requires Python 3.10+. Sin instalación, sin dependencias, sin cuenta. El servidor escucha solo en `127.0.0.1:15660`.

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

| Ruta | Descripción |
|---|---|
| `GET /` | Página trilingüe (EN/PT/ES) |
| `GET /api/health` | `{"ok":true,"agente":"ara1566","porta":15660}` |
| `GET /api/demo` | Deterministic demo analysis |
| `POST /api/check` | Main analysis (JSON body as above) |

La entrada inválida devuelve HTTP 400 con un mensaje `error` claro.

## Pruebas

```console
make test
```

14 pruebas cubren las reglas del núcleo, la validación, la demo y el gráfico deterministas, el contrato HTTP y la regla trilingüe (diccionarios EN/PT/ES con las mismas claves, selector + preferencia guardada + inglés por defecto en el HTML servido, y los tres README enlazándose).

## Privacidad

Todo funciona en tu máquina: solo biblioteca estándar, cero dependencias, sin telemetría, sin red externa, sin CDN. Tus entradas nunca salen de `127.0.0.1`.

## Límites honestos

Este verificador es una lista educativa, no es asesoramiento jurídico ni una autorización de derechos. Las reglas de imagen, marca y privacidad varían por país y contexto; solo la asesoría jurídica cualificada puede autorizar una publicación concreta.

## Licencia

MIT: ver [LICENSE](LICENSE). Copyright (c) 2026 allyxzs.
