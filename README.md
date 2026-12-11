# Rick and Morty API Explorer

A Flask web application for exploring characters, episodes and locations through the public Rick and Morty REST API. It demonstrates server-rendered forms, HTTP requests, JSON responses, input validation and error handling.

## Features

- Browse paginated character, episode and location collections.
- Retrieve individual records by numeric ID.
- Filter characters by name, species, status and gender.
- Filter episodes by name and locations by name or dimension.
- Display JSON results from the upstream API, with meaningful HTTP status codes.
- Validate form submissions with Flask-WTF and CSRF tokens.
- Handle network failures, timeouts, rate limits and invalid API responses.

## Technology stack

| Technology | Purpose |
| --- | --- |
| Python / Flask | Web server and routing |
| Requests | HTTP client |
| Flask-WTF / WTForms | Form validation and CSRF protection |
| Jinja2 / Bootstrap-Flask | HTML rendering and form layout |
| HTML / CSS / Bootstrap | User interface |

## Installation

Python 3.11 or 3.12 is recommended.

```bash
git clone https://github.com/AmirrezaBah/rick-and-morty-api-explorer.git
cd rick-and-morty-api-explorer
python -m venv .venv
```

Activate on Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Or on Linux/macOS:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
python -m pip check
```

## Run locally

```bash
python main.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in a browser. The development server binds locally and debug mode is disabled by default.

No API key is required by the original public API integration. Set a persistent, private `SECRET_KEY` environment variable if you need sessions and form tokens to survive application restarts. Otherwise the application generates a random key at startup.

For example, in PowerShell, generate a random secret for the current terminal session:

```powershell
$env:SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
python main.py
```

On Linux/macOS:

```bash
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
python main.py
```

Do not commit secret keys. This application does not automatically load a .env file.

## Routes and usage

| Route | Method | Purpose |
| --- | --- | --- |
| `/` | GET | Home page |
| `/characters`, `/episodes`, `/locations` | GET | Resource menus |
| `/get-all-characters`, `/get-all-episodes`, `/get-all-locations` | GET | One page of JSON results |
| `/find-characters`, `/find-episode`, `/find-locations` | GET / POST | Lookup forms and individual JSON results |
| `/filter-search/char` | GET / POST | Character filters |
| `/filter-search/episode` | GET / POST | Episode-name filter |
| `/filter-search/loc` | GET / POST | Location-name and dimension filters |

The collection routes default to page 1. Despite their historical names, they do not fetch every page in one request. For example, visit `/get-all-characters?page=2` to retrieve page 2. Upstream pagination metadata and links remain in the returned JSON; filtered searches return the first matching page, whose next link points to the upstream API.

Forms are displayed as HTML and successful submissions return JSON. Character filters are optional; location searches require at least one field.

## Error handling

| HTTP status | Meaning |
| --- | --- |
| 400 | Invalid collection page number or missing/invalid CSRF token |
| 404 | Unknown filter route or resource not found upstream |
| 502 | Upstream connection failure, server error or invalid response |
| 503 | Upstream rate limit |
| 504 | Upstream request timeout |

Invalid form field values display validation feedback instead of issuing an API request. Missing or invalid CSRF tokens are rejected with HTTP 400.

## Project structure

| Path | Purpose |
| --- | --- |
| `main.py` | Flask routes, forms and HTTP request helper |
| `templates/` | Jinja2 pages and search forms |
| `static/` | CSS, JavaScript and favicon |
| `requirements.txt` | Python dependency constraints |
| `test_app.py` | Flask test-client regression tests with mocked upstream requests |

## Tests

```bash
python -m unittest -v
```

The tests cover page rendering, pagination, ID and filter validation, HTTP status handling, network failures, invalid JSON and CSRF validation. Upstream requests are mocked, so the suite does not require the public API to be online.

## Limitations

This is an educational API consumer, not a standalone REST API server or a production deployment. Live results depend on the upstream service. The original interface uses third-party hosted artwork and a Bootstrap CDN script, so visuals and some navigation behavior may depend on external resources. Images and franchise assets belong to their respective rights holders. The application is unofficial and unaffiliated with the franchise.

## Credits

- Data: [Rick and Morty API](https://rickandmortyapi.com/).
- Original frontend uses the Start Bootstrap **The Big Picture** template, with its existing attribution in the static assets.

## Author

Amirreza Bahmani
