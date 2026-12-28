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

    def test_verified_exact_abstract_repair_preserves_other_feed_text(self):
        broken='Reaction count reduced by of reactions.'
        p=dict(self.r,abstract='Reaction count reduced by 58.2% of reactions.',
               abstract_replaces=broken,abstract_source='https://doi.org/10.5555/test',
               abstract_source_type='publisher_metadata_repair')
        r=dict(self.r,abstract=broken,first_seen='2026-12-11')
        merge_journal_recoveries([r],[p],self.j)
        self.assertEqual(r['abstract'],p['abstract'])
        self.assertEqual(r['first_seen'],self.r['first_seen'])
        r=dict(self.r,abstract='Publisher corrected version')
        merge_journal_recoveries([r],[p],self.j)
        self.assertEqual(r['abstract'],'Publisher corrected version')
        r=dict(self.r,abstract=broken,title='Updated title')
        merge_journal_recoveries([r],[p],self.j)
        self.assertEqual(r['abstract'],broken)

    def test_mixed_zone_first_seen_uses_absolute_time(self):
        p=dict(self.r,first_seen='2026-12-27T10:04:47.994854+08:00')
        r=dict(self.r,first_seen='2026-12-27T07:09:03.708709+00:00')
        merge_journal_recoveries([r],[p],self.j)
        self.assertEqual(r['first_seen'],p['first_seen'])
