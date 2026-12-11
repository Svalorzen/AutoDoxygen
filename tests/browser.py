"""Stands in for a web browser in the serve test: saves the page at <url> to
<file>, then stops the docs server that opened it (its parent process) with
the signal Ctrl+C sends.

Usage: browser.py <url> <file>
"""
import os
import signal
import sys
import urllib.request

try:
    with urllib.request.urlopen(sys.argv[1], timeout=30) as response:
        page = response.read()
    with open(sys.argv[2], "wb") as file:
        file.write(page)
finally:
    os.kill(os.getppid(), signal.SIGINT)
