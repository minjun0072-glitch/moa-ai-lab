"""회귀 테스트. 외부 API 결제나 키가 필요하지 않다."""
import os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend import main
from backend.storage import Store
from backend.ml import DATA

class Lab(unittest.TestCase):
    def setUp(self):
        self.dir=tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        main.store=Store(Path(self.dir.name)/'test.db')
        self.c=TestClient(main.app,headers={'X-Moa-Secret':os.getenv('MOA_WEBHOOK_SECRET','')})
        self.body=dict(comment_id='a-1',post_id='p',author='tester',content='주말 운영 시간이 어떻게 돼요?')
    def send(self,**kw):return self.c.post('/webhook/comment',json={**self.body,**kw})
    def get(self):return self.c.get('/api/comments/a-1').json()
    def test_tool_and_state(self):
        first=self.send()
        self.assertEqual((first.status_code,first.json()['status']),(202,'pending'))
        r=self.get()
        self.assertEqual((r['status'],r['tool']),('completed','search_faq'))
        self.assertIn('주말',r['answer'])
        self.assertIn('오후 6시',r['evidence'])
    def test_invalid(self):
        for b in [{},dict(self.body,author='   '),dict(self.body,content=5)]:
            self.assertEqual(self.c.post('/webhook/comment',json=b).status_code,422)
        self.assertEqual(self.c.get('/api/comments/unknown').status_code,404)
    def test_duplicate(self):
        self.send()
        self.assertTrue(self.send().json()['duplicate'])
        self.assertEqual(len(self.c.get('/api/comments').json()),1)
    def test_isolation(self):
        self.send()
        self.assertEqual(self.c.get('/api/comments',headers={'X-Moa-Session':'second-session-123'}).json(),[])
    def test_switch_and_retry(self):
        self.c.patch('/api/settings',json={'enabled':False,'tone':'간결하게'})
        self.assertFalse(self.c.get('/api/settings').json()['enabled'])
        self.send()
        self.assertEqual(self.get()['status'],'paused')
        self.c.patch('/api/settings',json={'enabled':True})
        self.assertEqual(self.c.post('/api/comments/a-1/retry').status_code,202)
        self.assertEqual(self.get()['status'],'completed')
    def test_missing_key_and_retry(self):
        with patch.dict(os.environ,{'GEMINI_API_KEY':''}):
            self.send(engine='gemini')
            self.assertEqual(self.get()['status'],'failed')
            self.assertTrue(self.get()['error'])
            with patch('backend.agent.compose',return_value='테스트용 응답') as mock:
                self.c.post('/api/comments/a-1/retry')
                self.assertEqual(self.get()['status'],'completed')
                mock.assert_called_once()
    def test_auth(self):
        with patch.dict(os.environ,{'MOA_WEBHOOK_SECRET':'test-only'}):
            self.assertEqual(self.c.post('/webhook/comment',json=self.body,headers={'X-Moa-Secret':'bad'}).status_code,401)
    def test_training(self):
        report=self.c.get('/api/ml/report').json()
        self.assertEqual((len(report['scores']),report['agreement']),(6,371))
        self.assertEqual([(r['pclass'],r['survived'],r['total']) for r in report['by_class']],
                         [(1,136,216),(2,87,184),(3,119,491)])
        d=self.c.get('/api/ml/eda').json()
        self.assertEqual((d['ratings'],len(d['names'])),(1000209,262))
        row=dict(Pclass=3,Sex='male',Age=26,SibSp=0,Parch=0,Fare=15,Embarked='S',Title='Mr')
        p=self.c.post('/api/ml/predict',json=row).json()
        self.assertAlmostEqual(p['probability'],.09783,places=3)
    def test_images(self):
        def post(mode,name):return self.c.post('/api/vision/'+mode,files={'file':(name,(DATA/name).read_bytes())}).json()
        self.assertEqual(post('classify','chelsea.png')['label'],'고양이')
        self.assertTrue({'cup','dining table'} <= {o['name'] for o in post('detect','coffee.png')['objects']})
        self.assertEqual(self.c.post('/api/vision/detect',files={'file':('test.png',b'invalid')}).status_code,422)
    def test_retrieval(self):
        def ask(q):return self.c.post('/api/rag',files={'file':('guide.txt',(DATA/'guide.txt').read_bytes())},data={'question':q}).json()
        self.assertIn('14일',ask('분실물은 며칠간 보관하나요?')['answer'])
        self.assertEqual(ask('우주선의 속력은?')['engine'],'abstain')
        self.assertEqual(ask('ZZZZZZZ')['engine'],'abstain')
    def test_gemini_adapter(self):
        from backend.generation import compose
        from langchain_core.runnables import RunnableLambda
        from langchain_core.messages import AIMessage
        with patch('backend.generation.ChatOpenAI',return_value=RunnableLambda(lambda x:AIMessage(content='확인'))) as model:
            self.assertEqual(compose('규칙','질문','test-key'),'확인')
            self.assertIn('generativelanguage.googleapis.com',model.call_args.kwargs['base_url'])
