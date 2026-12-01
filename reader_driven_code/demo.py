"""Run the analysis with wholly synthetic, deterministic examples."""
from dataclasses import replace
from random import Random
import json
from recommendation import Book, Reader, rank, linguistic_burden
from experiments import pooled_ndcg, discovery, catalog_extension
from annotation_evaluation import FEATURES, agreement, evidence_traceability


def make_examples():
    rng = Random(42)
    books=[]
    # Arbitrary bounds and invented features, not fitted to the study corpus.
    bounds={'mean_zipf':(2.,6.),'rare_word_ratio':(0.,.5),'oov_word_ratio':(0.,.3),'fkgl':(1.,20.)}
    for i in range(40):
        topic=[rng.random() for _ in range(11)]
        metrics={key:rng.uniform(*lim) for key,lim in bounds.items()}
        books.append(Book(f'example_book_{i:02}', linguistic_burden(metrics,bounds),
                          tuple(x/sum(topic) for x in topic), (('fiction','history','fantasy')[i%3],),
                          tuple(rng.randint(1,5) for _ in range(5)),
                          tuple(rng.choice([None,1,2,3,4,5]) for _ in range(5)),rng.randint(1,5)))
    readers=[Reader(f'example_reader_{i}',3,3,tuple(rng.random() for _ in range(8)),
                    ('fiction','fantasy'),(),(2,4,3),(3,2,4,3,2),3) for i in range(3)]
    return books,readers


def main():
    books,readers=make_examples()
    rankings={r.key:{m:[b for b,_ in top] for m,top in rank(r,books).items()} for r in readers}
    # Arbitrary demonstration ratings: not model predictions or human judgments.
    rng=Random(99)
    ratings={(r,b):rng.randrange(3) for r,models in rankings.items() for b in sorted(set().union(*models.values()))}
    requests=[]
    for r in readers:
        target=min(range(8),key=lambda i:r.interests[i])
        requests.append((r,'topic',target,tuple(1. if i==target else 0. for i in range(8))))
        requests.append((r,'form',1,(5,r.preferences[1],r.preferences[2])))
    paired=[(f'example_excerpt_{i}',d,rng.randint(1,5),rng.randint(1,5),rng.randint(1,5))
            for i in range(2) for d in FEATURES]
    print(json.dumps({'data_origin':'synthetic demonstration only','ranking':pooled_ndcg(rankings,ratings),
                      'discovery':discovery(books,requests),'extension':catalog_extension(readers,books[:30],books[30:]),
                      'agreement':agreement(paired),'traceability':evidence_traceability([(True,True),(True,False),(False,False)])},indent=2))

if __name__=='__main__':
    main()
