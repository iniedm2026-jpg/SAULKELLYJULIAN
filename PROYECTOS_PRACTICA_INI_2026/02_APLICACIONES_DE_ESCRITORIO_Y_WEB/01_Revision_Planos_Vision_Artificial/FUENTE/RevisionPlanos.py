"""Lanzador de la aplicación (también es el punto de entrada del ejecutable)."""
import multiprocessing
import sys

from rvp.app import main

if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(main())
