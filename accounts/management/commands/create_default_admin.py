from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
import os

User = get_user_model()

class Command(BaseCommand):
    help = 'Creates the DEFAULT_SUPER_ADMIN user if one does not already exist.'

    def handle(self, *args, **options):
        admin_email = os.environ.get('DEFAULT_ADMIN_EMAIL', 'rootadmin@example.com')
        admin_password = os.environ.get('DEFAULT_ADMIN_PASSWORD', 'SecureRootPassword123!')

        # Check if a default super admin already exists
        if User.objects.filter(role=User.Role.DEFAULT_SUPER_ADMIN).exists():
            self.stdout.write(self.style.WARNING('DEFAULT_SUPER_ADMIN already exists. Skipping creation.'))
            return

        try:
            User.objects.create_default_super_admin(
                email=admin_email,
                password=admin_password,
                first_name='System',
                last_name='Root',
                username='rootadmin'
            )
            self.stdout.write(self.style.SUCCESS(f'Successfully created DEFAULT_SUPER_ADMIN: {admin_email}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error creating default admin: {e}'))