"""Reading suitability, common-pool ranking, and reader-directed requests.
Inputs are locally supplied derived features and profiles, not source texts.
"""
from dataclasses import dataclass, replace
from hashlib import sha256
from math import isfinite, isclose
from statistics import mean

DIMENSIONS = ('language', 'topic', 'genre', 'form', 'culture')
WEIGHTS = (.40, .25, .15, .10, .10)
MODELS = {'A': WEIGHTS[:1], 'B': WEIGHTS[:3], 'C': WEIGHTS[:4], 'D': WEIGHTS}
TOPIC_MAP = ((0,), (1,), (8,), (4,), (5,), (6,), (7, 9), (10,))


def unit(x):
    if not isfinite(x) or not 0 <= x <= 1:
        raise ValueError('Expected a finite value in [0, 1]')
    return x


def scale(x):
    if not isfinite(x) or not 1 <= x <= 5:
        raise ValueError('Expected a value in [1, 5]')
    return (x - 1) / 4


def clip(x):
    return min(1., max(0., x))


def normalize(x, bounds):
    lo, hi = bounds
    if not all(map(isfinite, (x, lo, hi))) or hi <= lo:
        raise ValueError('Invalid frozen normalization bounds')
    return clip((x - lo) / (hi - lo))


def linguistic_burden(metrics, bounds):
    """Bounds: externally fitted P05/P95, unchanged during catalog extension."""
    n = {k: normalize(metrics[k], bounds[k]) for k in
         ('mean_zipf', 'rare_word_ratio', 'oov_word_ratio', 'fkgl')}
    lexical = mean((1 - n['mean_zipf'], n['rare_word_ratio'], n['oov_word_ratio']))
    return mean((lexical, n['fkgl']))


def language_score(burden, cefr, comprehension):
    """Self-report anchor, not an empirically calibrated CEFR cutoff."""
    unit(burden)
    if cefr not in range(1, 7) or comprehension not in range(1, 6):
        raise ValueError('Invalid ordinal response')
    p = mean(((cefr - 1) / 5, scale(comprehension)))
    lo, hi = max(0, p - .20), min(1, p + .10)
    a2 = clip(1 - max(0, lo - burden) - 2 * max(0, burden - hi))
    a3 = clip(1 - 2 * max(0, burden - hi))
    return .30 * a2 + .70 * a3


def topic_proportions(nmf):
    if len(nmf) != 11 or any(x < 0 or not isfinite(x) for x in nmf) or not isclose(sum(nmf), 1., abs_tol=1e-8):
        raise ValueError('Expected eleven nonnegative, unit-sum topic weights')
    content = tuple(sum(nmf[j] for j in group) for group in TOPIC_MAP)
    signal = sum(content)
    return tuple(x / signal for x in content) if signal >= .10 else None


def topic_score(nmf, interests):
    if len(interests) != 8:
        raise ValueError('Expected eight interest scores')
    r = tuple(map(unit, interests))
    t = topic_proportions(nmf)
    return None if t is None else sum(a * b for a, b in zip(t, r))


def genre_score(tags, preferred, avoided, filter_avoided=True):
    """Tags are already aligned to survey categories (direct or approximate)."""
    tags = set(tags)
    if len(preferred) > 3 or len(set(preferred)) != len(preferred):
        raise ValueError('Expected at most three distinct ranked preferences')
    if not tags or (filter_avoided and tags.intersection(avoided)):
        return None
    return max((w for tag, w in zip(preferred, (1., .75, .5)) if tag in tags), default=0.)


def inclination(preference, first, second):
    p = scale(preference)
    return (1 - p) * scale(first) + p * scale(second)


def form_score(form, preferences):
    """Four independent centralities, plus tone (book dark=1, bright=5).
    Reader tone preference is coded in the reverse direction.
    """
    if len(form) != 5 or len(preferences) != 3:
        raise ValueError('Expected five book and three reader form values')
    if any(x is None for x in form):
        return None
    action, psyche, dialogue, narration, tone = form
    q1, q2, q3 = preferences
    return mean((inclination(q1, action, psyche), inclination(q2, dialogue, narration),
                 1 - abs(scale(6-q3) - scale(tone))))


def culture_score(requirements, knowledge, distance, confidence, distance_only=False):
    """Coverage-weighted maximum deficit; distance-only for discovery/extension."""
    if len(requirements) != 5 or len(knowledge) != 5:
        raise ValueError('Expected five knowledge axes')
    b = 1 - max(0., scale(distance) - scale(confidence))
    if distance_only:
        return b
    gaps = [max(0., scale(d) - scale(k)) for d, k in zip(requirements, knowledge) if d is not None]
    if not gaps:
        return b
    w = len(gaps) / 10
    return w * (1 - max(gaps)) + (1 - w) * b


@dataclass(frozen=True)
class Book:
    key: str
    burden: float
    nmf: tuple
    tags: tuple
    form: tuple
    requirements: tuple
    distance: int


@dataclass(frozen=True)
class Reader:
    key: str
    cefr: int
    comprehension: int
    interests: tuple
    preferred: tuple
    avoided: tuple
    preferences: tuple
    knowledge: tuple
    confidence: int


def directed(reader, *, interests=None, preferences=None):
    """Temporary request: only topic/form preferences are replaced."""
    return replace(reader, interests=reader.interests if interests is None else tuple(interests),
                   preferences=reader.preferences if preferences is None else tuple(preferences))


def suitability(book, reader, *, distance_only=False, filter_avoided=True):
    return (language_score(book.burden, reader.cefr, reader.comprehension),
            topic_score(book.nmf, reader.interests),
            genre_score(book.tags, reader.preferred, reader.avoided, filter_avoided),
            form_score(book.form, reader.preferences),
            culture_score(book.requirements, reader.knowledge, book.distance, reader.confidence, distance_only))


def rank(reader, books, *, k=10, seed='20261125', distance_only=False, filter_avoided=True):
    """All A-D models use the same complete, eligible candidate pool.
    Active weights are renormalized; fixed, reader/book-specific hash breaks ties.
    Returns {model: [(book_key, score), ...]}.
    """
    books = list(books)
    if len({b.key for b in books}) != len(books) or k < 1:
        raise ValueError('Duplicate book key or invalid k')
    rows = [(b.key, suitability(b, reader, distance_only=distance_only, filter_avoided=filter_avoided)) for b in books]
    rows = [(key, tuple(map(unit, s))) for key, s in rows if all(x is not None for x in s)]
    def tie(key):
        return sha256(f'{seed}|{reader.key}|{key}'.encode()).hexdigest()
    result = {}
    for model, w in MODELS.items():
        scores = [(key, sum(a*b for a,b in zip(s,w))/sum(w)) for key,s in rows]
        result[model] = sorted(scores, key=lambda x: (-round(x[1], 10), tie(x[0]), x[0]))[:k]
    return result
