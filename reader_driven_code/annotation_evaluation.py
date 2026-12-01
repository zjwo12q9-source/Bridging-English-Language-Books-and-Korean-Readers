"""Paired human/LLM agreement and evidence traceability aggregation."""
from statistics import mean
from collections import defaultdict

FEATURES = ('event_action', 'psychological_interiority', 'dialogue', 'narration_description', 'tone')


def agreement(rows):
    """Rows: (excerpt key, feature, human, general, protocol_guided).
    Report paired complete 1-5 scores, never substitute missing values.
    """
    groups = defaultdict(list)
    keys = set()
    for excerpt, feature, human, general, guided in rows:
        key = excerpt, feature
        if key in keys or feature not in FEATURES:
            raise ValueError('Duplicate or unknown dimension')
        keys.add(key)
        for x in (human, general, guided):
            if x is not None and x not in range(1,6):
                raise ValueError('Invalid annotation score')
        if None in (human, general, guided):
            continue
        for name, predicted in [('general',general),('protocol_guided',guided)]:
            for group in ('overall', feature):
                groups[group,name].append(abs(human-predicted))
    return [{'group':g,'condition':c,'n':len(v),'exact_n':v.count(0),
             'exact_rate':v.count(0)/len(v),'mae':mean(v)} for (g,c),v in sorted(groups.items())]


def evidence_traceability(checks):
    """Each observation: (located_in_source, appropriate_in_context).
    Context appropriateness must be supplied by a human reviewer; automated
    substring matching cannot establish it. No quotes or source text retained.
    """
    checks = list(checks)
    if any(type(a) is not bool or type(b) is not bool for a,b in checks):
        raise ValueError('Checks must contain two explicit boolean judgments')
    n = len(checks)
    passed = sum(a and b for a,b in checks)
    return {'n':n,'located_and_appropriate':passed,'rate':passed/n if n else None}
