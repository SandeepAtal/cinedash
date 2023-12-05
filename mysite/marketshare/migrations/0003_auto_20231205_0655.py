from django.db import migrations


class Migration(migrations.Migration):

    # dependencies = [
    #     ('marketshare', '0001_initial'),
    # ]

    operations = [
        migrations.RunSQL(
        'ALTER SEQUENCE marketshare_Cinema_id_seq RESTART WITH 1000;'
    )
    ]