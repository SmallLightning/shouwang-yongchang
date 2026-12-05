"""Verify that the head stays joined and compare protected-pair overlap for all clips."""
import collections
import json
import sys
from pathlib import Path

work = Path(sys.argv[1])
docs = {tag: json.loads((work / 'checks' / (tag + '.json')).read_bytes())
        for tag in ('BASELINE','CANDIDATE')}

def samples(ranges):
    return {j for first, last in ranges for j in range(first, last + 1)}

def analyze(doc):
    result = {}
    head = {part for part in doc['parts'] if part.startswith('Head/')}
    for clip, pairs in doc['actions'].items():
        protected = {}
        neck_contact = set()
        adjacency = collections.defaultdict(set)
        head_edges = 0
        for name, data in pairs.items():
            overlap = samples(data['volume_overlap'])
            if data['category'] in ('hair_feature', 'body_or_hand') and overlap:
                protected[name] = sorted(overlap)
            if data['category'] == 'neck_connection':
                neck_contact.update(samples(data['contact']))
            if data['category'] == 'head_stack' and len(overlap) == doc['sample_count']:
                first, second = name.split(' | ')
                adjacency[first].add(second)
                adjacency[second].add(first)
                head_edges += 1
        seen = {'Head/face'}
        todo = list(seen)
        while todo:
            current = todo.pop()
            added = adjacency[current] - seen
            seen.update(added)
            todo.extend(added)
        result[clip] = {
            'head_parts': len(head),
            'continuously_joined_edges': head_edges,
            'detached_parts': sorted(head - seen),
            'neck_contact_samples': len(neck_contact),
            'protected_overlap': protected,
        }
    return result

result = {tag: analyze(doc) for tag, doc in docs.items()}
for clip, new in result['CANDIDATE'].items():
    old = result['BASELINE'][clip]
    assert not new['detached_parts'], (clip, new)
    assert new['neck_contact_samples'] >= old['neck_contact_samples'], clip
    added = {pair: sorted(set(indices) - set(old['protected_overlap'].get(pair, [])))
             for pair, indices in new['protected_overlap'].items()}
    assert not any(added.values()), (clip, {name: len(points) for name, points in added.items() if points})
    print(clip, 'head parts', new['head_parts'], 'neck contact', new['neck_contact_samples'],
          'protected overlap pairs', len(new['protected_overlap']))
result['samples_per_clip'] = docs['CANDIDATE']['sample_count']
(work / 'checks/CONNECTIONS.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
