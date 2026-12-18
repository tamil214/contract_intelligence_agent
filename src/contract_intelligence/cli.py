"""Command-line interface for Contract Intelligence."""

import argparse

from contract_intelligence import __version__


def main() -> None:
    """Entry point for the ``contract`` command."""
    parser = argparse.ArgumentParser(
        prog="contract",
        description="Contract Intelligence - contract obligation and risk copilot.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"contract-intelligence {__version__}",
    )
    parser.parse_args()
