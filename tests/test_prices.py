import unittest
import pandas as pd
from grid_insight.prices import market_index,align_market_index
from grid_insight.data import ElexonError

class FakeClient:
    def __init__(self,records):self.records=records;self.calls=[]
    def _get(self,endpoint,params):self.calls.append(params);return pd.DataFrame(self.records)

class PriceTests(unittest.TestCase):
    def test_provider_filter_zero_volume_and_negative_prices(self):
        raw=[dict(settlementDate='2026-09-01',settlementPeriod=1,dataProvider='APXMIDP',price=-10,volume=10),dict(settlementDate='2026-09-01',settlementPeriod=2,dataProvider='APXMIDP',price=0,volume=0),dict(settlementDate='2026-09-01',settlementPeriod=1,dataProvider='N2EXMIDP',price=20,volume=10),dict(settlementDate='2026-09-02',settlementPeriod=1,dataProvider='APXMIDP',price=40,volume=1)]
        x=market_index('2026-09-01','2026-09-01',client=FakeClient(raw))
        self.assertEqual(x.observed_mid_gbp_mwh.tolist(),[-10])
        r=pd.DataFrame({'settlement_date':['2026-09-01']*2,'settlement_period':[1,2]})
        y=align_market_index(r,x)
        self.assertEqual(y.observed_mid_gbp_mwh.iloc[0],-10)
        self.assertTrue(pd.isna(y.observed_mid_gbp_mwh.iloc[1]))
    def test_conflicting_duplicate_rejected(self):
        row=dict(settlementDate='2026-09-01',settlementPeriod=1,dataProvider='APXMIDP',price=5,volume=3)
        with self.assertRaises(ElexonError):market_index('2026-09-01','2026-09-01',client=FakeClient([row,row]))
    def test_uk_dst_query_bounds(self):
        row=dict(settlementDate='2026-10-25',settlementPeriod=1,dataProvider='APXMIDP',price=5,volume=3)
        c=FakeClient([row]);market_index('2026-10-25','2026-10-25',client=c)
        self.assertEqual((pd.Timestamp(c.calls[0]['to'])-pd.Timestamp(c.calls[0]['from'])).total_seconds(),25*3600)
