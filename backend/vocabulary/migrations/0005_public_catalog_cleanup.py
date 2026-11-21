from django.db import migrations
def cleanup(apps,schema_editor):
    Meaning=apps.get_model('vocabulary','WordMeaning');Word=apps.get_model('vocabulary','Word');Set=apps.get_model('vocabulary','WordSet');Topic=apps.get_model('vocabulary','Topic')
    Meaning.objects.filter(is_published=False).delete()
    Word.objects.filter(meanings__isnull=True).delete()
    apps.get_model('vocabulary','MeaningTranslation').objects.filter(is_accepted=False).delete()
    # Preserve published children even when their draft parent is being removed.
    for s in Set.objects.filter(is_published=True).select_related('parent'):
        parent=s.parent
        while parent and not parent.is_published:parent=parent.parent
        if s.parent_id!=(parent.pk if parent else None):s.parent=parent;s.save(update_fields=['parent'])
    Set.objects.filter(is_published=False).update(parent=None)
    Set.objects.filter(is_published=False).delete()
    used=set(Topic.objects.filter(meanings__is_published=True).values_list('pk',flat=True))
    used.update(Set.objects.exclude(topic=None).values_list('topic_id',flat=True))
    Dialogue=apps.get_model('dialogues','Dialogue')
    for d in Dialogue.objects.all():used.update(d.topics.values_list('pk',flat=True))
    parents=dict(Topic.objects.values_list('pk','parent_id'));todo=list(used)
    while todo:
        parent=parents.get(todo.pop())
        if parent and parent not in used:used.add(parent);todo.append(parent)
    Topic.objects.exclude(pk__in=used).update(parent=None)
    Topic.objects.exclude(pk__in=used).delete()
    # Retired JWT tables are not managed by an installed app any more.
    tables=set(schema_editor.connection.introspection.table_names())
    for name in ['token_blacklist_blacklistedtoken','token_blacklist_outstandingtoken']:
        if name in tables:schema_editor.execute('DROP TABLE '+schema_editor.quote_name(name))
    schema_editor.execute("DELETE FROM django_migrations WHERE app='token_blacklist'")
class Migration(migrations.Migration):
    dependencies=[('vocabulary','0004_importreview_alter_wordmeaning_options_and_more'),('dialogues','0005_alter_dialogue_level'),('game','0003_alter_gamequestion_options_alter_gamesession_options_and_more'),('ai_examples','0002_initial')]
    operations=[migrations.RunPython(cleanup)]
