"""교차검증 이전에 통계량을 계산하지 않는 Titanic 모델."""
from functools import lru_cache
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
NUM = ['Age', 'SibSp', 'Parch', 'Fare', 'FamilySize', 'FarePerPerson']
CAT = ['Pclass', 'Sex', 'Title', 'Embarked', 'Alone']

def features(raw):
    x = raw.copy()
    if 'Name' in x:
        x['Title'] = x['Name'].str.extract(r',\s*([A-Za-z]+)\.',expand=False)
    x['Title'] = x.Title.replace({'Mlle':'Miss','Ms':'Miss','Mme':'Mrs'})
    x['Title'] = x.Title.where(x.Title.isin(['Mr','Mrs','Miss','Master']), 'Rare')
    x['FamilySize'] = 1 + x.SibSp + x.Parch
    x['Alone'] = (x.FamilySize == 1).astype(int)
    x['FarePerPerson'] = x.Fare / x.FamilySize
    return x[NUM+CAT]

def pipeline(name):
    model = {
        'KNN': lambda: KNeighborsClassifier(n_neighbors=15),
        'Logistic Regression': lambda: LogisticRegression(max_iter=1500, C=1.0, random_state=42),
        'Naive Bayes': lambda: GaussianNB(var_smoothing=0.001),
        'Decision Tree': lambda: DecisionTreeClassifier(max_depth=5, min_samples_leaf=5, random_state=42),
        'Random Forest': lambda: RandomForestClassifier(n_estimators=260,max_depth=8,min_samples_leaf=3,
                                                         random_state=42,n_jobs=1),
    }
    if name == 'XGBoost':
        from xgboost import XGBClassifier
        clf=XGBClassifier(n_estimators=110, max_depth=3, learning_rate=.05, min_child_weight=2,
                          subsample=.9, colsample_bytree=.9, random_state=42,n_jobs=1,eval_metric='logloss')
    else:
        clf=model[name]()
    tx=ColumnTransformer([
        ('numbers',make_pipeline(SimpleImputer(strategy='median'),StandardScaler()),NUM),
        ('categories',make_pipeline(SimpleImputer(strategy='most_frequent'),
                 OneHotEncoder(handle_unknown='ignore', sparse_output=False)),CAT)
    ])
    return make_pipeline(tx,clf)

@lru_cache(maxsize=1)
def report():
    metrics = json.loads((DATA/'results.json').read_text(encoding='utf-8'))
    # Historical rates are descriptive statistics, separate from individual predictions.
    train = pd.read_csv(DATA/'train_features.csv', usecols=['Pclass','Survived'])
    metrics['by_class'] = [
        dict(pclass=int(k), survived=int(group.sum()), total=len(group))
        for k, group in train.groupby('Pclass')['Survived']
    ]
    return metrics

@lru_cache(maxsize=1)
def fitted():
    # 운영체제별 재학습 차이를 피하고 평가에 쓴 트리를 그대로 사용한다.
    data = pd.read_csv(DATA/'train_features.csv')
    model=pipeline(report()['winner'])
    if report()['winner']=='XGBoost':
        model[0].fit(features(data))
        model[-1].load_model(DATA/'xgb.json')
        return model
    return model.fit(features(data), data.Survived)

def predict(row):
    frame = features(pd.DataFrame([row]))
    score=float(fitted().predict_proba(frame)[0,1])
    return {'model':report()['winner'], 'probability':score, 'prediction':int(score>=.5)}
