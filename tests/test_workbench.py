import copy, contextlib, io, json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import workbench as w

class TestCatalog(unittest.TestCase):
    def setUp(self): self.d=w.load()
    def test_count(self): self.assertEqual(len(self.d['items']),6)
    def test_roles(self): self.assertEqual({r['id']:r['role'] for r in self.d['items']},w.ROLES)
    def test_duplicate(self): self.d['items'][1]['id']='hypit'; self.assertRaises(w.Invalid,w.validate,self.d)
    def test_count_reject(self): self.d['items'].pop(); self.assertRaises(w.Invalid,w.validate,self.d)
    def test_sha(self): self.d['items'][0]['commit']='main'; self.assertRaises(w.Invalid,w.validate,self.d)
    def test_url(self): self.d['items'][0]['url']='https://example.invalid'; self.assertRaises(w.Invalid,w.validate,self.d)
    def test_readme_traversal(self): self.d['items'][0]['readme']='../../x'; self.assertRaises(w.Invalid,w.validate,self.d)
    def test_release_ref(self): self.d['items'][0]['latest_release_api']['commit']='main'; self.assertRaises(w.Invalid,w.validate,self.d)
    def test_license_distinct(self): self.assertEqual(self.d['items'][0]['license'],'NOASSERTION')
    def test_metadata_not_runtime(self): self.assertTrue(all(r['verification']=='metadata-readme-only' for r in self.d['items']))

class TestPlans(unittest.TestCase):
    def setUp(self): self.d=w.load()
    def test_edit_only(self): self.assertEqual([x['id'] for x in w.plan(self.d,'edit-existing')['components']],['editly'])
    def test_desktop(self): self.assertEqual([x['id'] for x in w.plan(self.d,'desktop-generation')['components']],['ltx-desktop','editly'])
    def test_original_agent(self): self.assertEqual([x['id'] for x in w.plan(self.d,'original-agent-planning')['components']],['hypit','editly'])
    def test_research_explicit(self): self.assertRaises(w.Invalid,w.plan,self.d,'research-generation')
    def test_wrong_profile(self): self.assertRaises(w.Invalid,w.plan,self.d,'unknown')
    def test_wrong_engine(self): self.assertRaises(w.Invalid,w.plan,self.d,'edit-existing','ltx2')
    def test_one_generator(self): self.assertEqual([x['id'] for x in w.plan(self.d,'research-generation','open-sora','opencut')['components']],['open-sora','opencut'])
    def test_gates(self):
        p=w.plan(self.d,'desktop-generation'); g=[x['id'] for x in p['gates']]; self.assertEqual(g[:2],['rights','scope']); self.assertIn('generation',g); self.assertEqual(g[-1],'final-human')
    def test_default_no_publish(self): self.assertEqual(w.plan(self.d,'edit-existing')['publication'],'not-approved')
    def test_template_pending(self): self.assertTrue(all(x['status']=='pending' for x in w.template(w.plan(self.d,'edit-existing'))['gates']))

class TestReceipts(unittest.TestCase):
    def setUp(self): self.d=w.load(); self.r=w.template(w.plan(self.d,'edit-existing'))
    def test_pending(self): self.assertEqual(w.check(self.d,self.r)['status'],'blocked')
    def test_claim_without_evidence_rejected(self): self.r['gates'][0]['status']='pass'; self.assertRaises(w.Invalid,w.check,self.d,self.r)
    def test_missing_gate(self): self.r['gates'].pop(); self.assertRaises(w.Invalid,w.check,self.d,self.r)
    def test_duplicate_gate(self): self.r['gates'][1]['id']=self.r['gates'][0]['id']; self.assertRaises(w.Invalid,w.check,self.d,self.r)
    def test_invalid_status(self): self.r['gates'][0]['status']='unknown'; self.assertRaises(w.Invalid,w.check,self.d,self.r)
    def test_complete_receipt_is_not_verification(self):
        for row in self.r['gates']: row.update(status='pass',observation='synthetic test observation',evidence_reference='fixture-only')
        out=w.check(self.d,self.r); self.assertEqual(out['status'],'receipt-fields-complete'); self.assertIn('not verified',out['notice'])
    def test_cli_no_subprocess_network(self):
        with patch('socket.socket',side_effect=AssertionError),patch('subprocess.Popen',side_effect=AssertionError),contextlib.redirect_stdout(io.StringIO()): self.assertEqual(w.main(['plan','--profile','edit-existing']),0)
    def test_cli_pending_returns_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'receipt.json'; p.write_text(json.dumps(self.r));
            with contextlib.redirect_stdout(io.StringIO()): self.assertEqual(w.main(['check',str(p)]),1)
if __name__=='__main__': unittest.main()
