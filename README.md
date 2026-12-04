# tfsd-meteo-cli

Command-line weather forecast analyzer built with httpx and rich using the Open-Meteo API.

## Installation

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
```

## Usage

```powershell
meteo-cli Saint-Etienne --days 5
meteo-cli --sample --csv output\forecast.csv
```

## Verification & Documentation

- Static analysis (ruff): pip install ruff && ruff check . && ruff format --check .
- Pre-commit hooks: pip install pre-commit && pre-commit install && pre-commit run --all-files
- Unit tests (pytest): pip install pytest && pytest -v
- Reference docs (pdoc): pip install pdoc && pdoc ./src/meteo_cli -o ./docs/reference

## License

Licensed under the MIT License — see [LICENSE](LICENSE).

## Course 5 Deliverables

- Repository: https://github.com/imalihaider/tfsd-meteo-cli
- Static analysis config: [pyproject.toml](pyproject.toml)
- Pre-commit config: [.pre-commit-config.yaml](.pre-commit-config.yaml)
- Logging & unit tests: [src/meteo_cli/analyzer.py](src/meteo_cli/analyzer.py), [src/meteo_cli/cli.py](src/meteo_cli/cli.py), [tests/test_analyzer.py](tests/test_analyzer.py)
- Tutorial: [docs/tutorials/tutorial.md](docs/tutorials/tutorial.md)
- Release: [https://github.com/imalihaider/tfsd-meteo-cli/releases/tag/v0.1.0](https://github.com/imalihaider/tfsd-meteo-cli/releases/tag/v0.1.0)
