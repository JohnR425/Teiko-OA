PYTHON ?= python3
VENV_DIR = .venv

setup:
	$(PYTHON) -m venv $(VENV_DIR)
	$(VENV_DIR)/bin/pip install --upgrade pip setuptools wheel
	$(VENV_DIR)/bin/pip install -r requirements.txt

pipeline: setup
	$(VENV_DIR)/bin/python load_data.py
	$(VENV_DIR)/bin/python init_analysis.py
	$(VENV_DIR)/bin/python stats_analysis.py
	$(VENV_DIR)/bin/python subset_analysis.py

dashboard: setup
	@echo "Starting local dashboard on http://localhost:8080"
	$(VENV_DIR)/bin/python -m http.server 8080
