from typing import Literal,Annotated
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Engine=Literal['local','gemini']
Code=Annotated[str,StringConstraints(min_length=1,max_length=64,pattern=r'^[\w.:-]+$')]
Tone=Literal['친절하게','간결하게']
class Model(BaseModel):
    model_config=ConfigDict(str_strip_whitespace=True,extra='forbid',allow_inf_nan=False)
class Comment(Model):
    comment_id:Code
    post_id:Code
    author:str=Field(min_length=1,max_length=40)
    content:str=Field(min_length=1,max_length=1200)
    platform:str=Field(default='test',max_length=40)
    created_at:str|None=Field(default=None,max_length=40)
    engine:Engine='local'
class Preferences(Model):
    enabled:bool|None=None
    tone:Tone|None=None
class Passenger(Model):
    Pclass:Literal[1,2,3]
    Sex:Literal['female','male']
    Age:float=Field(gt=0,le=100)
    SibSp:int=Field(ge=0,le=12)
    Parch:int=Field(ge=0,le=12)
    Fare:float=Field(ge=0,le=1000)
    Embarked:Literal['C','Q','S']
    Title:Literal['Mr','Mrs','Miss','Master','Rare']
