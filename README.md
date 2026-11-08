# Northwind Traders — dati con date sempre aggiornate

Copia didattica del database **Northwind** (azienda fittizia Northwind Traders) in formato CSV,
con le date degli ordini **spostate fino a oggi**. Serve per i corsi su Microsoft Fabric
(pipeline incrementali, finestra mobile di un mese, Power BI).

## Cosa contiene
| File | Righe |
|---|---|
| `data/Orders.csv` | 830 |
| `data/OrderDetails.csv` | 2155 |
| `data/Customers.csv` | 91 |
| `data/Products.csv` | 77 |
| `data/Categories.csv` | 8 |
| `data/Suppliers.csv` | 29 |
| `data/Employees.csv` | 9 |
| `data/Shippers.csv` | 3 |

Origine: `instnwnd.sql` ufficiale Microsoft ([sql-server-samples](https://github.com/microsoft/sql-server-samples/tree/master/samples/databases/northwind-pubs)).
Le colonne binarie (foto, immagini) sono state tolte.

## Come funziona lo spostamento delle date
- `OrderDate`, `RequiredDate`, `ShippedDate` di `Orders` si spostano dello stesso numero **intero di settimane**,
  scelto in modo che l'ultimo ordine cada a ridosso di oggi: il giorno della settimana resta quello originale,
  e le distanze tra gli ordini non cambiano.
- Non cade nel futuro nessun ordine né spedizione (solo le `RequiredDate`, che sono scadenze).
- `BirthDate` e `HireDate` dei dipendenti **non** si spostano.
- Ordini, righe, clienti, importi e totali restano identici all'originale
  (es. 830 ordini, 2155 righe, 91 clienti).

## Aggiornamento automatico
Il workflow `.github/workflows/refresh.yml` rigenera i CSV il **primo di ogni mese** (e a richiesta, da *Actions → Run workflow*).
In locale: `python scripts/build_northwind_csv.py` (opzioni: `--out`, `--sql`, `--today AAAA-MM-GG`).

## Uso nei corsi (Fabric)
Nella pipeline *Copy data* leggi i CSV dal repository (URL `raw.githubusercontent.com/.../data/Orders.csv`)
e filtra la finestra mobile su `OrderDate` (ad es. `RunDate` meno 1 mese).

## Licenza e nota
Dati di esempio fittizi, distribuiti da Microsoft con licenza MIT nel repository `sql-server-samples`.
