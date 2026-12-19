from pathlib import Path
from tempfile import TemporaryDirectory

from persistedqueue import MessageBus


def main():
    with TemporaryDirectory() as directory:
        database = str(Path(directory) / "jobs.sqlite3")

        # First session: post work and close without claiming it.
        bus = MessageBus(database)
        try:
            queue = bus.create_queue("jobs")
            posted = queue.post(b"This message survives reopening")
        finally:
            bus.close()

        # Second session: reopen the same file and recover the work.
        bus = MessageBus(database)
        try:
            queue = bus.get_queue("jobs")
            claimed = queue.claim("worker-1")
            if claimed is None:
                raise RuntimeError("No persisted message available")
            assert claimed == posted
            queue.complete("worker-1", claimed)
            print("Persisted message recovered successfully")
        finally:
            bus.close()


if __name__ == "__main__":
    main()
