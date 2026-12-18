# inkscape-monorepo

[![License: GPL v3 or later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg)](LICENSE)
[![Inkscape: 1.4](https://img.shields.io/badge/Inkscape-1.4-000000?logo=inkscape&logoColor=white)](https://inkscape.org/)
[![Output: extension .zip](https://img.shields.io/badge/output-extension%20.zip-0a7bbb)](#usage)
[![Docker: aljazmc/inkscape-debian](https://img.shields.io/badge/Docker-aljazmc%2Finkscape--debian-2496ed?logo=docker&logoColor=white)](https://hub.docker.com/r/aljazmc/inkscape-debian)
[![CI: local, act](https://img.shields.io/badge/CI-local%2C%20act-6b4fbb?logo=githubactions&logoColor=white)](#continuous-integration)

A monorepo of Inkscape extensions for [inkscape.org](https://inkscape.org/gallery/=extension/), written in Python with `inkex`. Each extension has its own folder; a shared test runner and packer sit at the root.

## Repository layout

| Path | Purpose |
| --- | --- |
| `<extension>/` | One extension: `<extension>.inx`, which describes it to Inkscape, and `<extension>.py`, its effect, which defines `__version__`. For example `starter/`. |
| `test.py` | Runs the extension's `test_<extension>()` function: the effect with `inkex` on a drawing, then the extension installed into Inkscape and run on a virtual display. |
| `build.py` | Checks an extension and packs it into `build/<extension>-<version>.zip`. |
| `.github/act/ci.yml` | The local continuous integration workflow. |
| `.github/workflows/publish.yml` | The publishing workflow. Only its `lint` job (ShellCheck and Ruff) is active until there is something to publish. |

## Extensions

`starter/` adds **Extensions > Starter > Starter**, which draws a blue square of a given size in the middle of the page. It also serves as the template for new extensions:

1. Copy `starter/` to `<name>/` and rename both files to `<name>`.
2. Change the `<id>`, `<name>` and parameters in the `.inx` file, and the effect in the `.py` file.
3. Add a `test_<name>()` function to `test.py`.

[How to Write Extensions](https://inkscape.org/develop/extensions/) covers the rest.

## Usage

Inkscape, Python and Ruff run in Docker, in [`aljazmc/inkscape-debian`](https://hub.docker.com/r/aljazmc/inkscape-debian), the same image the CI uses, so nothing needs to be installed on the host:

```sh
./project.sh test starter      # test the extension with inkex and in Inkscape
./project.sh build starter     # check and pack it into build/starter-1.0.0.zip
./project.sh lint              # lint with Ruff
./project.sh fix               # apply Ruff's fixes
./project.sh inkscape <args>   # run any Inkscape command, e.g. ./project.sh inkscape --version
./project.sh clean [-n]        # remove build/ and the caches (-n only lists them)
./project.sh shell             # open a shell in the container
```

`docker-compose.yml` runs every command as the host user on the repository, so the files it writes belong to that user. The image is pinned by tag and digest. `build/` is ignored by git. To try a package in Inkscape, use **Extensions > Manage Extensions > Install Package**, or unpack it into the folder shown under **Edit > Preferences > System > User extensions**.

`clean` removes only files that git ignores and does not track, so it never touches a committed file or a secret. It works from any directory and prints nothing unless something fails.

## Continuous integration

The CI runs locally only, with [act](https://github.com/nektos/act), never on GitHub:

```sh
gh act --trust-project-actrc
```

act reads `.actrc`, which runs `.github/act/ci.yml` in `aljazmc/inkscape-debian`. Without `--trust-project-actrc`, act ignores the container options in `.actrc`, which mount the output volume. The workflow lints with Ruff, tests and packs every extension, and copies the packages to the `inkscape-monorepo-ci` Docker volume, under `build/`.

## Publishing

`.github/workflows/publish.yml` stays commented out until there is something to publish, except for its `lint` job, which runs ShellCheck and Ruff on a tag or when started manually. To enable publishing, remove the `# ` at the start of the remaining lines; the publishing job then runs after `lint`.

Once enabled, the workflow runs on GitHub's `ubuntu-latest` with Ubuntu's Inkscape. Started manually, it tests and packs an extension. On a tag `<extension>-v<version>`, for example `starter-v1.0.0`, it also attaches the package to a GitHub release. inkscape.org does not offer an upload API yet, so the package has to be uploaded there manually, in the Extensions category; it appears in the Extension Manager once a reviewer has approved it.

## License

Copyright (c) 2026 aljazmc. Licensed under the [GNU General Public License v3.0 or later](LICENSE), the license of Inkscape, whose `inkex` library the extensions use.
