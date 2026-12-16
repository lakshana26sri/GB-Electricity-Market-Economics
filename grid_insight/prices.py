"""Observed Elexon Market Index Data, kept separate from modelled costs."""
from datetime import date, timedelta
import numpy as np
import pandas as pd
from .data import ElexonClient, ElexonError


def market_index(start_date, end_date, provider='APXMIDP', client=None):
    """Retrieve provider-specific MID, in GBP/MWh, for inclusive UK settlement dates.

    APXMIDP is an Elexon market index provider, not a day-ahead price. Periods
    with zero trade volume are omitted, not treated as zero-priced trades.
    No weighted blend across providers, interpolation or synthetic fallback.
    """
    start=date.fromisoformat(str(start_date));end=date.fromisoformat(str(end_date))
    if end<start or (end-start).days>30:raise ValueError('Select 1–31 days.')
    if provider not in ('APXMIDP','N2EXMIDP'):raise ValueError('Unknown MID provider.')
    client=client or ElexonClient(); pieces=[]
    day=start
    while day<=end:
        next_day=day+timedelta(days=1)
        frm=pd.Timestamp(day.isoformat(),tz='Europe/London').tz_convert('UTC')
        to=pd.Timestamp(next_day.isoformat(),tz='Europe/London').tz_convert('UTC')
        raw=client._get('/balancing/pricing/market-index',{'from':frm.isoformat(),'to':to.isoformat(),'format':'json'})
        if not raw.empty:
            required={'settlementDate','settlementPeriod','dataProvider','price','volume'}
            if not required.issubset(raw):raise ElexonError('Market index response is missing expected fields.')
            raw=raw[(raw['settlementDate']==day.isoformat()) & (raw['dataProvider']==provider)].copy()
            if not raw.empty:pieces.append(raw)
        day=next_day
    if not pieces:raise ElexonError(f'No {provider} market-index records in selected dates.')
    frame=pd.concat(pieces,ignore_index=True)
    for col in ['settlementPeriod','price','volume']:
        frame[col]=pd.to_numeric(frame[col],errors='coerce')
    if not np.isfinite(frame[['settlementPeriod','price','volume']].to_numpy()).all():raise ElexonError('Invalid MID values.')
    if (frame['volume']<0).any() or ((frame.settlementPeriod%1)!=0).any():raise ElexonError('Invalid MID volume or period.')
    keys=['settlementDate','settlementPeriod']
    if frame.duplicated(keys).any():raise ElexonError('Duplicate market-index records; cannot choose a revision safely.')
    frame=frame[frame.volume>0].rename(columns={'settlementDate':'settlement_date','settlementPeriod':'settlement_period','price':'observed_mid_gbp_mwh','volume':'mid_volume_mwh'})
    if frame.empty:raise ElexonError('No positive-volume market-index observations for this provider.')
    frame['settlement_period']=frame.settlement_period.astype(int)
    return frame[['settlement_date','settlement_period','observed_mid_gbp_mwh','mid_volume_mwh']].sort_values(['settlement_date','settlement_period']).reset_index(drop=True)


def align_market_index(results, prices):
    """Left join on settlement keys; missing prices stay missing."""
    keys=['settlement_date','settlement_period']
    if results.duplicated(keys).any() or prices.duplicated(keys).any():raise ValueError('Duplicate settlement periods in input.')
    return results.merge(prices,on=keys,how='left',validate='one_to_one')
