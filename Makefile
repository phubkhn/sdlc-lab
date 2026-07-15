PYTHON ?= python3
ENV = PYTHONPATH=src AI_SDLC_LAB_ROOT=$(CURDIR)

.PHONY: help architecture query agent approval-demo eval test serve

help:
	@echo "Targets: architecture query agent approval-demo eval test serve"

architecture:
	$(ENV) $(PYTHON) -m ai_sdlc_lab architecture

query:
	$(ENV) $(PYTHON) -m ai_sdlc_lab query "Why does a retrying API need idempotency?"

agent:
	$(ENV) $(PYTHON) -m ai_sdlc_lab agent "Review timeout client=5000 per_try=2400 attempts=3 and idempotency"

approval-demo:
	$(ENV) $(PYTHON) -m ai_sdlc_lab agent "Review timeout client=5000 per_try=1500 attempts=2 then update Confluence"

eval:
	$(ENV) $(PYTHON) -m ai_sdlc_lab eval

test:
	$(ENV) $(PYTHON) -m unittest discover -s tests -v

serve:
	$(ENV) $(PYTHON) -m ai_sdlc_lab serve --host 127.0.0.1 --port 8080
