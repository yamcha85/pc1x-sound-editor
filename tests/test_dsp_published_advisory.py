import unittest
from tools.inspect_dsp_context_v013 import PUBLISHED_DSP_MARGINALS, published_dsp_advisory, load_local_dsp_corpus
from tests.test_inspect_dsp_domain import LOCAL_CORPUS_AVAILABLE

class PublishedDspAdvisoryTests(unittest.TestCase):
    def test_bounds_and_context_never_authorize(self):
        def advise(algorithm,dsp1,dsp2,model='Kurzweil PC1X',os='1.01'):
            return published_dsp_advisory(model,os,algorithm,dsp1,dsp2)
        positive=advise(1,2,60)
        self.assertEqual('observed',positive['status'])
        self.assertEqual([25,99],positive['joint_support_bounds'])
        self.assertFalse(positive['editing_authorized'])
        self.assertEqual('unknown',positive['compatibility'])
        self.assertEqual('unknown',advise(1,3,15)['status'])
        self.assertEqual('not_observed',advise(1,2,255)['status'])
        self.assertEqual('unknown',advise(99,2,60)['status'])
        self.assertTrue(advise(4,23,42)['low_algorithm_support'])
        for model,os,triple in [('PC2','1.01',(1,2,60)),('Kurzweil PC1X','2.02',(1,2,60)),
                                ('Kurzweil PC1X','1.01',(1,True,60)),('Kurzweil PC1X','1.01',(1,None,60))]:
            with self.subTest(model=model,os=os,triple=triple):
                out=advise(*triple,model=model,os=os)
                self.assertEqual('unknown',out['status'])
                self.assertFalse(out['editing_authorized'])
                self.assertIsNone(out['joint_support_bounds'])

    @unittest.skipUnless(LOCAL_CORPUS_AVAILABLE,'hash-pinned local corpus unavailable')
    def test_published_bounds_include_all_exact_local_joint_counts(self):
        corpus=load_local_dsp_corpus()
        checked=0
        for algorithm,(total,left,right) in PUBLISHED_DSP_MARGINALS.items():
            row=corpus['algorithms'][algorithm]
            self.assertEqual(total,row['layers'])
            self.assertEqual(set(left),set(row['dsp1_code_support']))
            self.assertEqual(set(right),set(row['dsp2_code_support']))
            for domain,field in ((left,'dsp1_code_support'),(right,'dsp2_code_support')):
                for code,support in domain.items():
                    if support is not None:
                        self.assertEqual(support,row[field][code])
            for dsp1 in left:
                for dsp2 in right:
                    out=published_dsp_advisory('Kurzweil PC1X','1.01',algorithm,dsp1,dsp2)
                    count=corpus['algorithms'][algorithm]['joint_support'].get(f'{dsp1}:{dsp2}',0)
                    lo,hi=out['joint_support_bounds']
                    self.assertLessEqual(lo,count)
                    self.assertLessEqual(count,hi)
                    checked+=1
        self.assertEqual(203,checked)
