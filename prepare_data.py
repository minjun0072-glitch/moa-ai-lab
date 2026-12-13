"""교재 데이터 ZIP으로 재실행할 수 있는 집계 · 모델 평가. python prepare_data.py BOOK.zip"""
import argparse, io, json, zipfile, hashlib
from pathlib import Path
from urllib.request import urlretrieve
import pandas as pd
import numpy as np
from sklearn.metrics import (recall_score, f1_score, roc_auc_score, average_precision_score,
                             confusion_matrix,precision_recall_curve,auc)
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from backend.ml import DATA, pipeline, features, NUM, CAT

def score(y,p):
    guess = (p>=0.5).astype(int)
    precision,recall,_=precision_recall_curve(y,p)
    return {'Recall':round(float(recall_score(y,guess)),6), 'F1':round(float(f1_score(y,guess)),6),
            'AUROC':round(float(roc_auc_score(y,p)),6),'PR-AUC':round(float(auc(recall,precision)),6),
            'AP':round(float(average_precision_score(y,p)),6)}

def titanic(reader):
    raw, test, ref=[pd.read_csv(reader('titanic/'+file+'.csv'))
                    for file in ('train','test','genderclassmodel')]
    assert len(raw)==891 and len(test)==len(ref)==418 and set(test.PassengerId)==set(ref.PassengerId)
    y=raw.Survived
    X=features(raw)
    X[['Pclass','Sex','Age','SibSp','Parch','Fare','Embarked','Title']].assign(Survived=y).to_csv(
        DATA/'train_features.csv',index=False)
    folds=StratifiedKFold(n_splits=5,shuffle=True,random_state=42)
    rows=[]
    for name in ['KNN','Logistic Regression','Naive Bayes','Decision Tree','Random Forest','XGBoost']:
        prob=cross_val_predict(pipeline(name),X,y,cv=folds,method='predict_proba',n_jobs=1)[:,1]
        row={'model':name,**score(y,prob)}
        print(row)
        rows.append(row)
    # 교차검증 예측 전체를 합쳐 F1을 우선, 동점이면 AUROC를 우선한다.
    rows.sort(key=lambda r:(r['F1'],r['AUROC']),reverse=True)
    winner=rows[0]['model']
    final=pipeline(winner).fit(X,y)
    if winner=='XGBoost':
        final[-1].save_model(DATA/'xgb.json')
    prob=final.predict_proba(features(test))[:,1]
    details=pd.DataFrame({'PassengerId':test.PassengerId,'P_survival':prob,
             'Prediction':(prob>=.5).astype(int)}).merge(ref,on='PassengerId',validate='one_to_one',sort=False)
    details.columns=['PassengerId','P_survival','Prediction','genderclassmodel']
    details.to_csv(DATA/'comparison.csv',index=False,float_format='%.8f')
    reference=details.genderclassmodel
    agreement=int((reference==details.Prediction).sum())
    print('winner',winner,'agreement',agreement,score(reference,details.P_survival))
    return dict(winner=winner,scores=rows,reference=score(reference,details.P_survival),agreement=agreement,
                confusion=confusion_matrix(reference,details.Prediction).tolist(),count=len(raw),n_test=len(test),
                positives=int(y.sum()),age_missing=int(raw.Age.isna().sum()))

def eda(reader,paths):
    # MovieLens 원본 평점은 저장소에 재배포하지 않고 집계표만 기록한다.
    stars=pd.read_csv(reader('movielens/ratings.dat'),sep=':',header=None,
                      usecols=[0,2,4],names=['user','movie','stars'])
    films=pd.read_csv(reader('movielens/movies.dat'),sep='::',header=None,engine='python',
                      names=['movie','title','genres'],encoding='latin1')
    assert len(stars)==1000209 and stars.stars.between(1,5).all()
    f=stars.groupby('movie').stars.agg(['sum','size']).reset_index().merge(films,on='movie')
    g=f.assign(genre=f.genres.str.split('|')).explode('genre').groupby('genre')[['sum','size']].sum()
    g['mean']=(g['sum']/g['size']).round(3)
    g=g.sort_values('mean',ascending=False).reset_index()[['genre','size','mean']]
    print('MovieLens',len(stars),g.head(3),g.tail(2))
    years=[]
    for path in sorted(p for p in paths if p.startswith('babynames/yob') and p.endswith('.txt')):
        year=int(path[-8:-4])
        if not 1880<=year<=2010: continue
        data=pd.read_csv(reader(path),header=None,names=['name','sex','n'])
        for sex,frame in data.groupby('sex'):
            top=frame.nlargest(10,'n')
            years.append(dict(year=year,sex=sex,top=top.iloc[0]['name'],total=int(frame.n.sum()),
                     share=round(float(top.n.sum()/frame.n.sum()*100),3)))
    assert len(years)==262
    print('Names',years[:2],years[-2:])
    return {'genres':g.to_dict('records'),'ratings':len(stars),'users':int(stars.user.nunique()),
            'movies':int(stars.movie.nunique()),'average':round(float(stars.stars.mean()),3),
            'hist':stars.stars.value_counts().sort_index().tolist(),'names':years}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('archive',nargs='?',type=Path,default=Path('pydata-book-3rd-edition.zip'))
    src=p.parse_args().archive
    if not src.exists():
        urlretrieve('https://github.com/wesm/pydata-book/archive/refs/heads/3rd-edition.zip',src)
    DATA.mkdir(exist_ok=True)
    with zipfile.ZipFile(src) as z:
        paths={n.split('/datasets/',1)[1]:n for n in z.namelist() if '/datasets/' in n}
        def reader(p):return io.BytesIO(z.read(paths[p]))
        metrics=titanic(reader)
        summary=eda(reader,paths)
        metrics['source_zip_sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
        for key,values in [('results',metrics),('eda',summary)]:
            (DATA/(key+'.json')).write_text(json.dumps(values,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
