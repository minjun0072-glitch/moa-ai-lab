"""Capture real Streamlit interactions in the disposable Linux CI environment."""
from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path('evidence')
out.mkdir(exist_ok=True)
with sync_playwright() as playwright:
    browser=playwright.chromium.launch()
    p=browser.new_page(viewport={'width':1420,'height':1120},device_scale_factor=1,locale='ko-KR')
    p.set_default_timeout(35000)
    p.goto('http://127.0.0.1:8501')
    def click(label):
        p.get_by_text(label,exact=True).first.click()
    def shot(name,expected):
        p.get_by_text(expected,exact=False).first.wait_for()
        p.wait_for_timeout(1250)
        assert p.locator('[data-testid="stException"]').count()==0
        p.screenshot(path=str(out/(name+'.png')))
    try:
        click('웹훅으로 전송')
        shot('01-comment','search_faq')
        click('데이터 분석')
        click('생존 확률 예측')
        shot('02-ml','9.8%')
        click('모델 비교')
        shot('03-compare','371명')
        click('영화 평점')
        shot('04-eda','필름 누아르')
        click('신생아 이름')
        shot('05-names','44.22%')
        click('이미지 분류')
        click('사진 분류하기')
        shot('06-cat','Egyptian cat')
        click('객체 탐지')
        click('객체 찾기')
        shot('07-cup','탐지 결과 ·')
        click('문서 질문')
        click('문서에서 찾기')
        shot('08-rag','14일간 1층 안내 데스크에서 보관합니다. [1]')
    except Exception:
        p.screenshot(path=str(out/'problem.png'))
        print(p.locator('body').inner_text()[-1800:])
        raise
    finally:
        browser.close()
