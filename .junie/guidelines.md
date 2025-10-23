Project-specific development guidelines

Overview
This repository contains scripts and templates for building and running Android Emulator containers, plus a small React frontend under js/. The Python tooling is packaged as emu-docker (Poetry-managed), with a CLI entry point emu-docker. Tests are primarily in pytest, with e2e tests that require Docker and, for some scenarios, KVM on Linux. The React app uses react-scripts and Jest.

Build and configuration
Python tooling (preferred via Poetry)
- Required: Python 3.10 (pyproject.toml declares python = ^3.10). Use pyenv or asdf if multiple Python versions are installed.
- Install Poetry (recommended):
  - curl -sSL https://install.python-poetry.org | python3 -
  - Ensure poetry is on your PATH (e.g., export PATH="$HOME/.local/bin:$PATH").
- Install dependencies (including dev tools):
  - poetry install --with dev
- Activate the Poetry shell (optional):
  - poetry shell
- Run the CLI:
  - poetry run emu-docker --help

Alternative: run tests via tox without Poetry-managed venv
- Install tox (isolated build is enabled in tox.ini):
  - pipx install tox  # or pip install --user tox
- Run tests (tox builds a wheel and runs pytest inside an isolated env):
  - tox

Docker requirements
- Many features and e2e tests assume Docker is installed and available on PATH.
- On Linux, KVM is required for running hardware-accelerated emulators. Tests marked with linux require KVM & Docker.

Android SDK
- Some tests/utilities expect ANDROID_SDK_ROOT to be defined (see tests/e2e/utils.py usage):
  - export ANDROID_SDK_ROOT=/path/to/android/sdk
- platform-tools/adb may be probed at $ANDROID_SDK_ROOT/platform-tools/adb.

Templates and images
- Templates for Dockerfiles and AVDs are under emu/templates/.
- System/Emulator images are addressed by human-readable identifiers like "R google_apis x86_64". Retrieval/build logic is under emu/containers/ and emu/android_release_zip.py.

JavaScript frontend
- Node.js 16+ is recommended; Node 22 also works in CI but consider compatibility with react-scripts 5.
- From js/ directory:
  - npm ci  # or npm install
  - npm start  # development server
  - Configuration files for Dockerized web frontends are under js/docker/ and js/develop/.

Testing
Python tests (pytest via tox or directly)
- Layout: tests/ contains unit tests and tests/e2e/ contains end-to-end tests.
- Markers declared in tox.ini:
  - slow: long-running tests
  - e2e: tests that require Docker and remote image availability
  - linux: tests that require KVM & Docker (Linux-only)
- Running everything (if you have Docker, network, and optionally KVM):
  - poetry run pytest
  - or: tox
- Running fast unit tests only (recommended by default):
  - poetry run pytest -m "not e2e and not linux and not slow"
- Running a single test file or test:
  - poetry run pytest tests/test_template_writer.py::test_write  -q
- Useful environment variables:
  - ANDROID_SDK_ROOT: points to SDK root so tests can locate adb.
- Network and registry: Some e2e tests validate remote images availability (tests/e2e/test_docker_container.py::test_can_pull). Ensure internet access or skip them with -m filters above.

JavaScript tests (Jest via react-scripts)
- From js/ directory after npm ci:
  - CI=true npm test -- --watchAll=false
- Running a single test:
  - CI=true npm test -- App.test.js --watchAll=false

How to add a new Python test and run it
- Create a file under tests/, e.g., tests/test_demo_junie.py with the following content:
  
  import os
  
  def test_demo_environment_has_expected_files():
      # Verify key project files exist
      assert os.path.exists('pyproject.toml')
      assert os.path.isdir('emu')
  
- Run only this test (fast, no external deps):
  - poetry run pytest -q tests/test_demo_junie.py
- Clean up if it was only for demonstration:
  - git rm tests/test_demo_junie.py  # or simply delete the file

Guidelines for e2e tests
- Docker daemon must be running and you must be able to pull/push images if tests interact with registries.
- For tests that build images (e.g., tests/e2e/test_docker_container.py::test_can_build), ensure adequate disk space and network access.
- To develop iteratively without Docker/KVM, always use the marker filters:
  - poetry run pytest -m "not e2e and not linux"

Additional development information
Code style and formatting
- Black is included in dev dependencies. Use:
  - poetry run black .
- Follow PEP 8 for general style; keep imports tidy and avoid unused imports.

Versioning
- The project uses python-versioneer (see setup.cfg and versioneer.py). Version is derived from git tags following pep440 style. Do not manually edit emu/_version.py.

CLI entry points and modules
- Main entry point for the CLI is emu.emu_docker:main (exposed as emu-docker via Poetry). Use this to manually exercise functionality while developing.
- Key packages:
  - emu/containers/: container orchestration, Docker interactions, progress tracking.
  - emu/templates/: template Dockerfiles and AVD configs.
  - emu/android_release_zip.py: image retrieval/build logic.
  - emu/docker_config.py: Docker configuration specifics.

Troubleshooting tips
- If pytest cannot find modules, ensure you run from repository root so tests import emu.* correctly.
- On macOS, linux-marked tests will be skipped; on CI without Docker, use -m filters to skip e2e tests.
- If react-scripts test runner consumes too much memory on recent Node versions, set NODE_OPTIONS:
  - export NODE_OPTIONS=--max-old-space-size=4096

Reproducible local environment tips
- Prefer Poetry for Python reproducibility and npm ci for JS. Tox can be used for a clean test environment without polluting your system Python.
- Pinning is managed by Poetry; if you need a legacy interpreter, create a dedicated virtualenv with Python 3.10 explicitly.

Notes on container build scripts
- Shell helpers like run.sh, run-with-gpu.sh, and create_web_container.sh assume Docker is installed and configured. Review their environment variable usage before running.

Operational checklist before running full test suite
- Docker daemon running and logged in if private registries are used.
- ANDROID_SDK_ROOT set if adb discovery is needed.
- Adequate disk space for pulling/building images.
- Network access allowed to reach remote image sources.

