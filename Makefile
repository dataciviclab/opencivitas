TOOLKIT = toolkit

# --- Support (eseguire prima dei dataset principali) ---

SUPPORT = \
	support/opencivitas-fsc-enti-rso \
	support/opencivitas-fprcm-enti \
	support/opencivitas-glossario

.PHONY: support
support:
	@for d in $(SUPPORT); do \
		echo "=== $$d ==="; \
		$(TOOLKIT) run --config $$d/dataset.yml || exit 1; \
	done

# --- Dataset principali ---

.PHONY: run-determinanti run-fsc-rso run-fprcm run-indicatori run-all
run-determinanti:
	$(TOOLKIT) run --config datasets/opencivitas-determinanti/dataset.yml

run-fsc-rso:
	$(TOOLKIT) run --config datasets/opencivitas-fsc-rso/dataset.yml

run-fprcm:
	$(TOOLKIT) run --config datasets/opencivitas-fprcm/dataset.yml

run-indicatori:
	$(TOOLKIT) run --config datasets/opencivitas-indicatori/dataset.yml

run-all: support run-determinanti run-fsc-rso run-fprcm run-indicatori

# --- Batch selettivo ---

# batch.txt (un dataset.yml per riga) è generato dal workflow pipeline quando
# detect-paths è impostato, oppure da `make batch-all` in locale.
#
# Un support dataset nel batch vale per tutti i dataset che lo dichiarano, ma
# `toolkit run --batch` risolve le dipendenze solo in avanti: eseguirebbe il
# support e lascerebbe i consumer sui mart vecchi fino allo schedule. Qui il
# caso è raro, quindi si risponde con la run completa (superset corretto)
# invece di mantenere a mano la mappa support -> consumer.
.PHONY: run-batch
run-batch:
	@if [ ! -s batch.txt ]; then \
		echo "Nessun dataset da processare"; \
	elif grep -q '^support/' batch.txt; then \
		echo "Support dataset nel batch: il cambio vale per i consumer, eseguo la run completa"; \
		$(MAKE) run-all; \
	else \
		$(TOOLKIT) run --batch batch.txt; \
	fi

.PHONY: batch-all
batch-all:
	@find datasets support -name dataset.yml 2>/dev/null | sort > batch.txt
	@echo "📦 $$(wc -l < batch.txt | tr -d ' ') dataset in batch.txt"

# --- Validazione config ---

.PHONY: check
check:
	@for f in $$(find support -name dataset.yml | sort); do \
		echo "→ $$f"; \
		$(TOOLKIT) run preflight --config "$$f" --years 2025 > /dev/null 2>&1 || exit 1; \
	done
	@for f in $$(find datasets -name dataset.yml | sort); do \
		echo "→ $$f"; \
		$(TOOLKIT) run preflight --config "$$f" --years 2022 > /dev/null 2>&1 || exit 1; \
	done
	@echo "All configs valid"

# --- Dashboard ---

.PHONY: dashboard
dashboard:
	cd dashboard && streamlit run app.py

# --- Pulizia ---

.PHONY: clean
clean:
	rm -rf out/

# --- Registry ---

.PHONY: registry registry-write
registry:
	$(TOOLKIT) registry build --prefix opencivitas

registry-write:
	$(TOOLKIT) registry build --prefix opencivitas --write

.PHONY: help
help:
	@grep -E '^[a-zA-Z_-]+:' Makefile | sort
