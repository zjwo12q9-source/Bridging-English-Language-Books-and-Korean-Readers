import unittest
from dataclasses import replace
from recommendation import *
from experiments import *
from annotation_evaluation import agreement, evidence_traceability
from demo import make_examples

class AnalysisTests(unittest.TestCase):
    def test_language(self):
        self.assertAlmostEqual(language_score(0., 6, 5), .76)
        self.assertEqual(language_score(1.,1,1),0.)
    def test_topic(self):
        v=[0.]*11; v[7]=.3; v[9]=.2; v[2]=.5
        self.assertEqual(topic_score(v,[0,0,0,0,0,0,1,0]),1.)
        v=[0.]*11; v[2]=1.
        self.assertIsNone(topic_score(v,[0.]*8))
    def test_genre(self):
        self.assertEqual(genre_score(['a','b'],['b','a'],[]),1.)
        self.assertIsNone(genre_score(['a','b'],['b'],['a']))
        self.assertEqual(genre_score(['a','b'],['b'],['a'],False),1.)
    def test_form_culture(self):
        self.assertEqual(form_score((5,1,5,1,5),(1,1,1)),1.)
        self.assertIsNone(form_score((5,1,None,1,5),(1,1,1)))
        self.assertAlmostEqual(culture_score((5,None,None,None,None),(1,1,1,1,1),1,1),.9)
        self.assertEqual(culture_score((5,)*5,(1,)*5,1,1,True),1.)
    def test_ranking(self):
        books,readers=make_examples(); r=readers[0]
        b=replace(books[0],form=(None,1,1,1,1))
        result=rank(r,[b]+books[1:],k=100)
        self.assertTrue(all(b.key not in dict(v) for v in result.values()))
        self.assertEqual(rank(r,books),rank(r,list(reversed(books))))
        new=directed(r,interests=(1,)*8,preferences=(5,5,5))
        self.assertEqual((new.cefr,new.knowledge,new.confidence),(r.cefr,r.knowledge,r.confidence))
    def test_evaluation(self):
        rankings={'x':{m:['a','b'] for m in 'ABCD'}}
        self.assertEqual(pooled_ndcg(rankings,{('x','a'):2,('x','b'):0},k=2)['mean_ndcg']['A'],1.)
        self.assertEqual(pooled_ndcg(rankings,{('x','a'):2},k=2)['n_profiles'],0)
        a=agreement([('x','tone',3,2,3)])
        self.assertEqual([v['mae'] for v in a if v['group']=='overall'],[1,0])
        self.assertEqual(evidence_traceability([(True,True),(True,False)])['rate'],.5)
    def test_extension(self):
        books,readers=make_examples()
        self.assertTrue(catalog_extension(readers,books[:30],books[30:])['unchanged'])

if __name__=='__main__':
    unittest.main()
