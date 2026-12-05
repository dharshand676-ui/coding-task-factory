.PHONY: test demo repro verify
test:
	python -m pytest
demo:
	python -m taskfactory generate --repo demo_repos/shop --out out --n 15 --seed 1337
	python -m taskfactory generate --repo demo_repos/textkit --out out_textkit --n 15 --seed 1337
verify:
	python -m taskfactory verify out
repro:
	python -m taskfactory repro --repo demo_repos/shop --out out_repro --n 8 --seed 1337
