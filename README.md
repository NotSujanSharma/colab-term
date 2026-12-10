# colab-term

Google Colab and Kaggle terminals in your own terminal. No VS Code, no ngrok, no browser.

- [`colab`](#colab): a shell on a Colab runtime
- [`kaggle-term`](#kaggle-term): a shell on a Kaggle notebook session (CPU, T4 x2 GPU or TPU)

## colab

A Google Colab terminal in your own terminal.

It uses the same public API as the official [Colab VS Code extension](https://github.com/googlecolab/colab-vscode):

1. Google OAuth (loopback redirect + PKCE) with the extension's OAuth client.
2. `colaboratory.googleapis.com/v1beta/runtimes` to assign a runtime.
3. A websocket to `<runtime-url>/colab/tty` with the `X-Colab-Runtime-Proxy-Token` header,
   speaking `{"data": "..."}` / `{"cols": N, "rows": N}` JSON frames.

### Usage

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

## kaggle-term

Kaggle has no terminal API, and its Jupyter proxy blocks Jupyter's terminal websocket. So `kaggle-term`:

1. Starts an interactive session via the Kaggle API's `CreateKernelSession` (the same call the
   Kaggle SDK exposes). The operation returns the session's Jupyter URL.
2. Opens the kernel's websocket and runs a few lines of Python in it that fork `bash` on a PTY.
3. Relays the PTY over Jupyter comm messages, with resize support.

By default sessions run in a private, empty notebook `<you>/kaggle-term`, created on first use
(saved without running). Use `--notebook owner/slug` to run in one of your own notebooks instead.

```sh
kaggle auth login             # one-time, if you haven't (or set KAGGLE_API_TOKEN)
./kaggle-term                 # CPU session (reuses a running one if present)
./kaggle-term --gpu           # T4 GPU session
./kaggle-term --tpu           # TPU v5e-8 session
./kaggle-term ls              # sessions started by kaggle-term
./kaggle-term rm              # stop the session (or: rm <id> / rm --all)
```

Press `Enter` then `~.` to detach. That ends the shell but leaves the session running and using
quota until `kaggle-term rm` or Kaggle's idle timeout. Session URLs (which embed an access token)
are kept in `~/.config/kaggle-term/sessions.json` (mode 600).

## Install

```sh
git clone https://github.com/NotSujanSharma/colab-term ~/.local/share/colab-term
ln -s ~/.local/share/colab-term/colab ~/.local/bin/colab
ln -s ~/.local/share/colab-term/kaggle-term ~/.local/bin/kaggle-term
```

## Disclaimer

Unofficial and not affiliated with Google or Kaggle. `colab` relies on the same API and OAuth client
as the official Colab extension; `kaggle-term` relies on an undocumented Kaggle API call. Either may
break if Google or Kaggle change things. Use within Colab's and Kaggle's terms.

## License

MIT
