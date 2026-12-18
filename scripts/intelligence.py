"""Wrapper tương thích: tạo Environmental Intelligence qua CLI/package src."""
import sys

from air_quality.cli import main


if __name__ == '__main__':
    raise SystemExit(main(['dashboard', '--style', 'intelligence', *sys.argv[1:]]))
