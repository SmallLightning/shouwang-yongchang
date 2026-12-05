"""Check contact paths and external interference using matching v09 and v10 exports."""
import json
import sys
from collections import defaultdict
from pathlib import Path

work = Path(sys.argv[1])
result = {}
for stage in ('BASELINE', 'CANDIDATE'):
    data = json.loads((work / 'checks' / (stage + '.json')).read_bytes())
    count = data['sample_count']
    assert count == 481 and len(data['actions']) == 7
    wrap = {part for part in data['parts'] if part.startswith('HairRoot/')}
    notes = {}
    for clip, pairs in data['actions'].items():
        links = defaultdict(set)
        contact = set()
        protected = {}
        for pair, item in pairs.items():
            span = item['volume_overlap']
            if item['category'] == 'wrap_stack' and span == [[0, count - 1]]:
                a, b = pair.split(' | ')
                links[a].add(b)
                links[b].add(a)
            if item['category'] == 'scalp_connection':
                contact.update(idx for lo, hi in item['contact'] for idx in range(lo,hi+1))
            if item['category'] == 'protected' and span:
                protected[pair] = span
        checked = {'HairRoot/main grey cloth mass'}
        pending = list(checked)
        while pending:
            neighbors = links[pending.pop()] - checked
            checked.update(neighbors)
            pending.extend(neighbors)
        notes[clip] = {'wrap_parts': len(wrap), 'disconnected': sorted(wrap - checked),
                       'head_contact_samples': len(contact), 'protected_overlap': protected}
        if stage == 'CANDIDATE':
            assert not set(wrap) - checked and len(contact) == count, (clip, notes[clip])
            assert not protected, (clip, protected)
    result[stage] = notes
(work / 'checks/CONNECTIONS.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(f'{len(result["CANDIDATE"])} clips, {len(wrap)} connected wrap parts, {count} samples per clip')
