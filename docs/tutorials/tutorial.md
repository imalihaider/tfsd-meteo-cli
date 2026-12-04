# Getting Started Tutorial

In this tutorial, you will install meteo-cli, generate a sample weather forecast report, and export it to CSV.

## Step 1: Create a virtual environment and install the package

Open a terminal in the repository root and run:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
```

You should see Successfully installed meteo-cli-0.1.0 along with httpx and rich.

## Step 2: Run your first forecast analysis

Run the CLI with the built-in offline dataset:

```powershell
meteo-cli --sample
```

The terminal prints a formatted 5-day weather table for Saint-Etienne (sample) followed by the average maximum temperature, temperature range, and Mild comfort label.

## Step 3: Export the forecast to CSV

Run the command again with the --csv option:

```powershell
meteo-cli --sample --csv output\forecast.csv
```

The terminal prints Saved CSV to output\forecast.csv. You have completed your first end-to-end run.
