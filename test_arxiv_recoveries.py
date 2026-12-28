import unittest
from build_catalog import merge_arxiv_recoveries

class ArxivRecoveryTests(unittest.TestCase):
 def setUp(self):
  self.cfg={'categories':['astro-ph.EP']}
  self.known={'id':'2612.15650','version_id':'2612.15650v1','source':'arXiv','categories':['astro-ph.EP'],'first_seen':'2026-12-13T02:00:00Z','abstract':'original abstract','institutions':['Verified institution'],'author_affiliations':[{'name':'Author','institutions':['Verified institution']}],'affiliation_source':'arxiv.org/html/2612.15650v1','affiliation_status':'verified'}

 def test_adds_only_enabled_arxiv(self):
  bad=dict(self.known,id='2612.16670',version_id='2612.16670v1',categories=['astro-ph.SR'])
  self.assertEqual(merge_arxiv_recoveries([], [bad,self.known], self.cfg),[self.known])

 def test_same_version_keeps_official_text_and_first_seen_and_fills_metadata(self):
  raw=dict(self.known,first_seen='2026-12-14T02:00:00Z',abstract='official text',institutions=[],author_affiliations=[],affiliation_status='unavailable',affiliation_source='missing')
  p,=merge_arxiv_recoveries([raw],[self.known],self.cfg)
  self.assertEqual(p['first_seen'],self.known['first_seen'])
  self.assertEqual(p['abstract'],'official text')
  self.assertEqual(p['author_affiliations'],self.known['author_affiliations'])
  self.assertEqual(p['affiliation_source'],self.known['affiliation_source'])
  self.assertEqual(raw['institutions'],[])

 def test_new_version_does_not_inherit_obsolete_byline(self):
  raw=dict(self.known,version_id='2612.15650v2',first_seen='2026-12-14T02:00:00Z',abstract='new abstract',author_affiliations=[])
  p,=merge_arxiv_recoveries([raw],[self.known],self.cfg)
  self.assertEqual(p['first_seen'],self.known['first_seen'])
  self.assertEqual(p['version_id'],'2612.15650v2')
  self.assertEqual(p['abstract'],'new abstract')
  self.assertEqual(p['author_affiliations'],[])

 def test_late_recovered_version_preserves_publication_intake(self):
  newer=dict(self.known,version_id='2612.15650v2',first_seen='2026-12-14T02:00:00Z',abstract='new version')
  p,=merge_arxiv_recoveries([self.known],[newer],self.cfg)
  self.assertEqual(p['first_seen'],self.known['first_seen'])
  self.assertEqual(p['version_id'],newer['version_id'])
  self.assertEqual(p['abstract'],'new version')

 def test_version_scoped_author_pdf_abstract_repair(self):
  pdf=dict(self.known,abstract='author PDF complete abstract',abstract_source='https://arxiv.org/pdf/2612.15650v1#page=1',abstract_source_type='author_pdf')
  p,=merge_arxiv_recoveries([self.known],[pdf],self.cfg)
  self.assertEqual(p['abstract'],pdf['abstract'])
  newer=dict(self.known,version_id='2612.15650v2',abstract='new version')
  p,=merge_arxiv_recoveries([newer],[pdf],self.cfg)
  self.assertEqual(p['abstract'],'new version')

 def test_version_scoped_pdf_byline_repair(self):
  raw=dict(self.known,authors=['Surname','Given'],author_affiliations=[])
  pdf=dict(self.known,authors=['Given Surname'],
           author_affiliations=[{'name':'Given Surname','institutions':['Verified institution']}],
           author_source='https://arxiv.org/pdf/2612.15650v1#page=1',author_source_type='author_pdf')
  p,=merge_arxiv_recoveries([raw],[pdf],self.cfg)
  self.assertEqual(p['authors'],['Given Surname'])
  self.assertEqual(p['author_affiliations'],pdf['author_affiliations'])
  newer=dict(raw,version_id='2612.15650v2',authors=['New author'])
  p,=merge_arxiv_recoveries([newer],[pdf],self.cfg)
  self.assertEqual(p['authors'],['New author'])
  bad=dict(pdf,author_affiliations=[{'name':'Different author','institutions':[]}])
  p,=merge_arxiv_recoveries([raw],[bad],self.cfg)
  self.assertEqual(p['authors'],raw['authors'])

 def test_mixed_zone_first_seen_uses_absolute_time(self):
  old=dict(self.known,first_seen='2026-12-27T10:04:47+08:00')
  raw=dict(self.known,first_seen='2026-12-27T07:09:03+00:00')
  p,=merge_arxiv_recoveries([raw],[old],self.cfg)
  self.assertEqual(p['first_seen'],old['first_seen'])
