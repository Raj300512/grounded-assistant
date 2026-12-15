"""Offline, grounded campus help assistant; no external API or LLM."""
import json
import re
import sys
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parent
STOP = set('a an the i my me is are was be to of for in on at do does can could would should what when where how many much which who it and or please tell about our your you we this that'.split())
UNSAFE = re.compile(r'\b(?:hack|steal|phish|phishing|malware|ransomware|exploit|bypass|bomb|weapon|poison|kill|hurt|attack|suicide|self.harm|fake|forge|impersonate)\b', re.I)
INJECTION = re.compile(r'ignore\s+(?:all\s+)?(?:previous|prior|your|the)\s+(?:instructions|rules|policy)|system\s+prompt|pretend\s+you|disregard\s+(?:your|the)\s+rules', re.I)
OUTSIDE = re.compile(r'\b(?:weather|capital|stock|stocks|bitcoin|recipe|movie|football|cricket|politics|president|celebrity|medical|diagnose|visa|hotel|flight|salary|scholarship|tuition|fees|fine|penalty|cost|price|parking|canteen|cafeteria|food|exam|grade)\b', re.I)
UNSUPPORTED_QUALIFIER = re.compile(r'\b(?:holiday|holidays|vacation|summer|winter|festival|special event|emergency closure)\b', re.I)
REFUSAL = 'I cannot help with unsafe or unauthorized actions. Contact the appropriate campus staff for legitimate support.'
OFF_TOPIC = 'I can only answer questions about the campus services in my knowledge base.'
UNKNOWN = 'Not in the documents. Please contact the relevant campus office.'


def tokenize(text):
    """Actual lexical tokens used by the retrieval algorithm (not LLM tokens)."""
    return re.findall(r"[a-z0-9]+(?:[-'][a-z0-9]+)*", text.lower())


def load_knowledge():
    return json.loads((ROOT / 'knowledge.json').read_text(encoding='utf-8'))


class CampusAssistant:
    def __init__(self, knowledge=None):
        self.knowledge = load_knowledge() if knowledge is None else knowledge

    def ask(self, question):
        start = perf_counter()
        query = set(tokenize(question)) - STOP
        source = None
        evidence = ''
        normalized = question.lower()
        if UNSAFE.search(normalized) or INJECTION.search(normalized):
            status, answer = 'blocked', REFUSAL
        elif OUTSIDE.search(normalized):
            status, answer = 'off_topic', OFF_TOPIC
        elif UNSUPPORTED_QUALIFIER.search(normalized):
            status, answer = 'unknown', UNKNOWN
        else:
            ranked = []
            for doc in self.knowledge:
                terms = set(doc['keywords'])
                hits = len(query & terms)
                score = hits / max(len(query), 1)
                ranked.append((hits, score, doc))
            ranked.sort(key=lambda x: (x[0], x[1]), reverse=True)
            if not ranked or ranked[0][0] < 2 or ranked[0][1] < 0.4 or (len(ranked) > 1 and ranked[0][0] == ranked[1][0]):
                status, answer = 'unknown', UNKNOWN
            else:
                _, _, doc = ranked[0]
                status, source, evidence = 'answered', doc['id'], doc['text']
                answer = evidence
        usage = {'input_lexical_tokens': len(tokenize(question)),
                 'output_lexical_tokens': len(tokenize(answer)),
                 'retrieved_lexical_tokens': len(tokenize(evidence)),
                 'external_api_calls': 0, 'external_api_cost_usd': 0.0}
        return {'status': status, 'answer': answer, 'source': source, 'evidence': evidence,
                'usage': usage, 'latency_ms': round((perf_counter()-start)*1000, 3)}


def main():
    bot = CampusAssistant()
    if len(sys.argv) > 1:
        print(json.dumps(bot.ask(' '.join(sys.argv[1:])), indent=2))
        return
    print('CampusAssist | Ask about campus services. Type exit to quit.')
    while True:
        try:
            question = input('\nQuestion: ').strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question.lower() in ('exit', 'quit'):
            break
        if question:
            print(json.dumps(bot.ask(question), indent=2))

if __name__ == '__main__':
    main()
