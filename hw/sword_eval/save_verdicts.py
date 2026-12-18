#!/usr/bin/env python3
"""Save blind-judge verdicts that came back inline (the judge agent has no file-write tool).

Reads the orchestrator session's sub-agent output logs, finds the verdict JSON object in each
(the object that has "packet", "evaluator", "frames"), validates it, and writes it to
<out>/<unit>_<A|B>.json, named from its "packet" value. Never overwrites a file a judge wrote itself
unless --force.
"""
import argparse, glob, json, os, sys

def find_verdict(text):
    # Scan for a balanced top-level JSON object that parses and has the verdict keys.
    dec = json.JSONDecoder()
    i = text.find('{')
    while i != -1:
        try:
            obj, end = dec.raw_decode(text[i:])
            if isinstance(obj, dict) and {'packet', 'evaluator', 'frames'} <= set(obj):
                return obj
        except ValueError:
            pass
        i = text.find('{', i + 1)
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--logs', required=True, help='tool-outputs dir of the orchestrator session')
    ap.add_argument('--out', required=True)
    ap.add_argument('--prefix', default='', help='only evaluators whose name starts with this')
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    n = 0
    for log in sorted(glob.glob(os.path.join(a.logs, 'invoke_sub_agent-*.log'))):
        text = open(log, encoding='utf-8', errors='replace').read()
        obj = find_verdict(text)
        if obj is None and '&quot;' in text:
            import html
            obj = find_verdict(html.unescape(text))
        if obj is None or not str(obj.get('evaluator', '')).startswith(a.prefix):
            continue
        name = obj['packet'].replace('/', '_') + '.json'
        dst = os.path.join(a.out, name)
        if os.path.exists(dst) and not a.force:
            print('keep   ', name); continue
        json.dump(obj, open(dst, 'w'), indent=1)
        v = [f.get('verdict') for f in obj['frames'].values()]
        print('saved  ', name, len(v), 'frames', {k: v.count(k) for k in ('PASS', 'MINOR', 'FAIL')},
              len(obj.get('strips', {})), 'strips')
        n += 1
    print(n, 'saved')

if __name__ == '__main__':
    main()
