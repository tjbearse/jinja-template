#
# This is the base template
#
JINJA=python3 jinja-cli

dist/%: templates/%.jinja
	mkdir -p dist
	$(JINJA) $< $@

.PHONY: all watch serve clean
all:

watch:
	while true; do $(MAKE) -q || $(MAKE); sleep 0.5; done

serve:
	python -m http.server -d dist 8080

clean:
	rm -r dist