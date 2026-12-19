"""Republic of Nonsense API. Run with: uvicorn main:app --reload"""
from datetime import datetime, timedelta, timezone
from secrets import token_urlsafe
import os, re
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel, Field, Session, create_engine, select
from sqlalchemy import UniqueConstraint, inspect
from passlib.context import CryptContext
import jwt

DB_URL = os.getenv('DATABASE_URL', 'sqlite:///./rn.db')
engine = create_engine(DB_URL, connect_args={'check_same_thread': False} if DB_URL.startswith('sqlite') else {})
pwd = CryptContext(schemes=['bcrypt'], deprecated='auto'); SECRET=os.getenv('JWT_SECRET','local-development-secret-change-me')
app=FastAPI(title='Republic of Nonsense API')
allowed_origins = [origin.strip() for origin in os.getenv('CORS_ORIGINS', 'http://localhost:3000,https://republic-of-nonsense.vercel.app').split(',') if origin.strip()]
app.add_middleware(CORSMiddleware,allow_origins=allowed_origins,allow_credentials=True,allow_methods=['*'],allow_headers=['*'])

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    rn_number: str = Field(index=True, unique=True)
    display_name: str
    password_hash: str = ''
    avatar_config: str = '{}'
    notifications_enabled: bool = True
    theme: str = 'light'
    is_demo: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
