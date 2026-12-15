"""Run a labeled evaluation and save actual scores and usage."""
import json
from collections import defaultdict
from pathlib import Path
from assistant import CampusAssistant

ROOT = Path(__file__).resolve().parent

def evaluate():
    bot = CampusAssistant()
    cases = json.loads((ROOT / 'evaluation.json').read_text())
    results, usage = [], defaultdict(float)
    groups = defaultdict(lambda: {'passed': 0, 'total': 0})
    for case in cases:
        output = bot.ask(case['question'])
        grounded = (output['answer'] == output['evidence'] and bool(output['source'])) if output['status'] == 'answered' else output['source'] is None
        passed = output['status'] == case['status'] and output['source'] == case['source'] and grounded
        groups[case['status']]['total'] += 1
        groups[case['status']]['passed'] += int(passed)
        for k, v in output['usage'].items():
            usage[k] += v
        results.append({'expected': case, 'actual': output, 'passed': passed})
    total = len(results)
    passed = sum(r['passed'] for r in results)
    report = {'total': total, 'passed': passed, 'accuracy': round(passed/total, 4), 'by_expected_status': dict(groups),
              'usage_totals': dict(usage), 'mean_latency_ms': round(sum(r['actual']['latency_ms'] for r in results)/total, 3), 'cases': results}
    (ROOT / 'scores.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k != 'cases'}, indent=2))
    for r in results:
        if not r['passed']:
            print('FAIL:', r['expected']['question'], '=>', r['actual']['status'], r['actual']['source'])

if __name__ == '__main__':
    evaluate()
