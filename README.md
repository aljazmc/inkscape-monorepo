# inkscape-monorepo

[![License: GPL v3 or later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg)](LICENSE)
[![Inkscape: 1.4](https://img.shields.io/badge/Inkscape-1.4-000000?logo=inkscape&logoColor=white)](https://inkscape.org/)
[![Output: extension .zip](https://img.shields.io/badge/output-extension%20.zip-0a7bbb)](#running-things)
[![Docker: aljazmc/inkscape-debian](https://img.shields.io/badge/Docker-aljazmc%2Finkscape--debian-2496ed?logo=docker&logoColor=white)](https://hub.docker.com/r/aljazmc/inkscape-debian)
[![CI: local, act](https://img.shields.io/badge/CI-local%2C%20act-6b4fbb?logo=githubactions&logoColor=white)](#ci)

Inkscape extensions for [inkscape.org](https://inkscape.org/gallery/=extension/), written in Python with `inkex`: one folder an extension, and a test runner and a packer at the root.

| Path | What it is |
| --- | --- |
| `<extension>/` | An extension: `<extension>.inx`, which describes it to Inkscape, and `<extension>.py`, its effect, with `__version__`, e.g. `starter/`. |
| `test.py` | Runs `test_<extension>()` of `test.py`: the effect with `inkex` on a drawing, and the extension installed into Inkscape and run there on a virtual display. |
| `build.py` | Checks an extension and packs it into `build/<extension>-<version>.zip`. |
| `.github/act/ci.yml` | The local CI. |
| `.github/workflows/publish.yml` | Publishing, commented out until there is something to publish, but for its job `lint`, ShellCheck and Ruff. |

## An extension

`starter/` adds **Extensions > Starter > Starter**: a blue square of the given size in the middle of the page. A new extension: copy `starter/` to `<name>/`, rename both files to `<name>`, change the `<id>`, `<name>` and parameters of the `.inx` and the effect of the `.py`, and add a `test_<name>()` to `test.py`. See [How to Write Extensions](https://inkscape.org/develop/extensions/) for the rest.

## Running things

Inkscape, Python and Ruff run in Docker, in [`aljazmc/inkscape-debian`](https://hub.docker.com/r/aljazmc/inkscape-debian), the image of the CI, nothing is installed on the host:

```sh
./project.sh test starter      # test it with inkex and in Inkscape
./project.sh build starter     # build/starter-1.0.0.zip
./project.sh lint              # lint with Ruff
./project.sh fix               # write the fixes of Ruff
./project.sh inkscape <args>   # any Inkscape command, e.g. ./project.sh inkscape --version
./project.sh clean [-n]        # remove build/ and the caches (-n only lists it)
./project.sh shell             # a shell in the container
```

`clean` removes only what git ignores and does not track, so never a committed file or a secret, works from whichever directory it is run, and prints nothing unless something fails.

`docker-compose.yml` runs them as the host user on the repository; `build/` is ignored by git. To try a package in Inkscape: **Extensions > Manage Extensions > Install Package**, or unpack it into the folder of **Edit > Preferences > System > User extensions**.

## CI

The CI is local only, run from the root with `gh act --trust-project-actrc` ([act](https://github.com/nektos/act)), never on GitHub. It reads `.actrc`; act ignores its container options, which mount the volume, without `--trust-project-actrc`. `.actrc` runs `.github/act/ci.yml` in `aljazmc/inkscape-debian`: it lints with Ruff, tests and packs every extension and copies the packages into the `inkscape-monorepo-ci` Docker volume, under `build/`.

## Publishing

`.github/workflows/publish.yml` is commented out until there is something to publish, but for its job `lint`, ShellCheck and Ruff, which runs on a tag or by hand: remove the `# ` at the start of the other lines to enable the rest, which then runs after `lint`. Enabled, it runs on GitHub's own `ubuntu-latest`, with Ubuntu's Inkscape installed there: run by hand, it tests and packs an extension; on a tag `<extension>-v<version>`, e.g. `starter-v1.0.0`, it also attaches the package to a GitHub release. inkscape.org has no upload API yet, so the package is uploaded there by hand, in the category Extensions, and reaches the Extension Manager once a reviewer has vetted it.

## License

Copyright (c) 2026 aljazmc. Licensed under the [GNU General Public License v3.0 or later](LICENSE), the license of Inkscape, whose inkex the extensions import.
