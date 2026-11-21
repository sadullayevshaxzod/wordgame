from django.db import migrations
class Migration(migrations.Migration):
    dependencies=[('game','0003_alter_gamequestion_options_alter_gamesession_options_and_more')]
    operations=[migrations.DeleteModel(name='GameQuestion'),migrations.DeleteModel(name='UserWordProgress'),migrations.DeleteModel(name='GameSession')]
