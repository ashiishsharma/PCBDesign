PY ?= python3

.PHONY: all dru board sch check render block mount-kicad jpeg kicad-check \
	gerbers clean

# kicad-cli, either on PATH or straight out of the Homebrew-cached disk
# image. The cask's install step needs sudo (it writes to /Library), but
# kicad-cli itself does not -- mounting the dmg read-only is enough.
KICAD_DMG ?= $(HOME)/Library/Caches/Homebrew/Cask/kicad--10.0.5.dmg
# A normal `brew install --cask kicad` puts the app in /Applications without
# adding kicad-cli to PATH, so look there before falling back to the dmg.
KICAD_APP_CLI := /Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
KICAD_CLI ?= $(shell command -v kicad-cli \
	   || { test -x $(KICAD_APP_CLI) && echo $(KICAD_APP_CLI); } \
	   || echo /Volumes/KiCad/KiCad/KiCad.app/Contents/MacOS/kicad-cli)

all: board sch check render

dru:
	$(PY) tools/gen_dru.py

board: dru
	$(PY) tools/gen_footprints.py
	$(PY) tools/gen_board.py

sch:
	$(PY) tools/gen_sch.py

check:
	$(PY) tools/check_board.py
	$(PY) tools/check_sch.py

render:
	$(PY) tools/render_svg.py

# docs/block-diagram.svg + .jpg: the arrangement, to scale, for sign-off.
# Quick Look fills a square and crops, so rasterise a letterboxed square copy
# (--square) and crop the letterbox back off: 1500 x 960 -> 1800 x 1152.
block:
	$(PY) tools/render_block.py
	@$(PY) tools/render_block.py --square /tmp/block-diagram-sq.svg >/dev/null
	@qlmanage -t -s 1800 -o /tmp /tmp/block-diagram-sq.svg >/dev/null 2>&1
	@sips -c 1152 1800 -s format jpeg -s formatOptions 92 \
	  /tmp/block-diagram-sq.svg.png --out docs/block-diagram.jpg >/dev/null
	@echo "wrote docs/block-diagram.jpg"
	$(PY) tools/render_back.py
	@qlmanage -t -s 1150 -o /tmp docs/wiring-back.svg >/dev/null 2>&1
	@sips -s format jpeg -s formatOptions 90 /tmp/wiring-back.svg.png \
	  --out docs/wiring-back.jpg >/dev/null
	@echo "wrote docs/wiring-back.jpg"

mount-kicad:
	@test -x "$(KICAD_CLI)" || hdiutil attach -nobrowse -readonly "$(KICAD_DMG)"

# KiCad's own ERC + DRC. Both report 0 violations as committed.
kicad-check: mount-kicad
	"$(KICAD_CLI)" sch erc --severity-error MQ6Design1.kicad_sch
	"$(KICAD_CLI)" pcb drc --severity-error MQ6Design1.kicad_pcb

# board.jpg      annotated, coloured per net
# kicad-layout.jpg  KiCad's own plot of B.Cu + silkscreen
jpeg: render mount-kicad
	"$(KICAD_CLI)" pcb export svg --layers B.Cu,F.SilkS,Edge.Cuts,F.CrtYd \
	  --page-size-mode 2 --exclude-drawing-sheet \
	  -o kicad-layout.svg MQ6Design1.kicad_pcb
	@for f in board kicad-layout; do \
	  qlmanage -t -s 1800 -o /tmp "$$f.svg" >/dev/null 2>&1; \
	  sips -s format jpeg -s formatOptions 92 "/tmp/$$f.svg.png" \
	    --out "$$f.jpg" >/dev/null; \
	  echo "wrote $$f.jpg"; \
	done

# 1:1 paper fit-check. Print at exactly 100% and drop the real parts on it;
# the outline must measure BOARD_W x BOARD_H (67 x 70 mm) with a ruler.
#
# --black-and-white: in colour the silkscreen - which is where both module
#   outlines are - plots pale yellow and barely shows on paper.
# --scale 1.000001: at exactly 1 KiCad plots the board where it sits on the
#   sheet, and this board's origin is the sheet's corner, so the outline and
#   the top holes land in the printer's unprintable margin. Any other scale
#   makes KiCad centre the board on the page. One part in a million is
#   0.07 um over 70 mm; measured centred and within a 300 dpi pixel of 1:1.
fitcheck.pdf: mount-kicad
	"$(KICAD_CLI)" pcb export pdf MQ6Design1.kicad_pcb --mode-single \
	  --black-and-white --scale 1.000001 \
	  --layers F.SilkS,Edge.Cuts,B.Cu -o fitcheck.pdf

# Single-sided fabrication: bottom copper, bottom mask, top silk, outline.
gerbers: mount-kicad
	"$(KICAD_CLI)" pcb export gerbers MQ6Design1.kicad_pcb -o gerbers/ \
	  --layers B.Cu,B.Mask,F.SilkS,Edge.Cuts
	"$(KICAD_CLI)" pcb export drill MQ6Design1.kicad_pcb -o gerbers/

clean:
	rm -f board.svg kicad-layout.svg board.jpg kicad-layout.jpg
	rm -f fitcheck.pdf MQ6Design1-drc.rpt MQ6Design1-erc.rpt
	rm -rf gerbers
