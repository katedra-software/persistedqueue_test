# PersistedQueue Consumer Validation

An **independent consumer project** for testing the published [PersistedQueue](https://pypi.org/project/persistedqueue/) Python package and verifying examples in its [public README](https://github.com/katedra-software/persisted-queue#readme).

This project is deliberately **separate from the PersistedQueue source repository**. Its purpose is to catch errors that library-internal tests can miss: incorrect installation instructions, broken public API examples, unexpected dependencies, and documentation that no longer matches a published release.

## Principles

1. **Test as a user.** Install `persistedqueue` from PyPI, not from a neighboring source checkout.
2. **Keep examples executable.** Each public README example should have a matching script here.
3. **Keep the library and example in sync.** A validated example change must be copied back into the public README.
4. **Make results reproducible.** Record the Python and PersistedQueue versions used for every release check.
5. **Separate published and development testing.** Never mistake a local editable installation for a PyPI release.

## Project layout

```text
persistedqueue_test/
├── .vscode/
├── examples/
│   ├── __init__.py
│   └── example_01_quickstart.py
├── .gitignore
├── environment.yml
├── LICENSE
├── persistedqueue_test.code-workspace
└── README.md
```

Additional examples belong under `examples/` and use the convention `example_NN_topic.py`, such as `example_02_persistence.py`. The `example_` prefix makes filenames valid Python identifiers for ordinary imports. The `__init__.py` file allows the examples directory to be imported as a package.

## Environment

The project's `environment.yml` declares Python 3.12 from conda-forge and installs the **published** PersistedQueue distribution with pip:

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

> **Naming note:** The environment name in this file is `persistedqueue_user_test`. If you have already created a Conda environment with a different name, activate that actual name instead. Use `conda env list` to check.

PersistedQueue does not require Conda; this project uses it to keep the test environment isolated and reproducible. The package has no third-party runtime dependencies.

### First-time setup (Windows CMD)

1. Open File Explorer at the **consumer project root**, type `cmd` in the address bar, and press Enter. This opens a new CMD window in the correct directory, independently of VS Code's other terminals.
2. Create the environment:

   ```cmd
   conda env create -f environment.yml
   ```

3. Activate it:

   ```cmd
   conda activate persistedqueue_user_test
   ```

4. Verify the interpreter and installed distribution:

   ```cmd
   python --version
   python -m pip show persistedqueue
   python -c "import persistedqueue; print(persistedqueue.__file__)"
   ```

   The import path should point into this environment's `Lib\site-packages`, **not** the PersistedQueue source repository.

## Run the current Quick Start

From the **consumer project root**, with `persistedqueue_user_test` active:

```cmd
python examples\example_01_quickstart.py
```

Expected:

```text
Message processed successfully
```

The example opens an in-memory SQLite bus, creates a queue, posts a binary payload, claims it, completes it, and closes the bus. The warning branch is deliberately more informative than a generic empty-queue message:

```python
print("[WARNING] No message available after posting")
```

Because this script has just posted a message, an empty claim would be unexpected. **An in-memory database does not prove persistence across restarts.** A separate persistence example should use a file-backed database.

## Retest after a new published release

From a **new CMD window** in the consumer project root:

```cmd
conda activate persistedqueue_user_test
python -m pip install --upgrade persistedqueue
python -m pip show persistedqueue
python examples\example_01_quickstart.py
```

Record the installed version and outcome in the release log below. Note that `pip install --upgrade` tests the newest release available on the configured index; it does **not** necessarily test a local development change.

For a completely clean install, create a **new environment** with a distinct name, rather than relying on packages left over from an earlier test. For a specific published release, temporarily pin the requirement to `persistedqueue==X.Y.Z` and recreate the environment.

## Validate a development candidate (separate mode)

When testing changes **before** they reach PyPI, build a wheel in the library repository using `python -m build`, then install that wheel into a **separate, fresh test environment**. Keep this distinct from the environment used to validate the public release. Record the wheel filename, version, and Git commit tested.

Do **not** use `pip install -e` against the library source for consumer-release validation: editable installs can hide packaging problems.

## Adding an example

1. Choose a narrow public behavior to demonstrate, for example persistence, retries, worker ownership, or transactions.
2. Create `examples/example_NN_topic.py` using the next available number.
3. Put runnable logic in `main()` and use an entry-point guard:

   ```python
   def main():
       # Demonstrate one public behavior.
       pass

   if __name__ == "__main__":
       main()
   ```

4. Import only the public `persistedqueue` API, plus standard-library modules when needed. Do not import the library's private source modules.
5. Handle expected conditions explicitly (for example, `claim()` returning `None`). Close resources in `finally` or an appropriate context manager.
6. Make the result observable with clear success and warning messages. Use temporary files or directories for persistent-data examples, and clean them up.
7. Run the example from a clean consumer environment. Confirm its output and inspect its import location.
8. Copy the **validated** example into the public PersistedQueue README, or link to it when it is too long for a quick-start section.
9. Verify the README instructions by following them verbatim, then commit the example and documentation changes together when appropriate.

Avoid examples that require `blake3` or the Duplicate Finder application's dependencies unless the example is explicitly about that separate application.

## Release validation checklist

For each new published release:

- [ ] Fresh or explicitly updated consumer environment
- [ ] `python --version` recorded
- [ ] `python -m pip show persistedqueue` confirms the intended version
- [ ] Import resolves to the consumer environment's `site-packages`
- [ ] Every documented example executes successfully
- [ ] Warnings, exceptions, and output match the documented behavior
- [ ] Any changed examples are reflected in the library README
- [ ] Results recorded below, including failures and fixes

### Validation log

| Date | Python | PersistedQueue | Source | Examples run | Result / notes |
|---|---|---|---|---|---|
| YYYY-MM-DD | 3.12.x | 0.1.0 | Production PyPI | `example_01_quickstart.py` | Fill in after the reproducible check |

Do not mark a release validated until you have actually run the examples against that release.

## Relationship to the library test suite

This project **complements**, but does not replace, PersistedQueue's internal regression tests. The library repository tests implementation details and edge cases; this project checks the **installed public distribution and its documented usage**.

- [PersistedQueue repository](https://github.com/katedra-software/persisted-queue)
- [Public README](https://github.com/katedra-software/persisted-queue#readme)
- [Report a library issue](https://github.com/katedra-software/persisted-queue/issues)

## License

See this project's `LICENSE` file. PersistedQueue itself is distributed under the MIT License.
