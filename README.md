# printer_locandina

Script Python per recuperare automaticamente il PDF settimanale della programmazione di PostModernissimo e inviarlo in stampa.

## Come funziona

- Calcola la settimana corrente nel formato `giovedi -> mercoledi`.
- Costruisce il link del PDF con il pattern del sito.
- Verifica le varianti piu probabili del nome file (utile nei cambi mese/anno).
- Se richiesto, scarica il PDF e lo invia alla stampante.

## Esecuzione

Per stampare direttamente su `EPSON_ET_2650_Series`, lancia:

```bash
python3 /Users/simonebilleri/Documents/printer_locandina/weekly_programmazione_link.py --print --printer EPSON_ET_2650_Series --media A4
```

Nota: lo script forza l'adattamento alla pagina (`fit-to-page`) per evitare stampe zoomate o tagliate.

## File principali

- `/Users/simonebilleri/Documents/printer_locandina/weekly_programmazione_link.py`
