import os
import sys

TABLE = (
    (0, 9, 4, 6, 8, 2, 7, 1, 3, 5),
    (9, 4, 6, 8, 2, 7, 1, 3, 5, 0),
    (4, 6, 8, 2, 7, 1, 3, 5, 0, 9),
    (6, 8, 2, 7, 1, 3, 5, 0, 9, 4),
    (8, 2, 7, 1, 3, 5, 0, 9, 4, 6),
    (2, 7, 1, 3, 5, 0, 9, 4, 6, 8),
    (7, 1, 3, 5, 0, 9, 4, 6, 8, 2),
    (1, 3, 5, 0, 9, 4, 6, 8, 2, 7),
    (3, 5, 0, 9, 4, 6, 8, 2, 7, 1),
    (5, 0, 9, 4, 6, 8, 2, 7, 1, 3),
)

HELP = (b'qr-reference-check <file>\n\n'
        b'Check one saved Swiss QR reference.\n'
        b'The reference is 27 digits. The last digit is the modulo 10 recursive check digit.\n'
        b'Twenty-seven zeros are rejected even when that check digit matches.\n'
        b'A match prints qr-reference-check and those 27 digits.\n')
USAGE = b'usage: qr-reference-check <file>\n'


def decide(raw):
    if len(raw) >= 65:
        return b'error too-large\n', 1
    if raw.endswith(b'\n'):
        raw = raw[:-1]
    if any(byte < 48 or byte > 57 for byte in raw):
        return b'error bad-char\n', 1
    if len(raw) != 27:
        return b'error bad-length\n', 1
    if raw == b'0' * 27:
        return b'error all-zero\n', 1
    carry = 0
    for byte in raw[:26]:
        carry = TABLE[carry][byte - 48]
    if raw[26] - 48 != (10 - carry) % 10:
        return b'error bad-check\n', 1
    return b'qr-reference-check ' + raw + b'\n', 0


def main(argv=None):
    if argv is None:
        argv = sys.argv
    args = argv[1:]
    if len(args) == 1 and args[0] in ('-h', '--help'):
        sys.stdout.buffer.write(HELP)
        return 0
    if len(args) != 1 or (args[0].startswith('-') and args[0] != '-'):
        sys.stderr.buffer.write(USAGE)
        return 2
    try:
        with open(args[0], 'rb') as source:
            raw = source.read(65)
    except OSError:
        sys.stdout.buffer.write(b'error unreadable\n')
        return 1
    output, status = decide(raw)
    sys.stdout.buffer.write(output)
    return status


if __name__ == '__main__':
    sys.exit(main())
