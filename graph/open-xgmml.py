#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.15"
# dependencies = [
#     "py4cytoscape>=1.13",
#     "requests>=2.34",
# ]
# ///
# An attempt at extending the open command for the xgmml format.
# Opens the file in cytoscape.
# REQUIRES:
# - py4cytoscape installed, e.g. with pip
# - cyREST installed in cytoscape app manager.
# - cytoscape running to be controlled.
# USE: ./open-xgmml INFILE.xgmml
import sys
import time

import py4cytoscape as p4c
import requests
from py4cytoscape.exceptions import CyError

for attempt in range(50):
    try:
        p4c.cytoscape_ping()
    except CyError, requests.exceptions.RequestException:
        time.sleep(5)
    else:
        break
else:
    sys.exit("Cytoscape not ready")

for infile in sys.argv[1:]:
    p4c.import_network_from_file(infile)
