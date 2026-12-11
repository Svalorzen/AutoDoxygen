"""Serves a folder of HTML pages at http://127.0.0.1:<port>/ until stopped with
Ctrl+C, and optionally opens it in a web browser. AutoDoxygen's
autodoc_<project>_serve targets run it.

Usage: serve.py <folder> [--port <port>] [--open]
"""
import argparse
import functools
import http.server
import sys
import threading
import webbrowser


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    """Serves files without logging every request to the terminal."""

    def log_message(self, format, *args):
        pass


def open_browser(url):
    if not webbrowser.open(url):
        print("Could not open a web browser; open the address above yourself.",
              flush=True)


def main():
    parser = argparse.ArgumentParser(description="Serves a folder of HTML pages.")
    parser.add_argument("folder", help="the folder to serve")
    parser.add_argument("--port", type=int, default=8000,
                        help="the port to serve on; 0 picks any free port")
    parser.add_argument("--open", action="store_true",
                        help="open the pages in a web browser")
    args = parser.parse_args()

    handler = functools.partial(QuietHandler, directory=args.folder)
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    except OSError as error:
        sys.exit(f"Could not serve the docs on port {args.port}: {error.strerror}. "
                 "Pick another port with -DAUTODOXY_SERVE_PORT=<port>, or 0 for "
                 "any free one.")
    with server:
        url = f"http://127.0.0.1:{server.server_address[1]}/"
        print(f"Serving the docs at {url}; press Ctrl+C to stop.", flush=True)
        if args.open:
            # From a thread, as some browser commands only return once the
            # browser is closed, and the server must answer it meanwhile.
            threading.Thread(target=open_browser, args=(url,), daemon=True).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
