select distinct
  username,
  denominazione,
  provincia,
  regione,
  regione_istat_cod,
  codice_istat,
  codice_catastale,
  sigla_provincia,
  join_comuni_master_ok,
  match_comuni_master
from clean_input
where username is not null
