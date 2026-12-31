PY ?= python3

.PHONY: all check test preview fitcheck clean

# OpenSCAD: on PATH (the openscad@snapshot cask links it into
# /opt/homebrew/bin), else straight out of the app bundle.
OPENSCAD_APP := /Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD
OPENSCAD ?= $(shell command -v openscad \
	  || { test -x $(OPENSCAD_APP) && echo $(OPENSCAD_APP); } \
	  || echo openscad-not-found)

SCAD := box.scad
# Every body the printed parts must not touch.  Keep in step with BODIES in
# box.scad.
BODIES := module esp32 vl53 plug_charger plug_usba plug_esp cone pigtail
# The ESP32 board's length is an estimate, so the bodies that move with the
# board are checked again with a longer and a shorter one, each against its
# end stops: E_GHOST in box.scad.
E_GHOSTS := long short_low short_high
E_BODIES := esp32 pigtail plug_esp

all: stl/base.stl stl/lid.stl check

# box.scad echoes each part's expected outer size; check reads it back.
stl/base.stl: $(SCAD)
	@mkdir -p stl build
	@"$(OPENSCAD)" -o $@ --export-format binstl -D 'PART="base"' $(SCAD) \
	  >build/base.log 2>&1 || { cat build/base.log; exit 1; }
	@echo "wrote $@"

stl/lid.stl: $(SCAD)
	@mkdir -p stl build
	@"$(OPENSCAD)" -o $@ --export-format binstl -D 'PART="lid_print"' $(SCAD) \
	  >build/lid.log 2>&1 || { cat build/lid.log; exit 1; }
	@echo "wrote $@"

# 1. both STLs are closed meshes of the expected size;
# 2. nothing printed touches a module, a plug, the pigtail or the sensor's
#    view;
# 3. no two of those overlap each other, and the lid's ribs clear the base;
# 4. 2 and 3 again for the bodies that move with the ESP32 board, with each
#    board in E_GHOSTS.
check: stl/base.stl stl/lid.stl
	@$(PY) tools/check_stl.py stl/base.stl \
	  --size $$(sed -n 's/^ECHO: "SIZE", //p' build/base.log | tr -d ',[]')
	@$(PY) tools/check_stl.py stl/lid.stl \
	  --size $$(sed -n 's/^ECHO: "SIZE", //p' build/lid.log | tr -d ',[]')
	@fail=0; \
	for b in $(BODIES); do \
	  rm -f build/clash-$$b.stl; \
	  "$(OPENSCAD)" -o build/clash-$$b.stl -D 'PART="clash"' -D "WITH=\"$$b\"" \
	    $(SCAD) >build/clash-$$b.log 2>&1; \
	  $(PY) tools/check_stl.py --expect-empty build/clash-$$b.stl \
	    build/clash-$$b.log || fail=1; \
	done; \
	rm -f build/clash-ghosts.stl; \
	"$(OPENSCAD)" -o build/clash-ghosts.stl -D 'PART="clash_ghosts"' \
	  $(SCAD) >build/clash-ghosts.log 2>&1; \
	$(PY) tools/check_stl.py --expect-empty build/clash-ghosts.stl \
	  build/clash-ghosts.log || fail=1; \
	rm -f build/clash-lid.stl; \
	"$(OPENSCAD)" -o build/clash-lid.stl -D 'PART="clash_lid"' \
	  $(SCAD) >build/clash-lid.log 2>&1; \
	$(PY) tools/check_stl.py --expect-empty build/clash-lid.stl \
	  build/clash-lid.log || fail=1; \
	for v in $(E_GHOSTS); do \
	  for b in $(E_BODIES) ghosts; do \
	    f=build/clash-$$v-$$b; rm -f $$f.stl; \
	    if [ $$b = ghosts ]; then part=clash_ghosts; else part=clash; fi; \
	    "$(OPENSCAD)" -o $$f.stl -D "PART=\"$$part\"" -D "WITH=\"$$b\"" \
	      -D "E_GHOST=\"$$v\"" $(SCAD) >$$f.log 2>&1; \
	    $(PY) tools/check_stl.py --expect-empty $$f.stl $$f.log || fail=1; \
	  done; \
	done; \
	exit $$fail

test:
	$(PY) tools/test_check_stl.py

# Fit-check print: the left, top and bottom walls laid flat, 1.2 mm thick.
fitcheck: stl/fitcheck.stl

stl/fitcheck.stl: $(SCAD)
	@mkdir -p stl build
	@"$(OPENSCAD)" -o $@ --export-format binstl -D 'PART="fitcheck"' $(SCAD) \
	  >build/fitcheck.log 2>&1 || { cat build/fitcheck.log; exit 1; }
	@$(PY) tools/check_stl.py $@

# Preview images, orthographic.  front: lid off, modules coloured, the
# sensor's view in red.  below: the bottom wall and its sensor window.
# exploded: base, modules and lid pulled apart.
PNG = "$(OPENSCAD)" --projection=o --colorscheme=Tomorrow $(SCAD) >/dev/null 2>&1
preview:
	@mkdir -p docs
	@$(PNG) -o docs/preview-front.png -D 'PART="assembly"' --imgsize=1000,1600 \
	  --viewall --autocenter --camera=0,0,0,0,0,0,500
	@$(PNG) -o docs/preview-below.png -D 'PART="below"' --imgsize=1400,700 \
	  --camera=31,0,14,90,0,0,150
	@$(PNG) -o docs/preview-exploded.png -D 'PART="exploded"' --imgsize=1400,1600 \
	  --viewall --autocenter --camera=0,0,0,55,0,25,500
	@echo "wrote docs/preview-front.png docs/preview-below.png docs/preview-exploded.png"

# The STLs go too: check reads each one's expected size from its build log.
clean:
	rm -rf build stl/base.stl stl/lid.stl stl/fitcheck.stl
