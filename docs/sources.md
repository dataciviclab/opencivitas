# Fonti dati

## OpenCivitas (ANCI / Sogei)

- **Sito**: https://www.opencivitas.it/portale/open-data (portale Liferay; il vecchio `docs.opencivitas.it` è dismesso)
- **Dati finanziari (FSC)**: CSV con delimitatore `;`, un file per anno. Copre 2017-2026.
- **Indicatori di servizio**: CSV per anno (uno per ambito: Rifiuti, Istruzione, Sociale, Viabilita, Amministrazione, Territorio, Servizi totali). Copre 2017-2023 (no 2020).
- **Determinanti**: RDF XML trasformato in CSV wide. Benchmarking spesa standard vs storica, performance, quadrante. Copre 2017-2023.
- **Metadati enti**: XLSX con anagrafica enti (username, denominazione, provincia, regione).
- **Glossario indicatori**: XLSX con dizionario indicatori (codice, descrizione, tipo, categoria, funzione, ambito). Copre 2017-2023.

## Licenza dati

I dati OpenCivitas sono pubblici e scaricabili liberamente dal portale ANCI. Il codice SQL e di trasformazione in questo repo e distribuito con licenza MIT (vedi LICENSE).

## Qualita dei dati

- **Formati decimali misti**: i valori decimali con virgola sono normalizzati a punto nel preprocess.
- **Anno 2020 mancante**: L'anno 2020 non e presente nei dati OpenCivitas per indicatori e determinanti.
- **2015-2016 fuori copertura**: il portale nuovo copre dal 2017; 2015-2016 sono usciti dalla pipeline (dato storico congelato su GCS). Esistono ancora partizioni legacy 2015-2016 su GCS per determinanti e indicatori: non usare glob `*` senza filtro anni nei loader, perché rientrerebbero nel perimetro.
- **Glossario 2018 TOT**: dal 23/12/2026 il metadato `servizi_totali` 2018 (`2018_Metadati_Ind_FC50TOT_1.xlsx`) è pubblicato dal portale e incluso nel glossario; prima risultava assente.
- **Aggregati regionali**: le fonti includono regioni e ITALIA insieme ai comuni. Il clean li marca con `livello_territoriale`; i mart contengono **solo comuni** (nessun doppio conteggio).
- **Join su username**: Il campo `username` e la chiave primaria per unire enti, FSC e indicatori.
