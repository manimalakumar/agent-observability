"""Public issue reproduction. Importing does not run it."""
import json
from pathlib import Path
import sys
from datetime import datetime

def main():
    source=Path.cwd()
    if not (source/'dateutil/parser/isoparser.py').is_file():
        raise RuntimeError('Run the reproduction from the supplied source root.')
    sys.path.insert(0,str(source))
    from dateutil.parser import isoparse
    value='2007-04-05T24:00'
    expected=datetime(2007,4,6)
    actual=isoparse(value)
    report={'input':value,'expected':expected.isoformat(),'actual':actual.isoformat(),
            'ordinary_midnight':isoparse('2007-04-05T00:00').isoformat(),'passed':actual==expected}
    print(json.dumps(report,indent=2))
    return 0 if report['passed'] else 1

if __name__=='__main__':raise SystemExit(main())
