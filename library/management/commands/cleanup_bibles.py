from django.core.management.base import BaseCommand
import os
import sys

class Command(BaseCommand):
    help = 'Delete bible files that are not in the bibles list from resources/languages/languages.py'

    def handle(self, *args, **options):
        # Add the resources directory to the path
        resources_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), 'resources', 'languages')
        sys.path.insert(0, resources_path)
        
        try:
            from languages import languages
        except ImportError as e:
            self.stdout.write(self.style.ERROR(f'Error importing languages: {e}'))
            return
        
        # Get the list of allowed bible filenames from the languages list
        allowed_bibles = set(bible_filename for code, name, is_rtl, bible_filename, country_code in languages)
        
        # Get the directory path
        bibles_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), 'resources', 'bibles')
        
        if not os.path.exists(bibles_dir):
            self.stdout.write(self.style.ERROR(f'Directory not found: {bibles_dir}'))
            return
        
        # Get all files in the directory
        all_files = set(os.listdir(bibles_dir))
        
        # Filter only JSON files
        json_files = {f for f in all_files if f.endswith('.json')}
        
        # Find files to delete (files that are not in the allowed list)
        files_to_delete = json_files - allowed_bibles
        
        if not files_to_delete:
            self.stdout.write(self.style.SUCCESS('No files to delete. All bibles are in the allowed list.'))
            return
        
        # Delete the files
        deleted_count = 0
        for filename in files_to_delete:
            file_path = os.path.join(bibles_dir, filename)
            try:
                os.remove(file_path)
                deleted_count += 1
                self.stdout.write(self.style.WARNING(f'Deleted: {filename}'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error deleting {filename}: {e}'))
        
        self.stdout.write(self.style.SUCCESS(
            f'\nSummary: {deleted_count} files deleted. '
            f'Total files in directory: {len(json_files)}, '
            f'Allowed files: {len(allowed_bibles)}, '
            f'Remaining files: {len(json_files) - deleted_count}'
        ))