class Dispute(SQLModel,table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    text: str
    issuer_id: Optional[int] = Field(default=None, foreign_key='user.id')
    is_anonymous: bool = False
    duration_hours: int = 24
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    closes_at: datetime
    issuer_stance: str = 'AYE'
    is_seeded: bool = False
class Vote(SQLModel,table=True):
    __table_args__ = (UniqueConstraint('dispute_id', 'user_id'),)
    id: Optional[int] = Field(default=None, primary_key=True)
    dispute_id: int = Field(foreign_key='dispute.id')
    user_id: int = Field(foreign_key='user.id')
    choice: str
class Document(SQLModel,table=True):
    id: str = Field(primary_key=True)
    type: str
    issued_to: str
    subject: str
    description: str
    issuer_id: Optional[int] = Field(default=None, foreign_key='user.id')
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
class Notification(SQLModel,table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key='user.id')
    text: str
    read: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
class Law(SQLModel,table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    number: int
    title: str
    text: str
    penalty: str
    enacted_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
class Payload(SQLModel):
    display_name:str=''; password:str=''; rn_number:str=''; text:str=''; duration_hours:int=24; anonymous:bool=False; choice:str='AYE'; type:str='notice'; issued_to:str=''; subject:str=''; description:str=''
class VotePayload(SQLModel): choice:str

def db():
    with Session(engine) as s: yield s
def token(u):return jwt.encode({'sub':str(u.id),'exp':datetime.now(timezone.utc)+timedelta(days=7)},SECRET,algorithm='HS256')
def current(authorization:str=Header(default=''),s:Session=Depends(db)):
    try: uid=jwt.decode(authorization.removeprefix('Bearer '),SECRET,algorithms=['HS256'])['sub'];u=s.get(User,int(uid))
    except Exception:u=None
    if not u:raise HTTPException(401,'The registry cannot verify this citizen.')
    return u
def safe(text):
    if len(text)>1400 or re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|(?:\+?\d[\d .()-]{7,}\d)',text): raise HTTPException(400,'The Republic does not accept private contact details.')
    blocked=['slur-placeholder'];
    if any(x in text.lower() for x in blocked):raise HTTPException(400,'The Registry declines this phrasing.')
@app.on_event('startup')
def startup():
    SQLModel.metadata.create_all(engine)
    if 'is_seeded' not in {column['name'] for column in inspect(engine).get_columns('dispute')}:
        with engine.begin() as connection:
            connection.exec_driver_sql('ALTER TABLE dispute ADD COLUMN is_seeded BOOLEAN NOT NULL DEFAULT FALSE')
    with Session(engine) as s:
        if not s.exec(select(User).where(User.rn_number=='RN-00000')).first():s.add(User(rn_number='RN-00000',display_name='Citizen Demo',is_demo=True))
        if not s.exec(select(Law)).first():
            for i,(t,x,p) in enumerate([('The Last Slice Act','Nobody may take the last slice without asking the table.','Formal glare.'),('The Left-on-Read Ordinance','Any message seen but unanswered for over 48 hours must be acknowledged with at least one emoji.','A stern emoji.'),('The Charger Borrowing Statute','A borrowed charger shall be returned at 100% or not be returned at all.','Charger probation.'),('The Snooze Button Amendment','Pressing snooze more than three times is a minor betrayal of one’s future self.','Disappointed look.'),('The Group Chat Silence Decree','Whoever kills the group chat must restart it.','A “hey everyone”.')],1):s.add(Law(number=i,title=t,text=x,penalty=p))
        if not s.exec(select(Dispute)).first():
            examples=['Should pineapple be allowed on pizza in public?','Is cereal a soup?','Should the person who says “one sec” be fined?','Is it illegal to reply “k” to a paragraph?','Are socks with sandals a crime?','Should meetings that could be emails be tried in court?','Is the small spoon objectively better?','Should snooze buttons require a witness?']
            for i,t in enumerate(examples):s.add(Dispute(text=t,issuer_id=None,is_anonymous=True,duration_hours=24,created_at=datetime.now(timezone.utc)-timedelta(hours=i*8),closes_at=datetime.now(timezone.utc)+timedelta(hours=24-i*3),is_seeded=True))
        s.commit()
        sample_texts={
            'Should pineapple be allowed on pizza in public?','Is cereal a soup?',
            'Should the person who says “one sec” be fined?','Is it illegal to reply “k” to a paragraph?',
            'Are socks with sandals a crime?','Should meetings that could be emails be tried in court?',
            'Is the small spoon objectively better?','Should snooze buttons require a witness?'
        }
        for dispute in s.exec(select(Dispute).where(Dispute.issuer_id == None)).all():
            if dispute.text in sample_texts and not dispute.is_seeded:
                dispute.is_seeded=True
                s.add(dispute)
        s.commit()
        voters=[]
        for i in range(12):
            rn=f'RN-{90000+i:05d}'
            voter=s.exec(select(User).where(User.rn_number==rn)).first()
            if not voter:
                voter=User(rn_number=rn,display_name=f'Panel Citizen {i+1}',is_demo=True)
                s.add(voter);s.flush()
            voters.append(voter)
        for i,d in enumerate(s.exec(select(Dispute)).all()):
            present=s.exec(select(Vote).where(Vote.dispute_id==d.id)).all()
            for j,voter in enumerate(voters):
                if len(present)>=8:break
                if any(v.user_id==voter.id for v in present):continue
                choice='AYE' if ((i*5+j*3)%11)<6 else 'NAH'
                s.add(Vote(dispute_id=d.id,user_id=voter.id,choice=choice));present.append(Vote(dispute_id=d.id,user_id=voter.id,choice=choice))
        s.commit()
@app.post('/auth/signup')
def signup(p:Payload,s:Session=Depends(db)):
    if len(p.password)<6:raise HTTPException(400,'Password too short. The Republic expects more effort.')
    name=p.display_name.strip()[:50]
    if not name:raise HTTPException(400,'A display name is required.')
    import random
    rn='RN-'+f'{random.randrange(100000):05d}'
    while s.exec(select(User).where(User.rn_number==rn)).first():rn='RN-'+f'{random.randrange(100000):05d}'
    u=User(rn_number=rn,display_name=name,password_hash=pwd.hash(p.password));s.add(u);s.commit();s.refresh(u);return {'token':token(u),'user':u}
@app.post('/auth/login')
def login(p:Payload,s:Session=Depends(db)):
    u=s.exec(select(User).where(User.rn_number==p.rn_number)).first()
    if not u or u.is_demo or not pwd.verify(p.password,u.password_hash):raise HTTPException(401,'The credentials are not in the minutes.')
    return {'token':token(u),'user':u}
@app.post('/auth/demo')
def demo(s:Session=Depends(db)):
    u=s.exec(select(User).where(User.rn_number=='RN-00000')).first()
    return {'token':token(u),'user':u}
@app.get('/me')
def me(u:User=Depends(current)):return u
@app.patch('/me')
def patch_me(p:dict,u:User=Depends(current),s:Session=Depends(db)):
    if 'display_name' in p:u.display_name=str(p['display_name'])[:50]
    if 'avatar_config' in p:u.avatar_config=str(p['avatar_config'])[:500]
    if 'notifications_enabled' in p:u.notifications_enabled=bool(p['notifications_enabled'])
    if p.get('theme') in ('light','dark'):u.theme=p['theme']
    s.add(u);s.commit();return u
@app.delete('/me')
def delete_me(u:User=Depends(current),s:Session=Depends(db)):
    for d in s.exec(select(Dispute).where(Dispute.issuer_id==u.id)):d.issuer_id=None;s.add(d)
    s.delete(u);s.commit();return {'ok':True}
@app.get('/disputes')
def list_disputes(filter:str='all',q:str='',authorization:str=Header(default=''),s:Session=Depends(db)):
    now=datetime.now(timezone.utc);rows=s.exec(select(Dispute)).all();rows=[d for d in rows if q.lower() in d.text.lower()]
    viewer=None
    try:
        claims=jwt.decode(authorization.removeprefix('Bearer '),SECRET,algorithms=['HS256'])
        viewer=s.get(User,int(claims['sub']))
    except Exception:
        pass
    if not viewer or not viewer.is_demo:
        rows=[d for d in rows if not d.is_seeded and d.issuer_id is not None and (s.get(User,d.issuer_id) is not None) and not s.get(User,d.issuer_id).is_demo]
    def close_time(d):return d.closes_at.replace(tzinfo=timezone.utc) if d.closes_at.tzinfo is None else d.closes_at
    if filter=='finished':rows=[d for d in rows if close_time(d)<=now]
    elif filter in ('recent','trending'):rows.sort(key=lambda d:d.created_at,reverse=True)
    result=[]
    for d in rows:
        votes=s.exec(select(Vote).where(Vote.dispute_id==d.id)).all();aye=sum(v.choice=='AYE' for v in votes);nah=sum(v.choice=='NAH' for v in votes)
        issuer=s.get(User,d.issuer_id) if d.issuer_id else None
        own=s.exec(select(Vote).where(Vote.dispute_id==d.id,Vote.user_id==viewer.id)).first() if viewer else None
        result.append({'id':d.id,'text':d.text,'is_anonymous':d.is_anonymous or not issuer,'issuer_name':None if d.is_anonymous or not issuer else issuer.display_name,'issuer_rn':None if d.is_anonymous or not issuer else issuer.rn_number,'duration_hours':d.duration_hours,'created_at':d.created_at,'closes_at':d.closes_at,'finished':close_time(d)<=now,'aye':aye,'nah':nah,'votes':len(votes),'my_choice':own.choice if own else None})
    if filter=='trending':result.sort(key=lambda d:d['votes'],reverse=True)
    return result
@app.post('/disputes')
def create_dispute(p:Payload,u:User=Depends(current),s:Session=Depends(db)):
    safe(p.text)
    if not p.text.strip() or len(p.text)>140:raise HTTPException(400,'A dispute must be 1–140 characters.')
    if p.duration_hours not in (24,48,72) or p.choice not in ('AYE','NAH'):raise HTTPException(400,'Invalid petition terms.')
    d=Dispute(text=p.text.strip(),issuer_id=u.id,is_anonymous=p.anonymous,duration_hours=p.duration_hours,closes_at=datetime.now(timezone.utc)+timedelta(hours=p.duration_hours),issuer_stance=p.choice);s.add(d);s.commit();s.refresh(d);s.add(Vote(dispute_id=d.id,user_id=u.id,choice=p.choice));s.commit();return {'id':d.id}
@app.post('/disputes/{id}/vote')
def vote(id:int,p:VotePayload,u:User=Depends(current),s:Session=Depends(db)):
    if p.choice not in ('AYE','NAH'):raise HTTPException(400,'Vote AYE or NAH.')
    d=s.get(Dispute,id)
    if not d:raise HTTPException(404,'Dispute not found.')
    closes=d.closes_at.replace(tzinfo=timezone.utc) if d.closes_at.tzinfo is None else d.closes_at
    if closes<=datetime.now(timezone.utc):raise HTTPException(400,'This session is closed.')
    if s.exec(select(Vote).where(Vote.dispute_id==id,Vote.user_id==u.id)).first():raise HTTPException(409,'Your vote is already recorded.')
    s.add(Vote(dispute_id=id,user_id=u.id,choice=p.choice));s.commit();return {'message':'Your vote has been recorded and ignored by no one.'}
@app.post('/documents')
def create_document(p:Payload,u:User=Depends(current),s:Session=Depends(db)):
    safe(p.issued_to+p.subject+p.description)
    slug=token_urlsafe(9)
    d=Document(id=slug,type=p.type,issued_to=p.issued_to,subject=p.subject,description=p.description,issuer_id=u.id)
    s.add(d);s.commit()
    return {'id':slug,'type':d.type,'issued_to':d.issued_to,'subject':d.subject,'description':d.description,'issuer_name':u.display_name,'issuer_rn':u.rn_number,'created_at':d.created_at}
@app.get('/documents/{id}')
def get_document(id:str,s:Session=Depends(db)):
    d=s.get(Document,id)
    if not d:raise HTTPException(404,'This document has been lost in bureaucracy.')
    return d
@app.get('/laws')
def get_laws(s:Session=Depends(db)):return s.exec(select(Law).order_by(Law.number)).all()
@app.get('/notifications')
def get_notifications(u:User=Depends(current),s:Session=Depends(db)):return s.exec(select(Notification).where(Notification.user_id==u.id).order_by(Notification.created_at.desc())).all()
@app.post('/notifications/read-all')
def read_all(u:User=Depends(current),s:Session=Depends(db)):
    for n in s.exec(select(Notification).where(Notification.user_id==u.id)):n.read=True;s.add(n)
    s.commit();return {'ok':True}
