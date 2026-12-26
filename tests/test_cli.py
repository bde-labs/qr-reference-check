import random
import subprocess
import sys
import unittest

from qr_reference_check.cli import HELP, TABLE, decide

REF = b'210000000003139471430009017'
SUCCESS = b'qr-reference-check ' + REF + b'\n'
USAGE = b'usage: qr-reference-check <file>\n'


class Tests(unittest.TestCase):
    def check_decision(self, raw, code):
        self.assertEqual(decide(raw), (b'error ' + code + b'\n', 1))

    def run_cli(self, *args, module='qr_reference_check', input=b'', env=None):
        return subprocess.run([sys.executable, '-B', '-m', module, *args], input=input,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)

    def assert_usage(self, *args):
        result = self.run_cli(*args)
        self.assertEqual((result.stdout, result.stderr, result.returncode), (b'', USAGE, 2))

    def test_annex_example_passes(self): self.assertEqual(decide(REF), (SUCCESS, 0))
    def test_annex_example_lf_passes(self): self.assertEqual(decide(REF + b'\n'), (SUCCESS, 0))
    def test_carry_5_passes(self):
        raw = b'210000000003139471430009025'
        self.assertEqual(decide(raw), (b'qr-reference-check ' + raw + b'\n', 0))
    def test_carry_5_wrong_digit_fails(self): self.check_decision(b'210000000003139471430009027', b'bad-check')
    def test_annex_wrong_last_digit_fails(self): self.check_decision(REF[:-1] + b'6', b'bad-check')
    def test_all_zero_rejected(self): self.check_decision(b'0' * 27, b'all-zero')
    def test_twenty_six_zeros_plus_one_bad_check(self): self.check_decision(b'0' * 26 + b'1', b'bad-check')
    def test_carry_0_nonzero_passes(self):
        raw = b'260000000000000000000000000'
        self.assertEqual(decide(raw), (b'qr-reference-check ' + raw + b'\n', 0))
    def test_grouped_spaces_bad_char(self): self.check_decision(b'21 00000 00003 13947 14300 09017', b'bad-char')
    def test_letter_bad_char(self): self.check_decision(REF[:-1] + b'A', b'bad-char')
    def test_unicode_digit_bad_char(self): self.check_decision(REF[:-1] + chr(0x0667).encode(), b'bad-char')
    def test_nul_bad_char(self): self.check_decision(REF[:-1] + chr(0).encode(), b'bad-char')
    def test_plus_bad_char(self): self.check_decision(REF[:-1] + b'+', b'bad-char')
    def test_slash_bad_char(self): self.check_decision(REF[:-1] + b'/', b'bad-char')
    def test_tab_bad_char(self): self.check_decision(REF[:-1] + b'\t', b'bad-char')
    def test_empty_bad_length(self): self.check_decision(b'', b'bad-length')
    def test_lone_lf_bad_length(self): self.check_decision(b'\n', b'bad-length')
    def test_twenty_six_digits_bad_length(self): self.check_decision(b'0' * 26, b'bad-length')
    def test_twenty_eight_digits_bad_length(self): self.check_decision(b'0' * 28, b'bad-length')
    def test_sixty_four_digits_bad_length(self): self.check_decision(b'0' * 64, b'bad-length')
    def test_cr_bad_char(self): self.check_decision(b'\r', b'bad-char')
    def test_crlf_bad_char(self): self.check_decision(REF + b'\r\n', b'bad-char')
    def test_two_lf_bad_char(self): self.check_decision(REF + b'\n\n', b'bad-char')
    def test_lf_in_middle_bad_char(self): self.check_decision(REF[:10] + b'\n' + REF[10:], b'bad-char')
    def test_too_large_65(self): self.check_decision(b'0' * 65, b'too-large')
    def test_too_large_even_if_prefix_valid(self): self.check_decision(REF + b'x' * 38, b'too-large')

    def test_every_matrix_cell(self):
        prefixes = ('', '7', '5', '8', '2', '9', '3', '6', '4', '1')
        table = (
            (0, 9, 4, 6, 8, 2, 7, 1, 3, 5), (9, 4, 6, 8, 2, 7, 1, 3, 5, 0),
            (4, 6, 8, 2, 7, 1, 3, 5, 0, 9), (6, 8, 2, 7, 1, 3, 5, 0, 9, 4),
            (8, 2, 7, 1, 3, 5, 0, 9, 4, 6), (2, 7, 1, 3, 5, 0, 9, 4, 6, 8),
            (7, 1, 3, 5, 0, 9, 4, 6, 8, 2), (1, 3, 5, 0, 9, 4, 6, 8, 2, 7),
            (3, 5, 0, 9, 4, 6, 8, 2, 7, 1), (5, 0, 9, 4, 6, 8, 2, 7, 1, 3))
        for carry in range(10):
            for digit in range(10):
                body = (prefixes[carry] + str(digit)).zfill(26).encode()
                check = (10 - table[carry][digit]) % 10
                raw = body + str(check).encode()
                with self.subTest(carry=carry, digit=digit):
                    if raw == b'0' * 27:
                        self.check_decision(raw, b'all-zero')
                    else:
                        self.assertEqual(decide(raw), (b'qr-reference-check ' + raw + b'\n', 0))
                        self.check_decision(body + str((check + 1) % 10).encode(), b'bad-check')

    def test_missing_path_unreadable(self):
        result = self.run_cli('missing-reference-file')
        self.assertEqual((result.stdout, result.stderr, result.returncode), (b'error unreadable\n', b'', 1))
    def test_directory_unreadable(self):
        result = self.run_cli('samples')
        self.assertEqual((result.stdout, result.stderr, result.returncode), (b'error unreadable\n', b'', 1))
    def test_no_args_usage(self): self.assert_usage()
    def test_two_args_usage(self): self.assert_usage('a', 'b')
    def test_unknown_flag_usage(self): self.assert_usage('-x')
    def test_double_dash_usage(self): self.assert_usage('--')
    def test_newline_argument_one_stderr_line(self): self.assert_usage('a\nb', 'c')
    def test_help_short(self):
        result = self.run_cli('-h')
        self.assertEqual((result.stdout, result.stderr, result.returncode), (HELP, b'', 0))
    def test_help_long(self):
        result = self.run_cli('--help')
        self.assertEqual((result.stdout, result.stderr, result.returncode), (HELP, b'', 0))
    def test_help_with_extra_is_usage(self): self.assert_usage('-h', 'a')
    def test_help_columns(self):
        expected = (b'qr-reference-check <file>\n\nCheck one saved Swiss QR reference.\n'
                    b'The reference is 27 digits. The last digit is the modulo 10 recursive check digit.\n'
                    b'Twenty-seven zeros are rejected even when that check digit matches.\n'
                    b'A match prints qr-reference-check and those 27 digits.\n')
        for columns in ('40', '120'):
            env = {'COLUMNS': columns}
            result = self.run_cli('--help', env=env)
            self.assertEqual(result.stdout, expected)
            self.assertEqual(result.stdout.split(), expected.split())
            self.assertEqual((result.stderr, result.returncode), (b'', 0))
    def test_dash_path_is_not_stdin(self):
        result = self.run_cli('-', input=REF)
        self.assertEqual((result.stdout, result.stderr, result.returncode), (b'error unreadable\n', b'', 1))
    def test_module_main(self):
        result = self.run_cli('samples/clean.txt')
        self.assertEqual((result.stdout, result.stderr, result.returncode), (SUCCESS, b'', 0))
    def test_module_cli(self):
        result = self.run_cli('samples/clean.txt', module='qr_reference_check.cli')
        self.assertEqual((result.stdout, result.stderr, result.returncode), (SUCCESS, b'', 0))
    def test_cli_main_guard(self):
        result = subprocess.run([sys.executable, '-B', 'qr_reference_check/cli.py', 'samples/clean.txt'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual((result.stdout, result.stderr, result.returncode), (SUCCESS, b'', 0))
    def test_sample_clean(self):
        result = self.run_cli('samples/clean.txt')
        self.assertEqual((result.stdout, result.returncode), (SUCCESS, 0))
    def test_sample_bad_check(self):
        result = self.run_cli('samples/bad-check.txt')
        self.assertEqual((result.stdout, result.returncode), (b'error bad-check\n', 1))
    def test_error_does_not_echo_marker(self):
        output, status = decide(b'NOT-A-CODE')
        self.assertEqual((output, status), (b'error bad-char\n', 1))
        self.assertNotIn(b'NOT-A-CODE', output)
    def test_leading_zeros_kept(self):
        raw = b'260000000000000000000000000'
        self.assertIn(raw, decide(raw)[0])
    def test_fuzz_seed_closed_set(self):
        rng = random.Random(10)
        errors = {b'error ' + code + b'\n' for code in (b'bad-char', b'bad-length', b'all-zero', b'bad-check', b'too-large')}
        for _ in range(200):
            raw = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 70)))
            output, status = decide(raw)
            self.assertTrue((status == 1 and output in errors) or (status == 0 and output.startswith(b'qr-reference-check ')))
    def test_generated_body_round_trip(self):
        rng = random.Random(27)
        for _ in range(40):
            body = bytes(48 + rng.randrange(10) for _ in range(26))
            carry = 0
            for digit in body:
                carry = TABLE[carry][digit - 48]
            check = (10 - carry) % 10
            raw = body + str(check).encode()
            if body == b'0' * 26:
                self.check_decision(raw, b'all-zero')
            else:
                self.assertEqual(decide(raw), (b'qr-reference-check ' + raw + b'\n', 0))
                self.check_decision(body + str((check + 1) % 10).encode(), b'bad-check')
    def test_usage_exit_2_no_stdout(self): self.assert_usage('a', 'b')
    def test_newline_path_is_unreadable(self):
        result = self.run_cli('missing\nreference')
        self.assertEqual((result.stdout, result.stderr, result.returncode), (b'error unreadable\n', b'', 1))


if __name__ == '__main__':
    unittest.main()
