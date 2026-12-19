from persistedqueue import MessageBus


def main():
    bus = MessageBus(":memory:")
    try:
        queue = bus.create_queue("jobs")
        posted = queue.post(b"Hello, PersistedQueue!")

        claimed = queue.claim("worker-1")

        if claimed is not None:
            assert claimed == posted
            queue.complete("worker-1", claimed)
            print("Message processed successfully")
        else:
            print("[WARNING] No message available after posting")
    finally:
        bus.close()


if __name__ == "__main__":
    main()
