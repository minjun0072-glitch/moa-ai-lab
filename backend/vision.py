"""서버에서 ONNX Runtime으로 추론한다. 입력 사진과 예측 결과는 저장하지 않는다."""
import base64, hashlib, io, json, threading, zipfile
from pathlib import Path
from functools import lru_cache
import requests
import numpy as np
from PIL import Image,ImageDraw,ImageOps,ImageFont,UnidentifiedImageError
import onnxruntime as ort

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'models'
ZIP_URL='https://github.com/minjun0072-glitch/moa-ai-lab/releases/download/vision-v1/vision.zip'
HASH='5dad1b28c779d536e71f0fe5ca71ca40d456c39fa14ccb8eb45f3f19f5a329bc'
FILES={'resnet18.onnx':'b5f22ed49cd9436e2e2827008e7ef4a8373c4d1afa0c4f043c6566e702e108cc',
       'yolov8n.onnx':'d682bb02c9d8912733df33df7a2b971b366d9de7d05646aadbc06284e61c6a6b',
       'labels.json':'0371cefba329555e0c4a78409e4b9851277842c43ec4513f8f218c9726bf060b'}
lock=threading.Lock()

def available():
    for name,digest in FILES.items():
        path=OUT/name
        if not path.is_file():return False
        with path.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=digest:return False
    return True

@lru_cache(maxsize=1)
def weights():
    with lock:
        if not available():
            OUT.mkdir(exist_ok=True,parents=True)
            resp=requests.get(ZIP_URL,timeout=(10,80))
            resp.raise_for_status()
            if hashlib.sha256(resp.content).hexdigest()!=HASH: raise RuntimeError('모델 압축 파일 해시 오류')
            with zipfile.ZipFile(io.BytesIO(resp.content)) as archive:
                for name in FILES:
                    tmp=OUT/(name+'.tmp')
                    tmp.write_bytes(archive.read(name))
                    tmp.replace(OUT/name)
            if not available():raise RuntimeError('모델 파일 검증 오류')
        return json.loads((OUT/'labels.json').read_text())

@lru_cache(maxsize=2)
def network(name):
    weights()
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=2
    opts.inter_op_num_threads=1
    opts.graph_optimization_level=ort.GraphOptimizationLevel.ORT_ENABLE_BASIC
    return ort.InferenceSession(str(OUT/name),opts,providers=['CPUExecutionProvider'])

def read_image(body):
    try:
        im=Image.open(io.BytesIO(body),formats=['PNG','JPEG','WEBP'])
        if im.width*im.height>16_000_000 or min(im.size)<20 or max(im.size)>8192:
            raise ValueError('이미지 길이는 20~8,192px, 면적은 1,600만 화소 이하여야 합니다.')
        result=ImageOps.exif_transpose(im).convert('RGB')
        result.thumbnail((1500,1500))
        return result
    except (OSError,UnidentifiedImageError,Image.DecompressionBombError,SyntaxError):
        raise ValueError('읽을 수 있는 JPG, PNG, WEBP 사진을 선택하세요.') from None

def run(name,array):
    model=network(name)
    batch=np.ascontiguousarray(array.transpose(2,0,1)[None,:,:,:],dtype=np.float32)
    return model.run(None,{model.get_inputs()[0].name:batch})[0][0]

def classify(im):
    w,h=im.size
    # 큰 종횡비의 이미지도 중간 버퍼를 작게 유지한다.
    side=min(w,h)*224/256
    crop=im.crop(((w-side)/2,(h-side)/2,(w+side)/2,(h+side)/2))
    arr=np.asarray(crop.resize((224,224),Image.Resampling.BILINEAR),dtype=np.float32)/255.
    scores=run('resnet18.onnx',(arr-[.485,.456,.406])/[.229,.224,.225])
    prob=np.exp(scores-scores.max())
    prob/=prob.sum()
    # ImageNet-1K의 0-based 클래스. 품종 이름에 dog/cat 문자열이 없는 경우도 포함한다.
    dog=float(prob[151:269].sum())
    cat=float(prob[281:286].sum())
    label=('개' if dog>cat else '고양이') if max(dog,cat)>=.25 else '기타 또는 불확실'
    labels=weights()['imagenet']
    return dict(label=label,dog=dog,cat=cat,other=max(0,1-dog-cat),
           top=[dict(name=labels[i],p=float(prob[i])) for i in prob.argsort()[-3:][::-1]])

def nms(boxes,scores,classes,limit=.45):
    order=np.argsort(scores)[::-1]
    area=np.prod(np.maximum(0,boxes[:,2:]-boxes[:,:2]),axis=1)
    kept=[]
    while len(order) and len(kept)<100:
        i=order[0]; kept.append(i)
        rest=order[1:]
        upper=np.maximum(boxes[i,:2],boxes[rest,:2])
        lower=np.minimum(boxes[i,2:],boxes[rest,2:])
        overlap=np.prod(np.maximum(0,lower-upper),axis=1)
        iou=overlap/np.maximum(area[i]+area[rest]-overlap,1e-6)
        order=rest[(classes[rest]!=classes[i])|(iou<=limit)]
    return kept

def detect(im,threshold=.35):
    w,h=im.size
    ratio=min(640/w,640/h)
    new=(max(1,round(w*ratio)),max(1,round(h*ratio)))
    dx,dy=(640-new[0])//2,(640-new[1])//2
    pad=Image.new('RGB',(640,640),(114,114,114))
    pad.paste(im.resize(new,Image.Resampling.BILINEAR),(dx,dy))
    rows=run('yolov8n.onnx',np.asarray(pad,dtype=np.float32)/255.).T
    rows=rows[rows[:,4:].max(axis=1)>=threshold]
    labels=weights()['coco']
    objects=[]
    canvas=im.copy()
    if len(rows):
        prob=rows[:,4:].max(axis=1)
        ids=rows[:,4:].argmax(axis=1)
        mid=rows[:,:2]-[dx,dy]
        half=rows[:,2:4]/2
        boxes=np.hstack([mid-half,mid+half])/ratio
        boxes=boxes.clip([0,0,0,0],[w-1,h-1,w-1,h-1])
        draw=ImageDraw.Draw(canvas)
        font=ImageFont.load_default(size=max(12,min(22,int(w/38))))
        palette=['#106459','#1f50bf','#983d74','#a64114','#403994']
        for i in nms(boxes,prob,ids):
            x,y,x2,y2=boxes[i].round().astype(int).tolist()
            if x2<=x or y2<=y: continue
            name=labels[ids[i]]
            objects.append(dict(name=name,p=float(prob[i]),box=[x,y,x2,y2]))
            text=f'{name} {prob[i]:.0%}'
            color=palette[ids[i]%len(palette)]
            draw.rectangle((x,y,x2,y2),outline=color,width=max(2,int(w/300)))
            _,_,tw,th=draw.textbbox((0,0),text,font=font)
            tx,ty=max(0,min(x,w-tw-10)),max(0,y-th-8)
            draw.rectangle([tx,ty,tx+tw+10,ty+th+7],fill=color)
            draw.text((tx+5,ty+2),text,fill='white',font=font)
    buf=io.BytesIO()
    canvas.save(buf,format='JPEG',quality=92)
    return {'objects':objects,'preview':base64.b64encode(buf.getvalue()).decode('ascii')}

if __name__=='__main__':
    print('Ready:',len(weights()['imagenet']),'ImageNet classes and',len(weights()['coco']),'COCO classes')
