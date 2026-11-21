import time,uuid
from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError,NotFound
from common.exceptions import Conflict
from common.throttling import identity,cached_get,cached_set,cached_delete,game_lock
from vocabulary.models import WordMeaning,WordSet,Topic
from .engines import Catalog,make,make_matching,check,rng,primary
def key(guest,sid):return 'play:'+identity(guest)+':'+str(sid)
def session_data(state):return {k:state[k] for k in ['id','game_type','config','total','correct','answered','status','started_at','finished_at']}
def question_data(state):
    if state['answered']>=state['total']:return None
    q=state['questions'][state['answered']];return {'id':q['id'],'position':state['answered']+1,**q['public']}
def load(guest,sid):
    state=cached_get(key(guest,sid))
    if not state:raise NotFound('O‘yin topilmadi yoki vaqti tugagan. Yangi o‘yin boshlang.')
    return state
def start(guest,config):
    qs=WordMeaning.objects.filter(is_published=True,word__language=config['language'],translations__language='uz',translations__is_accepted=True).distinct().select_related('word').prefetch_related('translations')
    if config.get('level'):qs=qs.filter(level=config['level'])
    if config.get('topic'):qs=qs.filter(topics__id__in=get_object_or_404(Topic,pk=config['topic']).descendant_ids())
    if config['source']=='set':qs=qs.filter(sets__id__in=get_object_or_404(WordSet,pk=config['word_set'],is_published=True).descendant_ids())
    meanings=list(qs.distinct());catalog=Catalog(meanings);candidates=meanings[:];rng.shuffle(candidates);built=[];used=set();limit=10000 if config['count']=='all' else config['count']
    if config['game_type']=='matching':
        available=[];uz=set()
        for m in candidates:
            if m.word_id not in used and primary(m).casefold() not in uz:available.append(m);used.add(m.word_id);uz.add(primary(m).casefold())
        chunks=[available[i:i+4] for i in range(0,len(available),4)]
        if len(chunks)>1 and len(chunks[-1])==1:chunks[-1].insert(0,chunks[-2].pop())
        for chunk in chunks:
            item=make_matching(chunk)
            if item:built.append(item)
            if len(built)>=limit:break
    else:
        for m in candidates:
            if m.word_id in used:continue
            item=make(m,catalog,config)
            if item:built.append(item);used.add(m.word_id)
            if len(built)>=limit:break
    if not built:raise ValidationError({'game_type':'Mos savollar topilmadi. Boshqa to‘plam yoki usulni tanlang; variantli savolga kamida ikkita turli javob kerak.'})
    for q in built:q['id']=str(uuid.uuid4())
    state={'id':str(uuid.uuid4()),'game_type':config['game_type'],'config':config,'total':len(built),'correct':0,'answered':0,'status':'active','started_at':__import__('django.utils.timezone',fromlist=['now']).now().isoformat(),'finished_at':None,'questions':built}
    cached_set(key(guest,state['id']),state,settings.GAME_TTL_SECONDS)
    return {'session':session_data(state),'question':question_data(state)}
def answer(guest,sid,data):
    with game_lock(key(guest,sid)):
        state=load(guest,sid);q=state['questions'][state['answered']]
        if str(data['question_id'])!=q['id']:raise Conflict('Bu savolga javob berilgan yoki navbatdagi savol tanlanmagan.')
        correct,feedback=check(q,data['answer']);state['answered']+=1;state['correct']+=int(correct)
        if state['answered']==state['total']:
            state['status']='finished';state['finished_at']=__import__('django.utils.timezone',fromlist=['now']).now().isoformat();cached_delete(key(guest,sid))
        else:cached_set(key(guest,sid),state,settings.GAME_TTL_SECONDS)
        return {'is_correct':correct,'feedback':feedback,'session':session_data(state),'next_question':question_data(state)}
