import unittest
from unittest.mock import patch

from lukhed_stocks.robinhood import Robinhood


def _raw_quote(symbol, last='342.340000'):
    return {
        "ask_price": "342.580000", "ask_size": 213, "bid_price": "342.440000", "bid_size": 12,
        "last_trade_price": last, "last_extended_hours_trade_price": "342.550000",
        "last_non_reg_trade_price": "342.550000", "previous_close": "341.540000",
        "adjusted_previous_close": "341.540000", "previous_close_date": "2026-12-22",
        "symbol": symbol, "trading_halted": False, "has_traded": True,
        "updated_at": "2026-12-23T22:25:06Z", "venue_last_trade_time": "2026-12-23T20:59:59.98Z",
        "venue_last_non_reg_trade_time": "2026-12-23T22:25:00.87Z",
        "instrument_id": "450dfc6d-5510-4d40-abfb-f633b7d9be3e", "state": "active",
    }


class TestGetQuotes(unittest.TestCase):

    @patch('lukhed_stocks.robinhood.rC.request_json')
    def test_parses_and_drops_unknown_symbols(self, mock_req):
        mock_req.return_value = {"results": [_raw_quote("AAPL"), None]}
        out = Robinhood(api_delay=0).get_quotes(['aapl', 'ZZZZQQ'])

        self.assertEqual(list(out), ['AAPL'])
        q = out['AAPL']
        self.assertEqual(q['last_trade_price'], 342.34)
        self.assertEqual(q['previous_close'], 341.54)
        self.assertEqual(q['bid_size'], 12)
        self.assertIsInstance(q['ask_size'], int)
        self.assertEqual(q['previous_close_date'], '2026-12-22')
        self.assertEqual(mock_req.call_args.kwargs['params'], {"symbols": "AAPL,ZZZZQQ"})

    @patch('lukhed_stocks.robinhood.rC.request_json')
    def test_single_symbol_and_missing_extended_price(self, mock_req):
        raw = _raw_quote("SPY")
        raw["last_extended_hours_trade_price"] = None
        mock_req.return_value = {"results": [raw]}
        out = Robinhood(api_delay=0).get_quotes('SPY')

        self.assertIsNone(out['SPY']['last_extended_hours_trade_price'])

    @patch('lukhed_stocks.robinhood.rC.request_json')
    def test_batches(self, mock_req):
        mock_req.return_value = {"results": []}
        Robinhood(api_delay=0).get_quotes([f"S{i}" for i in range(5)], batch_size=2)

        self.assertEqual(mock_req.call_count, 3)

    @patch('lukhed_stocks.robinhood.rC.request_json')
    def test_failed_request_returns_empty(self, mock_req):
        mock_req.return_value = None
        self.assertEqual(Robinhood(api_delay=0).get_quotes('AAPL'), {})


if __name__ == '__main__':
    unittest.main()
