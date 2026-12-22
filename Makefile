TOOLKIT = toolkit

# Selezione anni: vuoto = tutti gli anni configurati;
# "latest" = ultimo anno configurato per ogni dataset (unico esempio valido
# per il batch completo); una lista esplicita vale per tutte le config del
# batch e ogni anno deve esistere in ciascuna (per anni diversi per dataset:
# `make run/<slug> YEARS=...`).
# In CI arriva dal reusable (input `years` -> DCL_PIPELINE_YEARS).
YEARS ?= $(DCL_PIPELINE_YEARS)
STEP ?= all

# --- Support (eseguire prima dei dataset principali) ---
SUPPORT := $(shell find support -name dataset.yml 2>/dev/null | sort)
DATASETS := $(shell find datasets -name dataset.yml 2>/dev/null | sort)
# Ordine di esecuzione dei dataset principali
ORDERED_DATASETS := \
	datasets/opencivitas-determinanti/dataset.yml \
	datasets/opencivitas-fsc-rso/dataset.yml \
	datasets/opencivitas-fprcm/dataset.yml \
	datasets/opencivitas-indicatori/dataset.yml

SUPPORT_BATCH := .tmp/support.txt
DATASET_BATCH := .tmp/datasets.txt
CHECK_BATCH := .tmp/check.txt
YEAR_FLAG = $(if $(strip $(YEARS)),--years "$(strip $(YEARS))",)

config_for = $(firstword $(wildcard datasets/$(1)/dataset.yml support/$(1)/dataset.yml))

.PHONY: support run run-all run-batch run-raw run-clean run-mart batch-all \
        run-determinanti run-fsc-rso run-fprcm run-indicatori \
        run/% status/% check clean clean-runs dashboard registry registry-write help FORCE

$(SUPPORT_BATCH): FORCE
	@mkdir -p .tmp
	@printf '%s\n' $(SUPPORT) > $@

$(DATASET_BATCH): FORCE
	@mkdir -p .tmp
	@printf '%s\n' $(ORDERED_DATASETS) > $@

$(CHECK_BATCH): FORCE
	@mkdir -p .tmp
	@printf '%s\n' $(SUPPORT) $(DATASETS) > $@

# --- Support ---

support: $(SUPPORT_BATCH)
	@if grep -q . $(SUPPORT_BATCH); then \
		$(TOOLKIT) run --batch $(SUPPORT_BATCH) --step all; \
	else \
		echo "Nessun support dataset"; \
	fi

# --- Dataset principali ---

run: $(DATASET_BATCH)
	@$(TOOLKIT) run --batch $(DATASET_BATCH) --step all $(YEAR_FLAG)

run-all: support run

# Alias di compatibilita' per singolo dataset
run-determinanti:
	@$(TOOLKIT) run --config datasets/opencivitas-determinanti/dataset.yml $(YEAR_FLAG)
run-fsc-rso:
	@$(TOOLKIT) run --config datasets/opencivitas-fsc-rso/dataset.yml $(YEAR_FLAG)
run-fprcm:
	@$(TOOLKIT) run --config datasets/opencivitas-fprcm/dataset.yml $(YEAR_FLAG)
run-indicatori:
	@$(TOOLKIT) run --config datasets/opencivitas-indicatori/dataset.yml $(YEAR_FLAG)

run/% run-%:
	@cfg="$(call config_for,$*)"; \
	test -n "$$cfg" || { echo "❌ Dataset '$*' non trovato"; exit 1; }; \
	$(TOOLKIT) run --config "$$cfg" $(YEAR_FLAG)

status/% status-%:
	@cfg="$(call config_for,$*)"; \
	test -n "$$cfg" || { echo "❌ Dataset '$*' non trovato"; exit 1; }; \
	$(TOOLKIT) inspect runs --config "$$cfg"

# --- Batch selettivo ---

# batch.txt (un dataset.yml per riga) è generato dal workflow pipeline quando
# detect-paths è impostato, oppure da `make batch-all` in locale.
#
# Un support dataset nel batch vale per tutti i dataset che lo dichiarano, ma
# `toolkit run --batch` risolve le dipendenze solo in avanti: eseguirebbe il
# support e lascerebbe i consumer sui mart vecchi fino allo schedule. Qui il
# caso è raro, quindi si risponde con la run completa (superset corretto)
# invece di mantenere a mano la mappa support -> consumer.
run-batch:
	@if [ ! -s batch.txt ]; then \
		echo "Nessun dataset da processare"; \
	elif grep -q '^support/' batch.txt; then \
		echo "Support dataset nel batch: il cambio vale per i consumer, eseguo la run completa"; \
		$(MAKE) run-all; \
	else \
		$(TOOLKIT) run --batch batch.txt --step $(STEP) $(YEAR_FLAG); \
	fi

batch-all:
	@find datasets support -name dataset.yml 2>/dev/null | sort > batch.txt
	@echo "📦 $$(grep -c . batch.txt) dataset in batch.txt"

# --- Fasi del batch sui dataset ---
# Richiedono gli input del layer in locale (raw per clean, clean per mart).
run-raw: $(DATASET_BATCH)
	@$(TOOLKIT) run --batch $(DATASET_BATCH) --step raw $(YEAR_FLAG)

run-clean: $(DATASET_BATCH)
	@$(TOOLKIT) run --batch $(DATASET_BATCH) --step clean $(YEAR_FLAG)

run-mart: $(DATASET_BATCH)
	@$(TOOLKIT) run --batch $(DATASET_BATCH) --step mart $(YEAR_FLAG)

# --- Validazione config ---

check: $(CHECK_BATCH)
	@$(TOOLKIT) run preflight --batch $(CHECK_BATCH)

# --- Dashboard ---

dashboard:
	cd dashboard && streamlit run app.py

# --- Pulizia ---

clean:
	rm -rf out/ .tmp/ batch.txt

clean-runs:
	rm -rf out/data/_runs/

# --- Registry ---

registry:
	$(TOOLKIT) registry build --prefix opencivitas

registry-write:
	$(TOOLKIT) registry build --prefix opencivitas --write

FORCE:

help:
	@grep -E '^[a-zA-Z_-]+:' Makefile | sort
