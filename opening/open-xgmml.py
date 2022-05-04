#!/usr/bin/env python3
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

for attempt in range(5):
    try:
        p4c.cytoscape_ping()
    except ConnectionError:
        print("Cytoscape not ready")
        time.sleep(1)
        continue
    else:
        break
    print("Cytoscape never ready")
    exit(1)

for infile in sys.argv[1:]:
    p4c.import_network_from_file(infile)
