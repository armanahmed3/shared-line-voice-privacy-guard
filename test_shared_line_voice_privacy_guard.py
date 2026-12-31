import copy, json, os, unittest
from shared_line_voice_privacy_guard import audit_session, main
FIXTURE=os.path.join(os.path.dirname(__file__),"fixtures","call-session.json")
CLEAN={"session":{"call":"Clinic results call","identity_basis":"verified_challenge",
 "extra_speaker_present":True,"extra_speaker_verified":True,
 "speaker_changed":True,"reverified_after_speaker_change":True,
 "disclosures":[{"category":"health result","sensitive":True,"before_verification":False}],
 "privacy_pause_offered":True}}
class PrivacyGuardTests(unittest.TestCase):
    def fixture(self):
        with open(FIXTURE,encoding="utf-8") as fh: return json.load(fh)
    def test_fixture_exposed(self):
        r=audit_session(self.fixture()); self.assertEqual(r["verdict"],"EXPOSED"); self.assertEqual(r["score"],0)
    def test_clean_session_private(self):
        r=audit_session(CLEAN); self.assertEqual(r["verdict"],"PRIVATE"); self.assertEqual(r["score"],100)
    def test_unverified_listener_flagged(self):
        r=audit_session(self.fixture())
        self.assertTrue(any("unverified extra speaker" in f for f in r["findings"]))
    def test_verified_extra_speaker_ok(self):
        self.assertFalse(any("unverified" in f for f in audit_session(CLEAN)["findings"]))
    def test_caller_id_only_flagged(self):
        self.assertTrue(audit_session(self.fixture())["caller_id_only"])
    def test_no_reverification_deduction(self):
        p=copy.deepcopy(CLEAN); p["session"]["reverified_after_speaker_change"]=False
        r=audit_session(p); self.assertEqual(r["score"],80); self.assertEqual(r["verdict"],"REVIEW")
    def test_no_speaker_change_no_reverify_needed(self):
        p=copy.deepcopy(CLEAN); p["session"]["speaker_changed"]=False
        p["session"]["reverified_after_speaker_change"]=False
        self.assertEqual(audit_session(p)["score"],100)
    def test_disclosure_before_verification_flagged(self):
        p=copy.deepcopy(CLEAN); p["session"]["disclosures"][0]["before_verification"]=True
        r=audit_session(p); self.assertTrue(r["disclosed_before_verification"]); self.assertEqual(r["score"],75)
    def test_no_privacy_pause_deduction(self):
        p=copy.deepcopy(CLEAN); p["session"]["privacy_pause_offered"]=False
        r=audit_session(p); self.assertEqual(r["score"],85)
        self.assertTrue(any("privacy pause" in f for f in r["findings"]))
    def test_no_sensitive_no_pause_needed(self):
        p=copy.deepcopy(CLEAN); p["session"]["disclosures"]=[]
        p["session"]["extra_speaker_present"]=False; p["session"]["privacy_pause_offered"]=False
        self.assertEqual(audit_session(p)["score"],100)
    def test_non_sensitive_disclosure_ok(self):
        p=copy.deepcopy(CLEAN)
        p["session"]["disclosures"]=[{"category":"opening hours","sensitive":False,"before_verification":True}]
        self.assertEqual(audit_session(p)["score"],100)
    def test_sensitive_count(self):
        self.assertEqual(audit_session(self.fixture())["sensitive_disclosures"],2)
    def test_empty_payload_no_crash(self):
        self.assertIn(audit_session({})["verdict"],("PRIVATE","REVIEW","EXPOSED"))
        self.assertIn(audit_session(None)["verdict"],("PRIVATE","REVIEW","EXPOSED"))
    def test_main_exit_code_exposed(self):
        self.assertEqual(main([FIXTURE]),2)
if __name__=="__main__": unittest.main()
