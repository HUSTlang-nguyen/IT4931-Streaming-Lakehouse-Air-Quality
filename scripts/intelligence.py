"""Alias cũ: cập nhật dashboard duy nhất Chất lượng không khí Hà Nội."""
import sys

from air_quality.cli import main


if __name__ == '__main__':
    raise SystemExit(main(['dashboard', *sys.argv[1:]]))
