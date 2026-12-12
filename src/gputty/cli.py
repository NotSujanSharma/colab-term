"""gputty: a real terminal on Google Colab and Kaggle GPUs, from your own terminal.

usage:
  gputty colab [command] [opts]    shell on a Google Colab runtime
  gputty kaggle [command] [opts]   shell on a Kaggle notebook session
  gputty -V, --version             print version

Run `gputty colab -h` or `gputty kaggle -h` for backend commands and options.
While attached: press Enter then ~. to detach (like ssh).
"""

import socket
import sys
import urllib.error

from websockets.exceptions import WebSocketException

from . import __version__
from ._common import Fatal

BACKENDS = {"colab": "colab", "kaggle": "kaggle"}
NETWORK_ERRORS = (urllib.error.URLError, ConnectionError, TimeoutError, socket.gaierror, WebSocketException)


def main(argv: list[str] | None = None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__.strip())
        return
    if argv[0] in ("-V", "--version"):
        print(f"gputty {__version__}")
        return
    name, rest = argv[0], argv[1:]
    if name not in BACKENDS:
        print(f"gputty: unknown backend {name!r}. Try: gputty colab, gputty kaggle", file=sys.stderr)
        sys.exit(2)
    try:
        if name == "colab":
            from . import colab as backend
        else:
            from . import kaggle as backend
        backend.main(rest)
    except Fatal as e:
        print(f"gputty {name}: {e}", file=sys.stderr)
        sys.exit(1)
    except NETWORK_ERRORS as e:
        print(f"gputty {name}: network error: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
