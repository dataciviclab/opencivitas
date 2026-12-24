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
  match_comuni_master,
  case
    when username like 'ZZ999ITA%' then 'nazionale'
    when username like 'ZZ999REG%' then 'regione'
    when username like 'ZZ999%' then 'altro'
    else 'comune'
  end as livello_ente
from clean_input
where username is not null
