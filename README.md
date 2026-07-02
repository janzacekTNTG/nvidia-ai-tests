# Zeptej se Gemmy

Malá webová appka: jedna stránka, zadáš dotaz, odpověď se streamuje průběžně.
Volá NVIDIA NIM (model `google/gemma-4-31b-it`). API klíč drží backend, do
prohlížeče se nikdy nedostane.

## Spuštění

```bash
cd gemma-chat
pip install -r requirements.txt

# nastav klíč – buď přes .env, nebo v shellu:
cp .env.example .env        # a doplň svůj NOVÝ klíč
# nebo:
export NVIDIA_API_KEY="nvapi-..."

python app.py
```

Otevři http://127.0.0.1:5000 a ptej se.

## Bezpečnost

- Klíč **nikdy** nedávej do kódu ani do frontendu. Čte se z `NVIDIA_API_KEY`.
- Soubor `.env` je v `.gitignore`, takže se nepushne do repa.
- Původní klíč, který byl v ukázkovém skriptu, **zneplatni** na build.nvidia.com
  a vygeneruj nový.

## Konfigurace

| Proměnná          | Výchozí                  | Popis                 |
|-------------------|--------------------------|-----------------------|
| `NVIDIA_API_KEY`  | –                        | povinné, tvůj klíč    |
| `NVIDIA_MODEL`    | `google/gemma-4-31b-it`  | volitelně jiný model  |
