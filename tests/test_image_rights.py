
import json, os, sys, threading, unittest, urllib.request, urllib.error
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","src"))
from http.server import HTTPServer
from image_rights.core import Erro, chart_svg, check, demo
from image_rights.web import DICIONARIOS, PAGE
from image_rights.server import Handler
ROOT=os.path.join(os.path.dirname(__file__),"..")
def img(**kw):
    base={"id":"X","title":"Photo","source":"own","license":"owned","commercial":True,"people":False}
    base.update(kw); return {"images":[base]}
class CoreTest(unittest.TestCase):
    def test_owned_photo_clear(self):
        r=check(img()); self.assertEqual(r["items"][0]["status"],"clear"); self.assertEqual(r["items"][0]["score"],100)
    def test_unknown_web_portrait_blocked(self):
        r=check(img(source="web",license="unknown",people=True))
        it=r["items"][0]; self.assertEqual(it["status"],"blocked")
        for f in ("unknown_license","missing_model_release","web_source"): self.assertIn(f,it["flags"])
    def test_editorial_commercial_hard_block(self):
        r=check(img(source="stock",license="editorial",people=True,modelRelease=True,attributionGiven=True))
        self.assertEqual(r["items"][0]["status"],"blocked")
        self.assertIn("editorial_commercial",r["items"][0]["flags"])
    def test_cc_by_needs_attribution(self):
        r=check(img(source="stock",license="cc-by",attributionGiven=False))
        self.assertIn("missing_attribution",r["items"][0]["flags"])
        self.assertIn("add_attribution",r["summary"]["recommendations"])
    def test_cc_by_sa_share_alike_flag(self):
        r=check(img(source="stock",license="cc-by-sa",attributionGiven=True))
        self.assertIn("share_alike",r["items"][0]["flags"])
    def test_property_release_flag(self):
        r=check(img(property=True,propertyRelease=False))
        self.assertIn("missing_property_release",r["items"][0]["flags"])
    def test_invalid_input(self):
        with self.assertRaises(Erro): check({"images":[]})
        with self.assertRaises(Erro): check(img(license="maybe"))
        with self.assertRaises(Erro): check(img(source="moon"))
        with self.assertRaises(Erro): check(img(commercial="yes"))
    def test_demo_deterministic_and_mixed(self):
        self.assertEqual(demo(),demo()); d=demo()
        self.assertEqual(d["summary"]["count"],7)
        self.assertTrue(any(i["status"]=="blocked" for i in d["items"]))
        self.assertTrue(any(i["status"]=="clear" for i in d["items"]))
        self.assertIn("seek_counsel",d["summary"]["recommendations"])
    def test_chart_deterministic(self):
        self.assertEqual(chart_svg(),chart_svg()); self.assertIn("ARA 1566",chart_svg())
class I18nTest(unittest.TestCase):
    def test_dictionaries_same_keys(self):
        en=set(DICIONARIOS["en"])
        self.assertEqual(set(DICIONARIOS["pt"]),en); self.assertEqual(set(DICIONARIOS["es"]),en)
        for lang in DICIONARIOS.values():
            for v in lang.values(): self.assertTrue(v.strip())
    def test_page_selector_default_localstorage_no_cdn(self):
        for l in ("en","pt","es"): self.assertIn(f'data-lang="{l}"',PAGE)
        self.assertIn('localStorage.getItem("ara1566-lang") || "en"',PAGE)
        self.assertIn('localStorage.setItem("ara1566-lang"',PAGE)
        self.assertIn('<html lang="en">',PAGE)
        self.assertNotIn("https://",PAGE)
    def test_readmes_link_each_other(self):
        files=["README.md","README.pt-BR.md","README.es.md"]
        for f in files:
            with open(os.path.join(ROOT,f),encoding="utf-8") as fh: text=fh.read()
            for other in files:
                if other!=f: self.assertIn(other,text[:1200])
            self.assertIn("assets/demo.gif",text); self.assertIn("127.0.0.1:15660",text)
class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv=HTTPServer(("127.0.0.1",0),Handler)
        cls.base=f"http://127.0.0.1:{cls.srv.server_address[1]}"
        threading.Thread(target=cls.srv.serve_forever,daemon=True).start()
    @classmethod
    def tearDownClass(cls): cls.srv.shutdown()
    def test_health_demo_page(self):
        with urllib.request.urlopen(self.base+"/api/health") as r:
            self.assertEqual(json.load(r),{"ok":True,"agente":"ara1566","porta":15660})
        with urllib.request.urlopen(self.base+"/api/demo") as r:
            self.assertEqual(json.load(r)["summary"]["count"],7)
        with urllib.request.urlopen(self.base+"/") as r:
            self.assertIn('data-lang="es"',r.read().decode())
    def test_post_and_invalid(self):
        req=urllib.request.Request(self.base+"/api/check",data=json.dumps(img()).encode(),
            headers={"content-type":"application/json"},method="POST")
        with urllib.request.urlopen(req) as r: self.assertEqual(r.status,200)
        bad=urllib.request.Request(self.base+"/api/check",data=b"{nope",
            headers={"content-type":"application/json"},method="POST")
        with self.assertRaises(urllib.error.HTTPError) as cm: urllib.request.urlopen(bad)
        self.assertEqual(cm.exception.code,400)
if __name__=="__main__": unittest.main()
