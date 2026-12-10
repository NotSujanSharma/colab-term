# colab

A Google Colab terminal in your own terminal. No VS Code, no ngrok, no notebook.

It uses the same public API as the official [Colab VS Code extension](https://github.com/googlecolab/colab-vscode):

1. Google OAuth (loopback redirect + PKCE) with the extension's OAuth client.
2. `colaboratory.googleapis.com/v1beta/runtimes` to assign a runtime.
3. A websocket to `<runtime-url>/colab/tty` with the `X-Colab-Runtime-Proxy-Token` header,
   speaking `{"data": "..."}` / `{"cols": N, "rows": N}` JSON frames.

## Usage

Requires [`uv`](https://docs.astral.sh/uv/). Dependencies are declared inline in the script.

```sh
./colab login            # one-time: sign in through your browser
./colab                  # CPU runtime shell (reuses an assigned one if present)
./colab --gpu T4         # GPU runtime
./colab ls               # list assigned runtimes
./colab specs            # what you're eligible for
./colab rm               # release the runtime (or: rm <id> / rm --all)
```

Press `Enter` then `~.` to detach. The runtime stays assigned until you `colab rm` it
or Colab reclaims it when it goes idle.

The OAuth client config is extracted from the published extension package on first
run, not stored in this repo. Credentials live in `~/.config/colab-term/` (mode 600).

## Install

```sh
git clone https://github.com/NotSujanSharma/colab-term
ln -s "$PWD/colab-term/colab" ~/.local/bin/colab
```

## Disclaimer

Unofficial and not affiliated with Google. It relies on the same API and OAuth client as
the official extension, so it may break if Google changes either. Use within Colab's terms.

## License

MIT
