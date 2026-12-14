from pathlib import Path
from contextlib import closing
import json,runpy,sys,tempfile,types,unittest,zipfile,subprocess,sqlite3
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from create_mod import create
from validate import validate
from types import SimpleNamespace as NS

class ToolTests(unittest.TestCase):
    def test_templates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'mods').mkdir()
            for template in ('basic','settings','ui','hotkey'):
                dest=create('demo_'+template,template,root)
                self.assertEqual(validate(dest.name,root=root),'local.'+dest.name)
                with self.assertRaises(FileExistsError):create(dest.name,template,root)
                code=next(dest.rglob('mod_*.py')).read_text()
                self.assertNotIn('__MOD__',code)
                compile(code,'template','exec')
            with self.assertRaises(ValueError):create('../bad','basic',root)

    def test_settings(self):
        def register(key,t,cb):
            self.assertEqual(t['settingsVersion'],2)
            calls.append(cb)
            return {'opacity':80,'enabled':True}
        calls=[]
        logs=[]
        def control(*args):return args
        t=NS(createSlider=control,createCheckbox=control,createDropdown=control,createColorChoice=control)
        saved=[]
        api=NS(templates=t,g_modsSettingsApi=NS(setModTemplate=register,
            getModSettings=lambda k,t: {'alpha':42,'enabled':False} if t['settingsVersion']==1 else None,
            updateModSettings=lambda k,v:saved.append(v)))
        with patch.dict(sys.modules,{'debug_utils':NS(LOG_NOTE=logs.append,LOG_CURRENT_EXCEPTION=lambda:logs.append('error')),
                                     'gui':types.ModuleType('gui'),'gui.modsSettingsApi':None}):
            m=runpy.run_path(str(next((ROOT/'mods/settings_demo').rglob('mod_*.py'))))
            m['init']()
            self.assertIn('defaults',logs[-1])
            sys.modules['gui.modsSettingsApi']=api
            m['init']()
            m['init']()
            self.assertEqual(len(calls),1)
            self.assertEqual(saved[0]["opacity"],42)
            self.assertEqual(m['settings']['opacity'],42)
            calls[0]('other',{'opacity':5})
            self.assertEqual(m['settings']['opacity'],42)
            calls[0](m['KEY'],{'opacity':150,'color':'#12aabb'})
            self.assertEqual(m['settings']['color'],'12AABB')
            self.assertEqual(m['settings']['opacity'],100)
            self.assertFalse(m['settings']['enabled'])
            calls[0](m['KEY'],{'opacity':'bad'})
            self.assertEqual(logs[-1],'error')
            self.assertEqual(m['settings']['opacity'],100)

    def test_invalid_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'mods').mkdir()
            (root/'dist').mkdir()
            create('demo','basic',root)
            with zipfile.ZipFile(root/'dist/local.demo_1.wotmod','w') as z:z.writestr('extra','')
            with self.assertRaises(ValueError):validate('demo','1',root)

    def test_diff(self):
        with tempfile.TemporaryDirectory() as tmp:
            for k in ('old','new'):
                folder=Path(tmp)/k
                folder.mkdir()
                with closing(sqlite3.connect(folder/'functions.sqlite')) as db, db:
                    db.execute('create table functions(path,qualified_name,parameters,names,line)')
                    db.execute("insert into functions values('p','abc',?,'',0)",(k,))
            data=json.loads(subprocess.check_output([sys.executable,ROOT/'tools/wot-index/diff.py',Path(tmp)/'old',Path(tmp)/'new']))
            self.assertEqual(data['changes'][0]['change'],'signature')

    @unittest.skipUnless((ROOT/'tools/wot-index/relations.sqlite').exists(),'local index required')
    def test_lookup(self):
        for mode,val,status in [('inspect','VehicleMarkerPlugin._updateHealthMarker',0),('in','999999999',2),('find','__no_such_function_xyz',1)]:
            p=subprocess.run([sys.executable,ROOT/'tools/wot-index/lookup.py',mode,val,'--json'],capture_output=True)
            self.assertEqual(p.returncode,status)
            data=json.loads(p.stdout)
            if mode=='inspect':self.assertIn('vehicleID',data['function']['parameters'])
