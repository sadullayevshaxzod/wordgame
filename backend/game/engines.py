from collections import defaultdict
from random import SystemRandom
import secrets
from rest_framework.exceptions import ValidationError
from common.utils import normalize_answer,plain_text
from vocabulary.models import MeaningRelation
rng=SystemRandom()
TYPES=[('en_uz','Inglizcha → O‘zbekcha'),('uz_en','O‘zbekcha → Inglizcha'),('image_en','Rasmga qarab topish'),('audio_en','Eshitib topish'),('antonym','Antonimini topish'),('synonym','Sinonimini topish'),('matching','So‘zlarni juftlash')]
def translations(m):return list(dict.fromkeys(t.text for t in m.translations.all() if t.language=='uz' and t.is_accepted))
def primary(m):
    ts=[t for t in m.translations.all() if t.language=='uz' and t.is_accepted]
    return next((t.text for t in ts if t.is_primary),ts[0].text if ts else '')
class Catalog:
    def __init__(self,meanings):
        self.meanings=meanings;self.by_word=defaultdict(list);self.by_translation=defaultdict(list);self.by_image=defaultdict(list);self.relations=defaultdict(list)
        for m in meanings:
            self.by_word[m.word_id].append(m)
            for t in translations(m):self.by_translation[normalize_answer(t)].append(m.word.text)
            if m.image:self.by_image[m.image.name].append(m.word.text)
        self.en_pool=list(dict.fromkeys(m.word.text for m in meanings));self.uz_pool=list(dict.fromkeys(primary(m) for m in meanings if primary(m)))
        ids=[m.pk for m in meanings];by_id={m.pk:m for m in meanings}
        for source,target,kind in MeaningRelation.objects.filter(source_id__in=ids,target_id__in=ids).values_list('source_id','target_id','kind'):
            self.relations[(source,kind)].append(by_id[target].word.text);self.relations[(target,kind)].append(by_id[source].word.text)
def options(answers,pool):
    accepted={normalize_answer(a) for a in answers};wrong=[];seen=set(accepted)
    # Bounded random sampling avoids an O(words²) scan for 'all'.
    for _ in range(40):
        if len(wrong)>=3 or not pool:break
        value=rng.choice(pool);key=normalize_answer(value)
        if key and key not in seen:wrong.append(value);seen.add(key)
    if not wrong:
        for value in pool:
            if normalize_answer(value) not in seen:wrong.append(value);break
    if not wrong:return None
    result=[rng.choice(answers),*wrong];rng.shuffle(result);return result
def make(m,c,config):
    kind=config['game_type'];public={'kind':kind,'prompt':m.word.text,'context':m.definition_en,'part_of_speech':m.part_of_speech};pool=c.en_pool
    if kind=='en_uz':answers=list(dict.fromkeys(t for a in c.by_word[m.word_id] for t in translations(a)));pool=c.uz_pool
    elif kind=='uz_en':public['prompt']=primary(m);answers=c.by_translation[normalize_answer(primary(m))]
    elif kind=='image_en':
        if not m.image:return None
        public.update(prompt='Rasmga mos inglizcha so‘zni toping.',image=m.image.url,context='');answers=c.by_image[m.image.name]
    elif kind=='audio_en':
        if not m.audio:return None
        public.update(prompt='Audioni tinglang va inglizcha so‘zni toping.',audio=m.audio.url,context='');answers=[m.word.text]
    elif kind in ('antonym','synonym'):
        answers=[v for v in c.relations[(m.pk,kind)] if normalize_answer(v)!=normalize_answer(m.word.text)];public['meaning_hint_uz']=primary(m)
    else:return None
    answers=list(dict.fromkeys(answers))
    if not answers:return None
    opts=options(answers,pool) if config['answer_type']=='choice' else []
    if opts is None:return None
    public['options']=opts
    return {'public':public,'secret':{'answers':answers}}
def make_matching(meanings):
    if len(meanings)<2:return None
    left=[];right=[];mapping={}
    for i,m in enumerate(meanings):
        a=str(i);b=secrets.token_hex(8);left.append({'id':a,'text':m.word.text});right.append({'id':b,'text':primary(m)});mapping[a]=b
    rng.shuffle(right)
    return {'public':{'kind':'matching','prompt':'So‘zlarni tarjimalari bilan juftlang.','left':left,'right':right},'secret':{'mapping':mapping}}
def check(question,answer):
    p=question['public'];s=question['secret']
    if p['kind']=='matching':
        if not isinstance(answer,dict) or set(answer)!=set(s['mapping']) or any(not isinstance(v,str) for v in answer.values()) or set(answer.values())!={x['id'] for x in p['right']}:raise ValidationError({'answer':'Har bir juftlikni variantlardan bir martadan tanlang.'})
        return answer==s['mapping'],{'correct_mapping':s['mapping']}
    text=plain_text(answer,150)
    if p.get('options') and text not in p['options']:raise ValidationError({'answer':'Berilgan variantlardan birini tanlang.'})
    return normalize_answer(text) in {normalize_answer(a) for a in s['answers']},{'accepted_answers':s['answers']}
