# gputty

**A real terminal on Google Colab and Kaggle GPUs, from your own terminal.**

No VS Code. No browser tab. No ngrok or SSH tunnels. One command and you're in a shell on a
T4 / L4 / A100 / TPU box, ready to `pip install`, `git clone` and train.

```console
$ kaggle-term --gpu
Starting a NvidiaTeslaT4 session on you/kaggle-term…
Connected to Kaggle session 380591095 (NvidiaTeslaT4)  (Enter ~. to detach)
/kaggle/working# nvidia-smi --query-gpu=name,memory.total --format=csv
name, memory.total [MiB]
Tesla T4, 15360 MiB
Tesla T4, 15360 MiB
```

| Command       | Backend        | Hardware                                  |
| ------------- | -------------- | ----------------------------------------- |
| `colab`       | Google Colab   | CPU, GPU (T4, L4, A100… per your plan), TPU |
| `kaggle-term` | Kaggle         | CPU, 2× T4 GPU, TPU v5e-8                 |

Each tool is a single Python file run by [`uv`](https://docs.astral.sh/uv/). There's nothing to
install beyond `uv`, which fetches the one dependency (`websockets`) on first run.

## Install

```sh
git clone https://github.com/NotSujanSharma/gputty ~/.local/share/gputty
ln -s ~/.local/share/gputty/colab       ~/.local/bin/colab
ln -s ~/.local/share/gputty/kaggle-term ~/.local/bin/kaggle-term
```

Make sure `~/.local/bin` is on your `PATH`. Update later with `git -C ~/.local/share/gputty pull`.

Requirements: Python 3.10+ and `uv`. Tested on Linux; macOS should work (POSIX terminal APIs only).

## colab

```sh
colab login              # once: sign in with Google in your browser
colab                    # CPU runtime (reuses one you already have)
colab --gpu T4           # GPU runtime: T4, L4, A100, … (see `colab specs`)
colab --tpu V5E1         # TPU runtime
colab --highmem          # high-RAM shape (combine with the above)
colab specs              # what your account is eligible for
colab ls                 # assigned runtimes
colab rm                 # release the runtime (or: rm <id> / rm --all)
```

## kaggle-term

```sh
kaggle auth login        # once, via the official Kaggle CLI (or set KAGGLE_API_TOKEN)
kaggle-term              # CPU session (reuses a running one)
kaggle-term --gpu        # 2× T4 GPU session
kaggle-term --tpu        # TPU v5e-8 session
kaggle-term ls           # sessions started by kaggle-term
kaggle-term rm           # stop the session (or: rm <id> / rm --all)
```

Sessions run in a private, empty notebook named `<you>/kaggle-term`, created on first use. Pass
`--notebook owner/slug` to use one of your own notebooks (and its attached datasets) instead.

## Detaching and quotas

Press **Enter, then `~.`** to detach, like ssh. Detaching ends your shell but **leaves the
runtime/session running and consuming quota** until you `rm` it or the provider's idle timeout
kicks in. Run long jobs under `nohup` or `tmux` if you want them to survive a detach.

Both tools also accept `-h` / `--help` anywhere.

## How it works

**colab** uses the same public API as Google's official
[Colab VS Code extension](https://github.com/googlecolab/colab-vscode):

1. Google OAuth (loopback redirect + PKCE) using the extension's OAuth client. Its config is
   read from the published extension package on first run, not stored in this repo.
2. `colaboratory.googleapis.com/v1beta/runtimes` to assign or list runtimes.
3. A websocket to the runtime's `/colab/tty` endpoint, authenticated with the runtime proxy token.

**kaggle-term** uses the Kaggle API that ships with Kaggle's own SDK:

1. `CreateKernelSession` starts an interactive session and returns its Jupyter server URL.
2. Kaggle's proxy blocks Jupyter's terminal websocket, so kaggle-term opens the kernel's
   websocket instead and runs a few lines of Python in the kernel that fork `bash` on a PTY.
3. Terminal I/O and resizes are relayed over Jupyter comm messages.

Credentials and session URLs stay local, in `~/.config/colab-term/` and `~/.config/kaggle-term/`
(mode 600).

## Disclaimer

Unofficial and not affiliated with Google or Kaggle. `colab` reuses the official Colab
extension's API and OAuth client, and `kaggle-term` uses an undocumented Kaggle API call, so
either may break if those change. Use within the
[Colab](https://research.google.com/colaboratory/faq.html) and
[Kaggle](https://www.kaggle.com/terms) terms of service.

## License

[MIT](LICENSE)
