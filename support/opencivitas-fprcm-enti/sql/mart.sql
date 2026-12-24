select distinct
  codice_ministero_interno,
  username,
  denominazione,
  tipologia_ente,
  regione,
  provincia,
  comune_istat_cod,
  comune_catasto_cod,
  anno_inizio,
  anno_fine,
  provincia_istat_cod,
  regione_istat_cod,
  denominazione_prov,
  livello_ente
from clean_input
where username is not null
