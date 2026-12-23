from django.db import migrations


def remove_estudiante_admin_data(apps, schema_editor):
    ContentType = apps.get_model('contenttypes', 'ContentType')
    LogEntry = apps.get_model('admin', 'LogEntry')
    content_type = ContentType.objects.filter(
        app_label='api_app',
        model='estudiante',
    ).first()

    if content_type is not None:
        LogEntry.objects.filter(content_type=content_type).delete()
        content_type.delete()


class Migration(migrations.Migration):

    dependencies = [
        ('admin', '0003_logentry_add_action_flag_choices'),
        ('api_app', '0002_producto'),
        ('contenttypes', '0002_remove_content_type_name'),
    ]

    operations = [
        migrations.DeleteModel(
            name='Estudiante',
        ),
        migrations.RunPython(
            remove_estudiante_admin_data,
            migrations.RunPython.noop,
        ),
    ]
