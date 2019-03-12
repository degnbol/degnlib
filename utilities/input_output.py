#!/usr/bin/env python3
# coding=utf-8
import sys
import time
import subprocess
import shutil
import logging
from degnlib.utilities import string_utils as st
from degnlib.utilities.get_key import getch

"""
This script is for IO related functions that are not specifically reading or writing files. 
It is not meant to be run on its own, but rather support other scripts.
"""

logging.basicConfig(format="%(message)s")
log = logging.getLogger()

def process(command, timeout=None, max_tries=10):
    """
    Run a subprocess and wait for it to end.
    :param command: unix or python command to run
    :param timeout: possibility of setting a timeout to use before restarting process
    :param max_tries: number of times to restart the process before throwing an exception
    :return: (stdout, stderr) of process
    """
    for i_try in range(max_tries):
        time_begin = time.time()
        proc = subprocess.Popen(["/bin/bash", "-i", "-c", command])
        # wait for subprocess to end
        try:
            results = proc.communicate(timeout=timeout)
            time_end = time.time()
            logging.info("Process succeeded in", time_end - time_begin)
            return results
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()
            time_end = time.time()
            logging.warning("Subprocess attempt %d timed out after %.1f" % (i_try, time_end - time_begin))
    logging.error("Max number of tries (%d) for subprocess exceeded.\n" % max_tries)
    raise subprocess.TimeoutExpired(command, timeout)


def input_number(prompt):
    """
    Prompt for input that has to be a number
    :param prompt: 
    :return: 
    """
    while True:
        try: return st.parse_number(input(prompt))
        except (ValueError, TypeError): pass


def confirm(prompt):
    """
    Prompt for y/n input for confirmation.
    :param prompt: string message to use as prompt
    :return: True if y is pressed, False otherwise
    """
    while True:
        print(prompt, end='', flush=True)
        inp = getch().lower()
        if inp in ['y', 'n']:
            print(inp)
            return inp == 'y'
        print()


def print_overwrite(*line, sep=" "):
    """
    Print by overwriting the last print line. No newline is included here.
    :param line: string line to print
    :param sep: string separating each element in param line
    :return: 
    """
    sys.stdout.write("\r" + st.join(line, sep))
    sys.stdout.flush()


def get_terminal_width():
    """
    Get the number of characters that makes up the width of the terminal.
    Defaults to 80.
    :return: int terminal width
    """
    return shutil.get_terminal_size((80, 20))[0]

