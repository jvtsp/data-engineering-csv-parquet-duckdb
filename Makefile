
.PHONY: setup run dict clean

setup:
	python -m venv .venv && . .venv/bin/activate || . .venv/Scripts/activate; pip install -r requirements.txt

run:
	python -m src.etl_minimo

dict:
	python -m src.etl_minimo --only-dict

clean:
	rm -rf data/curated/* data/gold/*
