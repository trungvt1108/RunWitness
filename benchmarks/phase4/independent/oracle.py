"""Observable adjudication receives exactly the detector input pair."""
import json


def judge(source_bytes, incident_bytes):
    source = json.loads(source_bytes)
    incident = json.loads(incident_bytes)
    component = incident['components'][0]
    expected = source.get('expected_runs', len(source['runs']))
    if expected != len(source['runs']):
        return 'abstain', 'abstain', 'run inventory open'
    conditional = False
    unresolved = False
    for run in source['runs']:
        workflow = json.loads(run['yaml'])
        definitions = workflow.get('jobs', {})
        if run['attempts'] != len(run['history']):
            unresolved = True
        for attempt in run['history']:
            if attempt['expected_jobs'] != len(attempt['jobs']):
                unresolved = True
            for job in attempt['jobs']:
                matches = [value for key, value in definitions.items()
                           if job['name'] == value.get('name', key)]
                if len(matches) != 1 or matches[0].get('uses'):
                    unresolved = True
                    continue
                definition = matches[0]
                steps = sorted(job['steps'], key=lambda value: value['number'])
                if not steps or steps[0]['name'] != 'Set up job':
                    unresolved = True
                    continue
                if job['conclusion'] not in ('success', 'failure', 'skipped'):
                    unresolved = True
                if job['conclusion'] == 'skipped' and any(s['conclusion'] != 'skipped' for s in steps):
                    unresolved = True
                if [s['number'] for s in steps] != list(range(1, len(steps)+1)):
                    unresolved = True
                carried = attempt['number'] > 1 and job.get('end', '') and attempt.get('started', '') and job['end'] < attempt['started']
                if carried:
                    unresolved = True
                    continue
                uses = [s for s in definition.get('steps', []) if 'uses' in s]
                for use in uses:
                    path, ref = use['uses'].split('@', 1)
                    target = component['repo'] + ('/' + component['path'] if component.get('path') else '')
                    pieces, wanted = path.split('/'), target.split('/')
                    if '/'.join(pieces[:2]).lower() != '/'.join(wanted[:2]).lower():
                        continue
                    if pieces[2:] != wanted[2:]:
                        unresolved = True
                        continue
                    if len(ref) == 40 and all(c in '0123456789abcdef' for c in ref) and ref not in component['shas']:
                        continue
                    label = use.get('name', 'Run '+use['uses'])
                    candidates = [s for s in steps if s['name'] == label]
                    declarations = [u for u in uses if u.get('name', 'Run '+u['uses']) == label]
                    if len(candidates) != 1 or len(declarations) != 1:
                        unresolved = True
                        continue
                    step = candidates[0]
                    if step['conclusion'] == 'skipped':
                        if any('##[group]Run '+use['uses'] in line for line in job.get('log', '').splitlines()):
                            unresolved = True
                        continue
                    unresolved = True
                    setup_conflict = any('Download action repository' in line and path in line and '(SHA:' in line and not any('(SHA:'+h+')' in line for h in component['shas']) for line in job.get('log', '').splitlines())
                    if ref in component['shas'] and step['conclusion'] in ('success', 'failure') and not setup_conflict:
                        conditional = True
                if any(value.get('uses') for value in definitions.values()):
                    unresolved = True
    primary = 'abstain' if unresolved else 'negative'
    projection = 'positive' if conditional else primary
    return primary, projection, ('entry channel unauthenticated or scope open' if unresolved else 'closed supplied direct-declaration scope')
