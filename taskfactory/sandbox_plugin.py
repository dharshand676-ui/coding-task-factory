"""Pytest plugin injected into every sandboxed run: blocks network and optionally shuffles order."""
import os
import random
import socket


def pytest_configure(config):
    def _blocked(*args, **kwargs):
        raise RuntimeError("network access is disabled in the Coding Task Factory sandbox")

    socket.socket.connect = _blocked
    socket.socket.connect_ex = _blocked
    socket.create_connection = _blocked
    socket.getaddrinfo = _blocked


def pytest_collection_modifyitems(config, items):
    if os.environ.get("FACTORY_SHUFFLE") == "1":
        random.Random(int(os.environ.get("FACTORY_SEED", "0"))).shuffle(items)
