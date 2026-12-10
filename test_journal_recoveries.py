import unittest
from build_catalog import merge_journal_recoveries, relation_arxiv

class RecoveryTest(unittest.TestCase):
    def setUp(self):
        self.r={'source':'journal','doi':'10.5555/test','journal_id':'in','first_seen':'2026-12-10',
                'title':'Verified paper','abstract':'Original abstract','metadata_limited':False}
        self.j={'journals':[{'id':'in','enabled':True},{'id':'off','enabled':False}]}
    def test_only_enabled_doi_once(self):
        records=merge_journal_recoveries([], [self.r,self.r,dict(self.r,doi='10.5555/off',journal_id='off')], self.j)
        self.assertEqual(records,[self.r])
        self.assertIsNot(records[0],self.r)
    def test_feed_arrival_preserves_date_and_fills_abstract(self):
        r=dict(self.r,first_seen='2026-12-11',title='Updated official title',abstract='',metadata_limited=True)
        self.assertEqual(merge_journal_recoveries([r],[self.r],self.j),[r])
        self.assertEqual((r['title'],r['first_seen'],r['abstract'],r['metadata_limited']),
                         ('Updated official title','2026-12-10','Original abstract',False))
    def test_feed_arrival_preserves_byline_evidenced_preprint_link(self):
        p=dict(self.r,relations={'has-preprint':[{'id':'https://arxiv.org/abs/2610.38097'}]})
        r=dict(self.r,relations={})
        merge_journal_recoveries([r],[p,p],self.j)
        self.assertEqual(relation_arxiv(r),{'2610.38097'})
        self.assertEqual(len(r['relations']['has-preprint']),1)
