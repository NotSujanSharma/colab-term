# gputty

[![PyPI](https://img.shields.io/pypi/v/gputty)](https://pypi.org/project/gputty/)
[![CI](https://github.com/NotSujanSharma/gputty/actions/workflows/ci.yml/badge.svg)](https://github.com/NotSujanSharma/gputty/actions/workflows/ci.yml)

**A real terminal on Google Colab and Kaggle GPUs, from your own terminal.**

No VS Code. No browser tab. No ngrok or SSH tunnels. One command and you're in a shell on a
T4 / L4 / A100 / TPU machine, ready to `pip install`, `git clone` and train.

```console
$ gputty kaggle --gpu
Starting a NvidiaTeslaT4 session on you/gputty…
Connected to Kaggle session 380591095 (NvidiaTeslaT4)  (Enter ~. to detach)
/kaggle/working# nvidia-smi --query-gpu=name,memory.total --format=csv
name, memory.total [MiB]
Tesla T4, 15360 MiB
Tesla T4, 15360 MiB
```

| Backend          | Hardware                                     | Shell survives detach |
| ---------------- | -------------------------------------------- | --------------------- |
| `gputty colab`   | CPU, GPU (T4, L4, A100… per your plan), TPU  | yes (runs in tmux)    |
| `gputty kaggle`  | CPU, 2× T4 GPU, TPU v5e-8                    | no                    |

## Install

```sh
uv tool install gputty      # with uv (recommended)
pipx install gputty         # or with pipx
uvx gputty --help           # or try it without installing
```

Requires Python 3.10+ on Linux or macOS. Upgrade with `uv tool upgrade gputty` (or
`pipx upgrade gputty`). To run the latest unreleased code, install from Git instead:
`uv tool install git+https://github.com/NotSujanSharma/gputty`.

## Google Colab

```sh
gputty colab login           # once: sign in with Google in your browser
gputty colab                 # CPU runtime (reuses one you already have)
gputty colab --gpu           # T4 GPU; or --gpu L4, --gpu A100, … (see `specs`)
gputty colab --tpu           # TPU runtime
gputty colab --highmem       # high-RAM shape (combine with the above)
gputty colab specs           # runtime types your account is eligible for
gputty colab ls              # assigned runtimes
gputty colab rm              # release the runtime (or: rm <id> / rm --all)
```

## Kaggle

```sh
kaggle auth login            # once, via the official Kaggle CLI (or set KAGGLE_API_TOKEN)
gputty kaggle                # CPU session (reuses a running one)
gputty kaggle --gpu          # 2× T4 GPU session
gputty kaggle --tpu          # TPU v5e-8 session
gputty kaggle ls             # sessions started by gputty
gputty kaggle rm             # stop the session (or: rm <id> / rm --all)
```

Sessions run in a private, empty notebook named `<you>/gputty`, created on first use. Pass
`--notebook owner/slug` to use one of your own notebooks (and its attached datasets) instead.

## Detaching and quotas

Press **Enter, then `~.`** to detach, like ssh. Detaching **leaves the runtime/session running
and consuming quota** until you `rm` it or the provider's idle timeout kicks in.

On Colab your shell lives in tmux, so it is still there when you reconnect. On Kaggle each
connection starts a fresh shell; run long jobs with `nohup … &` so they survive a detach.

`-h` / `--help` works on every command.

## How it works

**Colab** uses the same public API as Google's official
[Colab VS Code extension](https://github.com/googlecolab/colab-vscode):

1. Google OAuth (loopback redirect + PKCE) using the extension's OAuth client. Its config is
   read from the published extension package on first run, not stored in this repo.
2. `colaboratory.googleapis.com/v1beta/runtimes` to assign or list runtimes.
3. A websocket to the runtime's `/colab/tty` endpoint, authenticated with the runtime proxy token.

**Kaggle** uses the API that ships with Kaggle's own SDK:

1. `CreateKernelSession` starts an interactive session and returns its Jupyter server URL.
2. Kaggle's proxy blocks Jupyter's terminal websocket, so gputty opens the kernel's websocket
   instead and runs a few lines of Python in the kernel that fork `bash` on a PTY.
3. Terminal I/O and resizes are relayed over Jupyter comm messages.

Credentials and session URLs stay on your machine in `~/.config/gputty/` (mode 600).

## Development

```sh
git clone https://github.com/NotSujanSharma/gputty && cd gputty
uv run gputty --help          # run from source
uv build                      # build sdist + wheel into dist/
```

Releases: bump `__version__` in `src/gputty/__init__.py`, commit, then push a matching `vX.Y.Z`
tag. The release workflow builds the package, publishes it to PyPI and creates a GitHub release.

## Disclaimer

Unofficial and not affiliated with Google or Kaggle. The Colab backend reuses the official Colab
extension's API and OAuth client, and the Kaggle backend uses an undocumented Kaggle API call, so
either may break if those change. Use within the
[Colab](https://research.google.com/colaboratory/faq.html) and
[Kaggle](https://www.kaggle.com/terms) terms of service.

## License

[MIT](LICENSE)
