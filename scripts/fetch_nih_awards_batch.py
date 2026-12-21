"""Collect RePORTER records in batches of 40 project numbers."""

from fetch_nih_awards import update_cache

if __name__ == "__main__":
    update_cache(batch_size=40)
