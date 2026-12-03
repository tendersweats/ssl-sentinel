import datetime as dt
import unittest
from unittest.mock import patch
from sentinel import days_remaining, inspect

class Tests(unittest.TestCase):
    def test_expiry(self):
        now = dt.datetime(2027, 1, 1, tzinfo=dt.timezone.utc)
        self.assertEqual(days_remaining('Jan 31 00:00:00 2027 GMT', now), 30)
        self.assertEqual(days_remaining('Dec 31 00:00:00 2026 GMT', now), -1)

    @patch('sentinel.socket.create_connection', side_effect=TimeoutError('timeout'))
    def test_error(self, mock):
        self.assertEqual(inspect('example.com')['status'], 'error')

    @patch('sentinel.ssl.create_default_context')
    @patch('sentinel.socket.create_connection')
    def test_valid_connection(self, sock, context):
        conn = context.return_value.wrap_socket.return_value.__enter__.return_value
        conn.getpeercert.return_value = {'notAfter': 'Jan 31 00:00:00 2099 GMT'}
        conn.version.return_value = 'TLSv1.3'
        self.assertEqual(inspect('example.com')['status'], 'ok')
        context.return_value.wrap_socket.assert_called_once()
