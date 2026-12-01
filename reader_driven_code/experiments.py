"""Pilot evaluation routines. No study-specific identifiers or observations."""
from math import log2, isclose
from statistics import mean
from recommendation import rank, suitability, directed, topic_proportions, scale


def dcg(relevance):
    return sum((2**x - 1) / log2(i + 2) for i, x in enumerate(relevance))


def pooled_ndcg(rankings, ratings, k=10):
    """Single complete rater, ratings 0-2; IDCG within A-D union per reader.
    rankings: {reader: {model: ordered list of book keys}}
    ratings: {(reader, book): 0|1|2|None}; incomplete pools and zero IDCG excluded.
    """
    values = {m: [] for m in 'ABCD'}
    excluded = {'missing': 0, 'short_or_duplicate': 0, 'zero_idcg': 0}
    for reader, models in rankings.items():
        if set(models) != set('ABCD'):
            raise ValueError('Expected models A-D')
        lists = [models[m][:k] for m in 'ABCD']
        if any(len(x) != k or len(set(x)) != k for x in lists):
            excluded['short_or_duplicate'] += 1
            continue
        pool = set().union(*lists)
        rel = {b: ratings.get((reader, b)) for b in pool}
        if any(x is None for x in rel.values()):
            excluded['missing'] += 1
            continue
        if any(x not in (0, 1, 2) for x in rel.values()):
            raise ValueError('Invalid relevance score')
        ideal = dcg(sorted(rel.values(), reverse=True)[:k])
        if ideal == 0:
            excluded['zero_idcg'] += 1
            continue
        for m, order in zip('ABCD', lists):
            values[m].append(dcg([rel[b] for b in order]) / ideal)
    return {'n_profiles': len(values['A']), 'mean_ndcg': {m: mean(v) if v else None for m,v in values.items()}, 'excluded': excluded}


def discovery(books, requests, k=10, filter_avoided=True):
    """Compare baseline/temporary rankings for explicitly supplied requests.
    Each request is (reader, target_kind, target_index, temporary_preferences).
    topic: zero-based index 0-7, temporary eight interests, target content share.
    form: index 0-3 (action, interiority, dialogue, narration), temporary three
    preferences, target normalized centrality. Report means across requests.
    Uses distance-only culture for both conditions. Not a request sampler.
    """
    books = list(books)
    index = {b.key:b for b in books}
    if len(index) != len(books):
        raise ValueError('Duplicate book key')
    totals = {'topic': [], 'form': []}
    for reader, kind, target, temp in requests:
        if kind == 'topic' and target in range(8):
            new = directed(reader, interests=temp)
            metric = lambda b: topic_proportions(b.nmf)[target]
        elif kind == 'form' and target in range(4):
            new = directed(reader, preferences=temp)
            metric = lambda b: scale(b.form[target])
        else:
            raise ValueError('Unknown target')
        base = rank(reader, books, k=k, distance_only=True, filter_avoided=filter_avoided)['D']
        after = rank(new, books, k=k, distance_only=True, filter_avoided=filter_avoided)['D']
        if len(base) != k or len(after) != k:
            raise ValueError('Insufficient common eligible books for top-k')
        totals[kind].append((mean(metric(index[b]) for b,_ in base), mean(metric(index[b]) for b,_ in after)))
    return {kind: {'n_requests':len(x), 'baseline':mean(a for a,b in x) if x else None,
                   'directed':mean(b for a,b in x) if x else None} for kind,x in totals.items()}


def catalog_extension(readers, retained, reintroduced, k=10, atol=1e-10):
    """Fixed feature normalization: previously analyzed books enter candidate pool.
    Inputs must already use the same frozen normalization bounds and topic basis.
    """
    readers, retained, reintroduced = list(readers), list(retained), list(reintroduced)
    expanded = retained + reintroduced
    if len({b.key for b in expanded}) != len(expanded):
        raise ValueError('Catalog IDs must be unique and disjoint')
    new_keys = {b.key for b in reintroduced}
    unchanged, entered, max_shift = True, 0, 0.
    for r in readers:
        before = {b.key:suitability(b,r,distance_only=True) for b in retained}
        after = {b.key:suitability(b,r,distance_only=True) for b in expanded}
        for key, old in before.items():
            for x,y in zip(old,after[key]):
                if x is None or y is None:
                    unchanged &= x is None and y is None
                else:
                    max_shift = max(max_shift, abs(x-y))
                    unchanged &= isclose(x,y,rel_tol=0,abs_tol=atol)
        top = rank(r,expanded,k=k,distance_only=True)['D']
        entered += bool(new_keys.intersection(b for b,_ in top))
    return {'n_profiles':len(readers), 'n_reintroduced':len(reintroduced), 'unchanged':unchanged,
            'max_absolute_shift':max_shift, 'profiles_with_reintroduced_top_k':entered}
