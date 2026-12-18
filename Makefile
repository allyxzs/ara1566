.PHONY: build test demo grafico serve assets check clean
build:
	./bin/ara1566 --version
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara1566 demo
grafico:
	./bin/ara1566 grafico assets/grafico.svg
serve:
	./bin/ara1566 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara1566 grafico /tmp/ara1566-grafico-check.svg
	diff assets/grafico.svg /tmp/ara1566-grafico-check.svg
	./bin/ara1566 demo > /dev/null
	./bin/ara1566 check exemplo/images.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
