# PersistedQueue Consumer Validation

**Independent, executable validation of the published [PersistedQueue](https://pypi.org/project/persistedqueue/) library and its [public documentation](https://github.com/katedra-software/persisted-queue#readme).**

This Katedra Software repository is intentionally separate from the [PersistedQueue source repository](https://github.com/katedra-software/persisted-queue). It tests the experience of a developer installing from PyPI, helping detect packaging problems, broken examples, unexpected dependencies, and documentation drift.

## Principles

1. **Test as a consumer.** Import the package installed from PyPI, never the adjacent source checkout.
2. **Executable documentation.** Every runnable public README example has a corresponding script here.
3. **Keep both sides synchronized.** Copy code from the rendered library README into this project when validating it; update the public README when a tested example changes.
4. **Record evidence.** Keep the exact Python version, installed package version, commands, and results.
5. **Distinguish releases from candidates.** Test unpublished wheels in separate environments; don't mistake an editable install for a public release.

## Project layout

```text
persistedqueue_test/
├── .vscode/
├── examples/
│   ├── __init__.py
│   ├── example_01_quickstart.py
│   └── example_02_persistence.py
├── .gitignore
├── environment.yml
├── LICENSE
├── persistedqueue_test.code-workspace
└── README.md
```

Use `example_NN_topic.py` for future scripts. The `example_` prefix makes filenames ordinary Python module identifiers, and the numbers keep the examples ordered.

## Environment

The project uses Conda for isolation, but **PersistedQueue itself does not require Conda**. The intended `environment.yml` is:

```yaml
name: persistedqueue_user_test
channels:
  - conda-forge
dependencies:
  - python=3.12
  - pip
  - pip:
      - persistedqueue
```

The library has no third-party runtime dependencies. Example applications such as Duplicate Finder may have their own dependencies; don't add them here unless a specific consumer example needs them.

### First-time setup (Windows CMD)

1. In File Explorer, open the `persistedqueue_test` project folder, type `cmd` in the address bar, and press Enter. **This starts a new CMD window in the correct directory**, independently of VS Code terminals.
2. Create the environment:

   ```cmd
   conda env create -f environment.yml
   ```

3. Activate the environment named in `environment.yml`:

   ```cmd
   conda activate persistedqueue_user_test
   ```

4. Verify the interpreter, package metadata, and import location:

   ```cmd
   python --version
   python -m pip show persistedqueue
   python -c "import persistedqueue; print(persistedqueue.__file__)"
   ```

The import path should point into the active Conda environment's `Lib\site-packages`, not the PersistedQueue source tree. If the environment already exists, activate it instead of recreating it. Check names with `conda env list`.

## Validated examples

The following examples were independently exercised against **PersistedQueue 0.1.0** with **Python 3.12**. These are historical validation claims, **not** a statement that 0.1.0 is the latest available release.

### Example 01: Quick Start

**File:** [`examples/example_01_quickstart.py`](examples/example_01_quickstart.py)

Demonstrates an in-memory message bus, queue creation, posting, claiming, completion, and cleanup. An empty claim immediately after posting is treated as an unexpected condition.

```cmd
python examples\example_01_quickstart.py
```

Expected:

```text
Message processed successfully
```

### Example 02: Persistence

**File:** [`examples/example_02_persistence.py`](examples/example_02_persistence.py)

Demonstrates file-backed SQLite persistence by posting a message, closing the bus, reopening the same database with a new `MessageBus`, retrieving the queue, claiming the message, and completing it. A temporary directory keeps the example repeatable.

```cmd
python examples\example_02_persistence.py
```

Expected:

```text
Persisted message recovered successfully
```

This validates persistence across **bus instances**, not abrupt process termination or crash recovery.

### Run both examples

In a **new CMD window opened at the project root**, activate the environment, then run:

```cmd
conda activate persistedqueue_user_test
python examples\example_01_quickstart.py
python examples\example_02_persistence.py
```

If either script raises an exception, prints a warning unexpectedly, or produces different output, investigate before recording a pass.

## Retesting after a published release

For a quick check in the existing consumer environment:

```cmd
conda activate persistedqueue_user_test
python -m pip install --upgrade persistedqueue
python -m pip show persistedqueue
python -c "import persistedqueue; print(persistedqueue.__file__)"
python examples\example_01_quickstart.py
python examples\example_02_persistence.py
```

`--upgrade` installs the newest version available from the configured package index. **Always inspect `pip show`** rather than assuming which version was installed.

For a **clean release acceptance test**, create a fresh Conda environment with a unique name and install the desired public version using `python -m pip install persistedqueue==X.Y.Z`. Run the same examples in that environment. Do not reuse an environment with an editable library install.

### Development candidate testing

Before a new version reaches PyPI, build its wheel in the **library** repository with `python -m build` and install the resulting wheel into a **different fresh environment**. Record the wheel name, source Git commit, and version. Do not use `pip install -e` as evidence that a published distribution will work.

## Adding or changing an example

1. Choose one behavior that belongs in the public documentation: persistence, retries, worker ownership, transactions, and so on.
2. Create the next `examples/example_NN_topic.py` file.
3. Use `main()` and `if __name__ == "__main__": main()` so importing the module does not execute the example.
4. Import the **public** `persistedqueue` API; handle `claim()` returning `None` and close resources reliably.
5. Make output explicit. Use `TemporaryDirectory` for file-backed test data when appropriate.
6. Add or update the corresponding example in the **PersistedQueue library README**.
7. **Copy from the rendered README preview** into the consumer project and run it unchanged, as a real reader would.
8. Compare output to the README's documented result; fix any mismatch in both places.
9. Record the exact package/Python versions and outcome in the validation log.
10. Commit changes in the appropriate repositories. Keep documentation and examples synchronized.

**Rule:** A new README example is not labeled *independently validated* until it has actually run against the claimed version.

## Release validation checklist

- [ ] Fresh or deliberately updated consumer environment
- [ ] Python version recorded
- [ ] `python -m pip show persistedqueue` shows the intended version
- [ ] Import path resolves to the consumer environment's `site-packages`
- [ ] Quick Start executes and prints the expected result
- [ ] Persistence example executes and prints the expected result
- [ ] All other README examples execute as documented
- [ ] Public README and consumer scripts match
- [ ] Version, date, and results recorded below

### Validation log

| Date | Python | PersistedQueue | Source | Examples | Result |
|---|---|---|---|---|---|
| 2026-12 (day not recorded) | 3.12 | 0.1.0 | Published PyPI package | 01 Quick Start, 02 Persistence | Passed in independent consumer environment |
| 2026-12-17 | 3.12 | 0.1.1 | Production PyPI | 01 Quick Start, 02 Persistence | PASSED: TestPyPI and production upgrades from 0.1.0; both examples successful |

When testing 0.1.1 or later, **add a new row** rather than rewriting the historical 0.1.0 result. Record the exact date and patch version when available.

## Relationship to the library tests

The library's own five-phase regression suite tests implementation behavior and edge cases. This repository complements those tests by checking that the **installed public distribution** and **copyable documentation examples** work from a consumer's perspective.

- [PersistedQueue library](https://github.com/katedra-software/persisted-queue)
- [Library README](https://github.com/katedra-software/persisted-queue#readme)
- [Report a library issue](https://github.com/katedra-software/persisted-queue/issues)

## License

See this repository's `LICENSE` file. PersistedQueue is distributed under the MIT License.
