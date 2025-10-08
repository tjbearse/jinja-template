This is a template repo for templated content projects.

## Build & Serve
* `make` will build any targets added to "all"
* Start an http server in the dist folder with `make serve`
* Iteratively run the default target with `make watch`

## Template Environment
The `jinja-cli` module supports templating out of the `templates` directory. Data can be injected into templates via cli flags (e.g. `--csv`) or from inside templates via global functions (`load_csv`, etc). Note that data in `--csv` and `--json` cli flags gets wrapped in order to ensure a top level variable. Data file paths in templates are assumed to be repo root relative.