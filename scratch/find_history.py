import glob, json, os, datetime

for p in glob.glob(os.path.expanduser('~') + '/AppData/Roaming/**/User/History/**/entries.json', recursive=True):
    try:
        with open(p, 'r', encoding='utf-8') as f:
            data = json.load(f)
            resource = data.get('resource', '')
            entries = data.get('entries', [])
            print(f"Resource: {resource} ({len(entries)} versions)")
            d = os.path.dirname(p)
            for e in entries:
                ts = e.get('timestamp')
                dt = datetime.datetime.fromtimestamp(ts/1000) if ts else 'N/A'
                print(f"   file: {os.path.join(d, e.get('id'))} | time: {dt}")
    except Exception as ex:
        print(f"Error {p}: {ex}")
