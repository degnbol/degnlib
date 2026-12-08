#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.15"
# dependencies = [
#     "py4cytoscape>=1.13",
#     "requests>=2.34",
# ]
# ///
# Make .pdf export(s) from .xgmml file(s) using cytoscape.
# REQUIRES:
# - py4cytoscape installed, e.g. with pip
# - cyREST installed in cytoscape app manager.
# - cytoscape running to be controlled
# USE: ./xgmml2pdf.py INFILE.xgmml [INFILE2.xgmml ...]
# RETURN: writes to INFILE.pdf, ...
import os
import sys
import time

import py4cytoscape as p4c
import requests
from py4cytoscape.exceptions import CyError

for infile in sys.argv[1:]:
    outfile = os.path.splitext(infile)[0] + ".pdf"

    for attempt in range(50):
        try:
            p4c.cytoscape_ping()
        except CyError, requests.exceptions.RequestException:
            time.sleep(5)
        else:
            break
    else:
        sys.exit("Cytoscape not ready")

    p4c.import_network_from_file(infile)

    # fit zoom to content,
    # then let content fill 90% of view so we have room for edges pertruding from nodes.
    p4c.fit_content()
    p4c.set_network_zoom_bypass(p4c.get_network_zoom() * 0.9)

    p4c.export_image(outfile, overwrite_file=True, type="pdf")
    print(outfile)
