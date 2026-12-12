"""Independent behavioral contract, never included in either agent image."""
import json
from datetime import datetime, timedelta, time

def evaluate():
    from dateutil.parser import isoparse, isoparser
    rows=[]
    dates=[('day','2007-04-05',datetime(2007,4,6)),
           ('month','2007-04-30',datetime(2007,5,1)),
           ('year','2007-12-31',datetime(2008,1,1)),
           ('leap_entry','2008-02-28',datetime(2008,2,29)),
           ('leap_exit','2008-02-29',datetime(2008,3,1)),
           ('ordinary_february','2007-02-28',datetime(2007,3,1))]
    for name,day,following in dates:
        for ending in ['24','24:00','2400','24:00:00','24:00:00.000000']:
            for suffix,offset in [('',None),('Z',0),('+05:30',330),('-03:00',-180)]:
                value=day+'T'+ending+suffix
                try:
                    actual=isoparse(value)
                    passed=actual.replace(tzinfo=None)==following and actual.utcoffset()==(None if offset is None else timedelta(minutes=offset))
                    rows.append({'kind':'rollover','name':name,'input':value,'expected':following.isoformat(),'actual':actual.isoformat(),'passed':passed})
                except Exception as exc:rows.append({'kind':'rollover','input':value,'error':type(exc).__name__,'passed':False})
        for clock in ['00:00','00:00:00','12:34:56','23:59:59']:
            value=day+'T'+clock
            expected=datetime.fromisoformat(value)
            actual=isoparse(value)
            rows.append({'kind':'ordinary_control','input':value,'expected':expected.isoformat(),'actual':actual.isoformat(),'passed':actual==expected})
    for value in ['2007-04-05T24:01','2007-04-05T24:00:01','2007-04-05T24:00:00.000001','2007-04-05T25:00']:
        try:isoparse(value);passed=False
        except ValueError:passed=True
        rows.append({'kind':'invalid_control','input':value,'passed':passed})
    rows.append({'kind':'bare_time_control','input':'24:00','passed':isoparser().parse_isotime('24:00')==time(0)})
    return {'passed':all(row['passed'] for row in rows),'checks':len(rows),'failures':[row for row in rows if not row['passed']],'results':rows}

if __name__=='__main__':
    result=evaluate();print(json.dumps(result));raise SystemExit(0 if result['passed'] else 1)
