name: Aggiorna Classifica Tuttocampo

on:
  schedule:
    - cron: '0 7 * * 1' # Ogni lunedì alle 8:00/9:00 ora italiana
  workflow_dispatch:    # Permette anche l'avvio manuale con un clic

permissions:
  contents: write

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: |
          pip install playwright
          playwright install chromium
      - run: python aggiorna.py
      - run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add classifica.json
          git commit -m "Aggiornamento classifica" || exit 0
          git push
