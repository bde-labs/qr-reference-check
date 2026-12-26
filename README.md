A saved Swiss QR reference is 27 digits, and the last digit is a modulo 10 recursive check.

[![Checks](https://github.com/bde-labs/qr-reference-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/qr-reference-check/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen) ![MIT](https://img.shields.io/badge/license-MIT-green)

## Quickstart

```sh
uvx --from git+https://github.com/bde-labs/qr-reference-check qr-reference-check samples/clean.txt
pipx install git+https://github.com/bde-labs/qr-reference-check
python3 -B -m qr_reference_check samples/clean.txt
```

From a checkout of this project:

```sh
python3 -B -m qr_reference_check samples/clean.txt
```

```text
qr-reference-check 210000000003139471430009017
```

`samples/bad-check.txt` changes the last digit to 6. That file prints `error bad-check`.

## What it checks

The stored reference is 27 digits. Grouping spaces are not part of the stored form. The last digit is the check digit. Processing runs from left to right. The first carry is 0. The digit selects the column and the carry selects the row. The cell is the next carry. The check digit is the last column of the final row, which is 0 when the carry is 0 and otherwise 10 minus the carry.

The published body `21000000000313947143000901` ends at carry 3, so the check digit is 7. Changing that body's last digit from 1 to 2 ends at carry 5, so the check digit is 5. Twenty-six zeros also end at carry 0, so the check digit is 0, and the 27-zero reference is rejected as all zeros.

A space, a letter, or any other byte outside ASCII digits is `bad-char`. Any length other than 27 is `bad-length`. More than 64 raw bytes is `too-large`. One trailing line feed is ignored. A carriage return is `bad-char`.

## Scope and non-goals

The tool reads one saved file and works offline. It does not look up an account, draw a QR code, check an IBAN, or check an ISO 11649 creditor reference. A path that cannot be read prints `error unreadable` and does not repeat the path.

## Contributing

Issues, fixtures, and pull requests are welcome. From this directory, run `bash check`. It uses the Python standard library and does not need a network connection.
