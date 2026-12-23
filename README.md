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
| `<extension>/tests/` | The extension's own tests, which `build.py` leaves out of its package. |
| `tests/` | The universal tests, which every extension passes. It is not an extension. |
| `test.py` | Runs the universal tests of `tests/` and then the extension's own tests. A test is a function `test_<what>(module, folder)` in a file `test_<what>.py`; `run_inkex()` runs the effect with `inkex` on a drawing, `run_inkscape()` the extension installed into Inkscape on a virtual display. |
| `build.py` | Checks an extension and packs it into `build/<extension>-<version>.zip`. |
| `.github/act/ci.yml` | The local continuous integration workflow. |
| `.github/packages.sh` | The packages, their versions and release tags, shared by the local CI and the release workflow. |
| `.github/workflows/publish.yml` | The release workflow. Only its `lint` job (ShellCheck and Ruff) is active until there is something to release. |

## Extensions

`starter/` adds **Extensions > Starter > Starter**, which draws a blue square of a given size in the middle of the page. It also serves as the template for new extensions:

1. Copy `starter/` to `<name>/` and rename both files to `<name>`.
2. Change the `<id>`, `<name>` and parameters in the `.inx` file, and the effect in the `.py` file.
3. Change the tests in its `tests/` folder.

[How to Write Extensions](https://inkscape.org/develop/extensions/) covers the rest.

## Usage

Inkscape, Python and Ruff run in Docker, in [`aljazmc/inkscape-debian`](https://hub.docker.com/r/aljazmc/inkscape-debian), the same image the CI uses, so nothing needs to be installed on the host:

```sh
./project.sh test starter      # test the extension with inkex and in Inkscape
./project.sh build starter     # check and pack it into build/starter-1.0.0.zip
./project.sh check [name]      # test and build every extension, or one, as the release workflow does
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

## Naming conventions

An extension's folder, its `.inx` file and its script share one name, `<name>/<name>.inx` and `<name>/<name>.py`; the `<id>` of the `.inx` is a reverse domain name, such as `org.aljazmc.starter`, and `__version__` in the script is a semantic version. A release is tagged `<name>-v<version>`, and its file is `<name>-<version>.zip`: for example, `starter-v1.0.0` and `starter-1.0.0.zip`.

## Releases

Each extension is a package of its own: it is tested, versioned and released independently, while the tooling at the root is shared. `.github/packages.sh` defines the packages, the folders with an `.inx` file, versioned by the `__version__` of their script, for the local CI and the release workflow alike:

```sh
.github/packages.sh list                 # the packages
.github/packages.sh tag starter          # the release tag of one, starter-v1.0.0
.github/packages.sh unreleased           # the packages whose version has no release yet
```

`.github/workflows/publish.yml` releases on every push to `main`: each package whose version has no tag `<package>-v<version>` yet is tested and packed, released on GitHub with that tag, its `.zip`, and the commits since its previous release as notes, and made ready for inkscape.org. inkscape.org does not offer an upload API yet, so the package is uploaded there manually, in the Extensions category, as the summary of the run says; it appears in the Extension Manager once a reviewer has approved it. Raising a package's version is therefore what releases it; a package that changed without a new version only produces a warning. A failed job can be rerun, as it keeps the release of its first run. To run the same checks locally, before raising a version or at any other time, use `./project.sh check`, or `./project.sh check <package>` for one package.

The workflow stays commented out until there is something to release, except for its `lint` job, which runs ShellCheck and Ruff on every push to `main`. To enable it, remove the `# ` at the start of the remaining lines; the header of the file lists what has to be set up before the first run.

## License

Copyright (c) 2026 aljazmc. Licensed under the [GNU General Public License v3.0 or later](LICENSE), the license of Inkscape, whose `inkex` library the extensions use.
